#!/usr/bin/env python3
"""Sentinel-2 lake-ice record and ice-on / ice-off dates for Crampton (CRAM) and Little Rock (LIRO).

Run with the project venv:  .venv/bin/python s2_ice.py

Data: Sentinel-2 L2A Cloud-Optimized GeoTIFFs from the public Earth Search STAC
(https://earth-search.aws.element84.com/v1, no account needed). Only small windows
around each lake are read.

Method
1. Lake mask: SCL (scene classification, 20 m) from clear July-August scenes; pixels
   classified water (6) in >= 70% of them, connected to the lake center, then eroded by
   one pixel to drop mixed shoreline pixels.
2. Per scene (Oct-May), over the lake mask:
     valid = SCL not no-data/saturated/cloud-shadow/cloud/cirrus (0,1,3,8,9,10)
     ice   = valid and green (B03) reflectance > 0.02 and NIR (B8A) > 0.012
   A scene is usable when >= 60% of lake pixels are valid; ice_frac = ice / valid.
   Why reflectance and not SCL's snow/ice class: SCL labels bare and wet ice as "water"
   (e.g. CRAM 2024-03-06: green 0.23, NEON measured 0.19 m ice two days earlier, SCL said water).
   Checked on NEON-confirmed dates: open water green <= 0.011, bare ice ~0.03, white ice/snow ~0.2.
   The SCL snow/ice fraction is kept as ice_frac_scl for comparison.
3. Dates per winter: ice-on = midpoint between the last open scene (ice_frac < 0.2) and the
   first iced scene (>= 0.8) after which the lake stays mostly iced; ice-off = midpoint between
   the last iced scene and the first open scene after it. Uncertainty = half the gap.
Caveat: very clear new black ice can still be nearly as dark as water, so ice-on may be a few
days late; thin skim ice that forms and melts is not separated from open water.

Outputs (data/sentinel2/):
  lake_mask_<SITE>.npz        mask + window georeferencing
  scenes_<SITE>.csv           one row per scene (cached; reruns only fetch new scenes)
  ice_dates.csv               ice-on / ice-off per lake and winter
"""
import os
import warnings
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import pandas as pd
import rasterio
from pyproj import Transformer
from pystac_client import Client
from rasterio.windows import from_bounds
from scipy import ndimage

warnings.filterwarnings("ignore")
os.environ.update({"GDAL_DISABLE_READDIR_ON_OPEN": "EMPTY_DIR", "AWS_NO_SIGN_REQUEST": "YES",
                   "GDAL_HTTP_MAX_RETRY": "4", "GDAL_HTTP_RETRY_DELAY": "2",
                   "CPL_VSIL_CURL_ALLOWED_EXTENSIONS": ".tif"})

LAKES = {"CRAM": (46.209675, -89.473688), "LIRO": (45.998269, -89.704767)}
HALF = 900            # m, half-width of the read window around the lake point
STAC = "https://earth-search.aws.element84.com/v1"
OUT = os.path.join("data", "sentinel2")
INVALID = {0, 1, 3, 8, 9, 10}
FIRST_WINTER, LAST_WINTER = 2017, 2026


def search(lat, lon, start, end, max_cloud=95):
    cat = Client.open(STAC)
    items = cat.search(collections=["sentinel-2-l2a"], intersects={"type": "Point", "coordinates": [lon, lat]},
                       datetime=f"{start}/{end}", query={"eo:cloud_cover": {"lt": max_cloud}}, max_items=5000).item_collection()
    return list(items)


def tile_of(item):
    p = item.properties
    return p.get("grid:code") or p.get("s2:mgrs_tile") or item.id.split("_")[1]


def read_scl(item, lat, lon):
    href = item.assets["scl"].href
    with rasterio.open(href) as src:
        x, y = Transformer.from_crs("EPSG:4326", src.crs, always_xy=True).transform(lon, lat)
        win = from_bounds(x - HALF, y - HALF, x + HALF, y + HALF, src.transform).round_offsets().round_lengths()
        return src.read(1, window=win, boundless=True, fill_value=0), src.window_transform(win), str(src.crs)


def build_mask(site, lat, lon, tile):
    path = os.path.join(OUT, f"lake_mask_{site}.npz")
    if os.path.exists(path):
        return np.load(path)["mask"]
    stack = []
    for yr in range(2018, 2026):
        for it in search(lat, lon, f"{yr}-07-01", f"{yr}-08-31", max_cloud=10):
            if tile_of(it) != tile:
                continue
            scl, tr, crs = read_scl(it, lat, lon)
            if np.isin(scl, list(INVALID)).mean() < 0.05:
                stack.append(scl == 6)
    freq = np.mean(stack, axis=0)
    water = freq >= 0.7
    lab, _ = ndimage.label(water)
    c = water.shape[0] // 2, water.shape[1] // 2
    # component(s) touching a 5x5 block at the lake point
    ids = set(np.unique(lab[c[0] - 2:c[0] + 3, c[1] - 2:c[1] + 3])) - {0}
    lake = np.isin(lab, list(ids))
    lake = ndimage.binary_erosion(lake)
    np.savez(path, mask=lake, n_scenes=len(stack), tile=np.array(tile))
    print(f"{site}: lake mask from {len(stack)} summer scenes, {lake.sum()} pixels "
          f"(~{lake.sum() * 400 / 1e6:.2f} km² after 1-px erosion)")
    return lake


GREEN_T, NIR_T = 200, 120   # reflectance x 10000 (Earth Search v1 has the BOA offset already removed)


def read_band(item, key, lat, lon, shape):
    """Read a band on the 20 m SCL window grid (10 m bands averaged to 20 m)."""
    from rasterio.enums import Resampling
    with rasterio.open(item.assets[key].href) as src:
        x, y = Transformer.from_crs("EPSG:4326", src.crs, always_xy=True).transform(lon, lat)
        win = from_bounds(x - HALF, y - HALF, x + HALF, y + HALF, src.transform).round_offsets().round_lengths()
        return src.read(1, window=win, out_shape=shape, resampling=Resampling.average,
                        boundless=True, fill_value=0).astype("float32")


def scene_stats(args):
    item, lat, lon, mask = args
    try:
        scl, _, _ = read_scl(item, lat, lon)
        v = scl[mask]
        valid = ~np.isin(v, list(INVALID))
        rec = {"id": item.id, "date": item.datetime.strftime("%Y-%m-%d"), "n_lake": int(v.size),
               "valid_frac": round(float(valid.mean()), 3)}
        if valid.sum() == 0:
            return rec
        g = read_band(item, "green", lat, lon, scl.shape)[mask][valid]
        n = read_band(item, "nir08", lat, lon, scl.shape)[mask][valid]
    except Exception:  # network hiccup: skip, will be retried next run
        return None
    ice = (g > GREEN_T) & (n > NIR_T)
    s_ice, s_water = int((v == 11).sum()), int((v == 6).sum())
    rec.update(green_median=round(float(np.median(g)) / 1e4, 4), nir_median=round(float(np.median(n)) / 1e4, 4),
               ice_frac=round(float(ice.mean()), 3),
               ice_frac_scl=round(s_ice / (s_ice + s_water), 3) if s_ice + s_water else None)
    return rec


def lake_scenes(site, lat, lon):
    os.makedirs(OUT, exist_ok=True)
    items = []
    for w in range(FIRST_WINTER, LAST_WINTER + 1):
        items += search(lat, lon, f"{w - 1}-10-01", f"{w}-05-31")
    mpath = os.path.join(OUT, f"lake_mask_{site}.npz")
    # the scenes must come from the same MGRS tile (same pixel grid) as the lake mask
    tile = str(np.load(mpath)["tile"]) if os.path.exists(mpath) else pd.Series([tile_of(i) for i in items]).mode()[0]
    items = [i for i in items if tile_of(i) == tile]
    mask = build_mask(site, lat, lon, tile)
    path = os.path.join(OUT, f"scenes_{site}.csv")
    if os.path.exists(path) and "green_median" not in pd.read_csv(path, nrows=1).columns:
        os.rename(path, path.replace(".csv", "_scl_only.csv"))   # old SCL-only run; redo with reflectance
    done = pd.read_csv(path) if os.path.exists(path) else pd.DataFrame(columns=["id"])
    todo = [i for i in items if i.id not in set(done["id"])]
    print(f"{site}: tile {tile}, {len(items)} Oct–May scenes, {len(todo)} to read")
    with ThreadPoolExecutor(8) as ex:
        rows = [r for r in ex.map(scene_stats, [(i, lat, lon, mask) for i in todo]) if r]
    df = pd.concat([done, pd.DataFrame(rows)], ignore_index=True).drop_duplicates("id").sort_values("date")
    df.to_csv(path, index=False)
    return df


# Lake-median green reflectance needed to call a scene "iced", by month. Open water is darkest in
# early winter (low sun) and brightens in spring (algae, pollen, higher sun), while spring ice is
# bright (>= 0.11 in every NEON-confirmed case). Bare black ice in Dec 2023 measured ~0.03.
GREEN_ICED = {10: 0.02, 11: 0.02, 12: 0.02, 1: 0.02, 2: 0.05, 3: 0.05, 4: 0.10, 5: 0.10}


def classify(df):
    d = df[(df["valid_frac"] >= 0.6) & df["green_median"].notna()].copy()
    d["date"] = pd.to_datetime(d["date"])
    d = d.groupby("date", as_index=False)[["ice_frac", "green_median", "nir_median"]].mean()
    thr = d["date"].dt.month.map(GREEN_ICED)
    iced = (d["green_median"] > thr) & (d["nir_median"] > NIR_T / 1e4) & (d["ice_frac"] >= 0.5)
    # ice_state: 1 = iced, 0 = open; ice_frac kept as the pixel-level share for display
    d["ice_state"] = iced.astype(int)
    # spring: a single, only slightly bright "iced" scene between open ones is a false alarm
    # (bright water/haze, e.g. LIRO 2023-05-21 green 0.10). Bright ones (>= 0.15) are kept: real
    # refreezes happen (2024: open mid-March, refroze in the Mar 17-28 cold snap).
    st = d["ice_state"].to_numpy()
    for k in range(1, len(d) - 1):
        if (st[k] == 1 and st[k - 1] == 0 and st[k + 1] == 0 and d.at[k, "date"].month in (4, 5)
                and d.at[k, "green_median"] < 0.15):
            st[k] = 0
    d["ice_state"] = st
    return d


def ice_dates(site, df):
    d = classify(df)
    d["ice_frac"] = d["ice_state"].astype(float)   # dates are found from the scene state
    d["winter"] = d["date"].dt.year + (d["date"].dt.month >= 10).astype(int)
    out = []
    for w, g in d.groupby("winter"):
        g = g.sort_values("date").reset_index(drop=True)
        iced, open_ = g["ice_frac"] >= 0.8, g["ice_frac"] < 0.2
        rec = {"site": site, "winter": int(w), "n_clear_scenes": len(g)}
        # ice-on: first iced scene such that no open scene follows before February
        on = None
        for k in g.index[iced]:
            later = g[(g["date"] > g.at[k, "date"]) & (g["date"] < pd.Timestamp(w, 2, 1))]
            if not (later["ice_frac"] < 0.2).any():
                on = k
                break
        if on is not None:
            prev_open = g[(g.index < on) & open_]
            if len(prev_open):
                a, b = prev_open["date"].iloc[-1], g.at[on, "date"]
                rec.update(ice_on=(a + (b - a) / 2).strftime("%Y-%m-%d"), ice_on_pm_days=(b - a).days / 2,
                           ice_on_last_open=a.strftime("%Y-%m-%d"), ice_on_first_ice=b.strftime("%Y-%m-%d"))
        # ice-off: last iced scene, then first open scene after it
        if iced.any():
            last_ice = g.index[iced][-1]
            nxt = g[(g.index > last_ice) & open_]
            if len(nxt):
                a, b = g.at[last_ice, "date"], nxt["date"].iloc[0]
                rec.update(ice_off=(a + (b - a) / 2).strftime("%Y-%m-%d"), ice_off_pm_days=(b - a).days / 2,
                           ice_off_last_ice=a.strftime("%Y-%m-%d"), ice_off_first_open=b.strftime("%Y-%m-%d"))
        # open spells inside the ice season (e.g. 2024: open mid-March, refroze, final ice-off in April)
        if rec.get("ice_on_first_ice") and rec.get("ice_off_last_ice"):
            inside = g[(g["date"] > pd.Timestamp(rec["ice_on_first_ice"])) & (g["date"] < pd.Timestamp(rec["ice_off_last_ice"]))]
            rec["open_scenes_in_season"] = ";".join(inside.loc[inside["ice_frac"] < 0.2, "date"].dt.strftime("%Y-%m-%d"))
        if rec.get("ice_on") and rec.get("ice_off"):
            rec["ice_duration_days"] = (pd.Timestamp(rec["ice_off"]) - pd.Timestamp(rec["ice_on"])).days
        out.append(rec)
    return out


def main():
    rows = []
    for site, (lat, lon) in LAKES.items():
        rows += ice_dates(site, lake_scenes(site, lat, lon))
    res = pd.DataFrame(rows)
    res.to_csv(os.path.join(OUT, "ice_dates.csv"), index=False)
    print(res.to_string(index=False))


if __name__ == "__main__":
    main()
