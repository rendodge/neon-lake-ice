#!/usr/bin/env python3
"""Sentinel-1 radar backscatter over Crampton (CRAM) and Little Rock (LIRO) lakes, Oct-May.

Run with the project venv:  .venv/bin/python s1_ice.py

Data: Sentinel-1 RTC (radiometrically terrain-corrected gamma0, 10 m) from Microsoft Planetary
Computer (anonymous access; URLs are signed automatically by the planetary-computer package).
Pixels: the same lake outlines as s2_ice.py (lake_mask_<SITE>.npz), sampled at each 20 m
mask-pixel centre.

Coverage note: Sentinel-1B failed in Dec 2021 and acquisitions over this region nearly stopped
until Sentinel-1C (2025). There are ~20 scenes per winter for 2017-2021, 7 in 2022, none in
2023-2024, 2 in 2025, ~21 in 2026.

Output: data/sentinel1/s1_<SITE>.csv   date, orbit, vv_db, vh_db (lake medians), n_px
"""
import os
import warnings
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import pandas as pd
import planetary_computer as pc
import pystac_client
import rasterio
from pyproj import Transformer
from rasterio.windows import from_bounds

import s2_ice

warnings.filterwarnings("ignore")
os.environ.pop("CPL_VSIL_CURL_ALLOWED_EXTENSIONS", None)   # set by s2_ice; blocks signed .tiff?… URLs
OUT = os.path.join("data", "sentinel1")
PC = "https://planetarycomputer.microsoft.com/api/stac/v1"


def mask_points(site, lat, lon):
    """Lake-mask pixel centres as lon/lat, using the S2 tile grid the mask was built on."""
    z = np.load(os.path.join(s2_ice.OUT, f"lake_mask_{site}.npz"))
    mask, tile = z["mask"], str(z["tile"])
    item = next(i for i in s2_ice.search(lat, lon, "2021-07-01", "2021-08-31", max_cloud=20) if s2_ice.tile_of(i) == tile)
    _, tr, crs = s2_ice.read_scl(item, lat, lon)
    rows, cols = np.nonzero(mask)
    xs, ys = rasterio.transform.xy(tr, rows, cols)
    lons, lats = Transformer.from_crs(crs, "EPSG:4326", always_xy=True).transform(xs, ys)
    return np.array(lons), np.array(lats)


def sample(item, lons, lats):
    try:
        out = {}
        for b in ("vv", "vh"):
            with rasterio.open(pc.sign(item.assets[b].href)) as src:
                xs, ys = Transformer.from_crs("EPSG:4326", src.crs, always_xy=True).transform(lons, lats)
                win = from_bounds(xs.min() - 30, ys.min() - 30, xs.max() + 30, ys.max() + 30, src.transform).round_offsets().round_lengths()
                a = src.read(1, window=win, boundless=True, fill_value=np.nan).astype("float64")
                r, c = rasterio.transform.rowcol(src.window_transform(win), xs, ys)
                v = a[np.clip(r, 0, a.shape[0] - 1), np.clip(c, 0, a.shape[1] - 1)]
                v = v[np.isfinite(v) & (v > 0)]
                out[b] = (10 * np.log10(np.median(v)), v.size) if v.size else (np.nan, 0)
        p = item.properties
        return {"id": item.id, "date": item.datetime.strftime("%Y-%m-%d"),
                "orbit": f"{p.get('sat:orbit_state', '')[:3]}{p.get('sat:relative_orbit', '')}",
                "vv_db": round(out["vv"][0], 2), "vh_db": round(out["vh"][0], 2), "n_px": out["vv"][1]}
    except Exception:
        return None


def main():
    os.makedirs(OUT, exist_ok=True)
    cat = pystac_client.Client.open(PC)
    for site, (lat, lon) in s2_ice.LAKES.items():
        lons, lats = mask_points(site, lat, lon)
        path = os.path.join(OUT, f"s1_{site}.csv")
        done = pd.read_csv(path) if os.path.exists(path) else pd.DataFrame(columns=["id"])
        items = list(cat.search(collections=["sentinel-1-rtc"], intersects={"type": "Point", "coordinates": [lon, lat]},
                                datetime=f"{s2_ice.FIRST_WINTER - 1}-10-01/{s2_ice.LAST_WINTER}-05-31").items())
        items = [i for i in items if i.datetime.month in (10, 11, 12, 1, 2, 3, 4, 5) and i.id not in set(done["id"])]
        print(f"{site}: {len(lons)} lake pixels, {len(items)} new Sentinel-1 scenes")
        with ThreadPoolExecutor(8) as ex:
            rows = [r for r in ex.map(lambda it: sample(it, lons, lats), items) if r]
        df = pd.concat([done, pd.DataFrame(rows)], ignore_index=True).drop_duplicates("id").sort_values("date")
        df.to_csv(path, index=False)
        print(f"{site}: {len(df)} scenes saved to {path}")


if __name__ == "__main__":
    main()
