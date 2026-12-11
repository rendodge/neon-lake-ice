#!/usr/bin/env python3
"""Independent test of the Sentinel-2 ice method on NTL-LTER lakes (Trout Lake area, WI).

The classification rules in s2_ice.py were tuned on Crampton and Little Rock. Here they are applied
UNCHANGED to five NTL-LTER lakes and compared with the lakes' observed ice-on / ice-off dates
(EDI knb-lter-ntl.32, "Ice Duration - Trout Lake Area"; download it yourself, see below).
For a head-to-head comparison, dates are also derived from Sentinel-2's built-in scene
classification (SCL) snow/ice class with the same date rules.

Lake outlines come from OpenStreetMap (data/ntl/ntl_lakes_osm.json + polygons fetched here) and are
rasterised onto the Sentinel-2 20 m grid, then eroded by one pixel.

Run with the project venv:  .venv/bin/python ntl_test.py
Inputs:  data/ntl/ntl32_v10.csv  (EDI knb-lter-ntl.32: lakeid, year, lastopen, ice_on, lastice, ice_off, duration)
Outputs: data/ntl/sentinel2/scenes_<LAKE>.csv, data/ntl/ntl_s2_dates.csv, data/ntl/ntl_validation.csv
"""
import glob
import json
import os
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import pandas as pd
import rasterio
from pyproj import Transformer
from rasterio.features import rasterize
from scipy import ndimage
from shapely.geometry import mapping, shape
from shapely.ops import transform as shp_transform

import s2_ice

D = os.path.join("data", "ntl")
OUT = os.path.join(D, "sentinel2")
H = {"User-Agent": "neon-lake-ice-research-script/1.0"}


def osm_polygon(name):
    path = os.path.join(D, "osm_polygons.json")
    cache = json.load(open(path)) if os.path.exists(path) else {}
    if name not in cache:
        q = urllib.parse.urlencode({"q": f"{name}, Vilas County, Wisconsin", "format": "json", "limit": 3, "polygon_geojson": 1})
        r = json.load(urllib.request.urlopen(urllib.request.Request("https://nominatim.openstreetmap.org/search?" + q, headers=H), timeout=60))
        r = [x for x in r if x.get("geojson", {}).get("type") in ("Polygon", "MultiPolygon")]
        cache[name] = r[0]["geojson"]
        json.dump(cache, open(path, "w"))
        time.sleep(1.1)
    return shape(cache[name])


def lake_setup(code, info):
    """Pick tile, window half-size and a lake mask on that tile's SCL grid."""
    poly = osm_polygon(info["name"])
    lat, lon = info["lat"], info["lon"]
    bb = info["bbox"]
    half = min(4200, max(900, 0.5 * max((bb[1] - bb[0]) * 111000, (bb[3] - bb[2]) * 77000) + 300))
    s2_ice.HALF = half
    items = s2_ice.search(lat, lon, "2021-07-01", "2021-08-31", max_cloud=20)
    tile = pd.Series([s2_ice.tile_of(i) for i in items]).mode()[0]
    it = next(i for i in items if s2_ice.tile_of(i) == tile)
    scl, tr, crs = s2_ice.read_scl(it, lat, lon)
    to = Transformer.from_crs("EPSG:4326", crs, always_xy=True)
    p = shp_transform(lambda x, y, z=None: to.transform(x, y), poly)
    m = rasterize([(mapping(p), 1)], out_shape=scl.shape, transform=tr, fill=0).astype(bool)
    m = ndimage.binary_erosion(m)
    return tile, half, m


def run_lake(code, info):
    os.makedirs(OUT, exist_ok=True)
    tile, half, mask = lake_setup(code, info)
    lat, lon = info["lat"], info["lon"]
    s2_ice.HALF = half
    items = []
    for w in range(s2_ice.FIRST_WINTER, s2_ice.LAST_WINTER + 1):
        items += s2_ice.search(lat, lon, f"{w - 1}-10-01", f"{w}-05-31")
    items = [i for i in items if s2_ice.tile_of(i) == tile]
    path = os.path.join(OUT, f"scenes_{code}.csv")
    done = pd.read_csv(path) if os.path.exists(path) else pd.DataFrame(columns=["id"])
    todo = [i for i in items if i.id not in set(done["id"])]
    print(f"{code} {info['name']}: tile {tile}, window ±{half:.0f} m, {mask.sum()} lake px, {len(items)} scenes, {len(todo)} to read")
    with ThreadPoolExecutor(8) as ex:
        rows = [r for r in ex.map(s2_ice.scene_stats, [(i, lat, lon, mask) for i in todo]) if r]
    df = pd.concat([done, pd.DataFrame(rows)], ignore_index=True).drop_duplicates("id").sort_values("date")
    df.to_csv(path, index=False)
    return df, int(mask.sum())


def scl_dates(code, df):
    """Same date rules, but using SCL's snow/ice share (ice_frac_scl) instead of reflectance."""
    d = df[(df["valid_frac"] >= 0.6) & df["ice_frac_scl"].notna()].copy()
    d["ice_frac"] = d["ice_frac_scl"]
    return s2_ice.ice_dates(code, d.assign(green_median=1.0, nir_median=1.0)) if False else _dates_from_frac(code, d)


def _dates_from_frac(code, d):
    d = d.copy()
    d["date"] = pd.to_datetime(d["date"])
    d = d.groupby("date", as_index=False)["ice_frac"].mean()
    d["winter"] = d["date"].dt.year + (d["date"].dt.month >= 10).astype(int)
    out = []
    for w, g in d.groupby("winter"):
        g = g.sort_values("date").reset_index(drop=True)
        iced, open_ = g["ice_frac"] >= 0.8, g["ice_frac"] < 0.2
        rec = {"site": code, "winter": int(w)}
        for k in g.index[iced]:
            later = g[(g["date"] > g.at[k, "date"]) & (g["date"] < pd.Timestamp(w, 2, 1))]
            if not (later["ice_frac"] < 0.2).any():
                prev = g[(g.index < k) & open_]
                if len(prev):
                    a, b = prev["date"].iloc[-1], g.at[k, "date"]
                    rec["ice_on"] = (a + (b - a) / 2).strftime("%Y-%m-%d")
                break
        if iced.any():
            li = g.index[iced][-1]
            nxt = g[(g.index > li) & open_]
            if len(nxt):
                a, b = g.at[li, "date"], nxt["date"].iloc[0]
                rec["ice_off"] = (a + (b - a) / 2).strftime("%Y-%m-%d")
        out.append(rec)
    return out


def load_observed():
    fs = [f for f in glob.glob(os.path.join(D, "*.csv")) if not os.path.basename(f).startswith("ntl_")]
    if not fs:
        return None
    o = pd.read_csv(fs[0])
    o.columns = [c.lower() for c in o.columns]
    o["lakeid"] = o["lakeid"].str.upper()
    for c in ("ice_on", "ice_off"):
        o[c] = pd.to_datetime(o[c], errors="coerce")
    # winter = NTL's "year" column (the year of ice-off), else derived from the dates
    if "year" in o:
        o["winter"] = o["year"].astype(int)
    else:
        o["winter"] = np.where(o["ice_off"].notna(), o["ice_off"].dt.year, o["ice_on"].dt.year + (o["ice_on"].dt.month >= 10))
    return o.groupby(["lakeid", "winter"]).agg(obs_on=("ice_on", "min"), obs_off=("ice_off", "max")).reset_index()


def main():
    lakes = json.load(open(os.path.join(D, "ntl_lakes_osm.json")))
    refl, scl = [], []
    for code, info in lakes.items():
        df, npx = run_lake(code, info)
        r = s2_ice.ice_dates(code, df)
        for x in r:
            x["lake_px"] = npx
        refl += r
        scl += scl_dates(code, df)
    R = pd.DataFrame(refl)
    S = pd.DataFrame(scl).rename(columns={"ice_on": "scl_ice_on", "ice_off": "scl_ice_off"})
    R = R.merge(S, on=["site", "winter"], how="left")
    R.to_csv(os.path.join(D, "ntl_s2_dates.csv"), index=False)
    obs = load_observed()
    if obs is None:
        print("No NTL ice CSV found in data/ntl/ yet - satellite dates saved; rerun after adding it.")
        print(R[["site", "winter", "ice_on", "ice_on_pm_days", "ice_off", "ice_off_pm_days", "scl_ice_on", "scl_ice_off"]].to_string(index=False))
        return
    V = R.merge(obs, left_on=["site", "winter"], right_on=["lakeid", "winter"], how="inner")
    for k in ("on", "off"):
        V[f"err_{k}"] = (pd.to_datetime(V[f"ice_{k}"]) - V[f"obs_{k}"]).dt.days
        V[f"scl_err_{k}"] = (pd.to_datetime(V[f"scl_ice_{k}"]) - V[f"obs_{k}"]).dt.days
    V.to_csv(os.path.join(D, "ntl_validation.csv"), index=False)
    for k in ("on", "off"):
        for lab, c in (("reflectance method", f"err_{k}"), ("built-in SCL label", f"scl_err_{k}")):
            e = V[c].dropna()
            print(f"ice-{k} {lab:20s}: n={len(e):3d} found of {len(V)}; MAE {e.abs().mean():5.1f} d; median |err| {e.abs().median():4.1f} d; "
                  f"bias {e.mean():+5.1f} d; within 7 d {int((e.abs() <= 7).sum())}")


if __name__ == "__main__":
    main()
