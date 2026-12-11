#!/usr/bin/env python3
"""Landscape inventory of lakes in the Northern Highland Lake District (Vilas / Oneida area, WI)
and a *hypothesis* map of where winter under-ice light limitation should be strongest.

Lakes:      USGS NHD 'Waterbody - Large Scale' (ftype 390 lake/pond, 436 reservoir), >= 5 ha
            (data/landscape/nhd_lakes.geojson, fetched from hydro.nationalmap.gov).
Land cover: NLCD 2021 (30 m) from MRLC (data/landscape/nlcd2021.tif, EPSG:5070).
Colour:     Sentinel-2 L2A, clear July-September scenes (Earth Search), lake-median reflectance in
            B02 (blue), B03 (green), B04 (red) over each lake eroded by 20 m. Brown (high DOC / CDOM)
            water absorbs blue, so the blue:green ratio falls as water colour increases.

Per-lake attributes
  area_ha, perimeter_m, sdi (shoreline development = P / (2 sqrt(pi A))), fetch_m (long side of the
  minimum rotated rectangle), forest100 (% tree cover - NLCD 41/42/43/90 - in a 100 m land ring),
  wetland500 (% NLCD 90/95 in a 500 m land ring), bg_ratio (blue:green), n_scenes.
Index (hypothesis, unweighted): winter light-limitation potential = mean of z-scores of
  colour (-bg_ratio), shelter (forest100) and small fetch (-log fetch). Higher = darker under ice is
  *expected*. The weights are not calibrated; see lake_ice_research_ideas.md.

Run: .venv/bin/python landscape_lakes.py
Output: data/landscape/lake_inventory.csv
"""
import json
import os
import warnings
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import pandas as pd
import rasterio
from pyproj import Transformer
from pystac_client import Client
from rasterio.features import rasterize
from rasterio.windows import from_bounds
from shapely.geometry import mapping, shape
from shapely.ops import transform as shp_transform, unary_union

warnings.filterwarnings("ignore")
os.environ.update({"GDAL_DISABLE_READDIR_ON_OPEN": "EMPTY_DIR", "AWS_NO_SIGN_REQUEST": "YES"})
D = os.path.join("data", "landscape")
STAC = "https://earth-search.aws.element84.com/v1"
TREES, WET = {41, 42, 43, 90}, {90, 95}


def fetch_inputs():
    """Download NHD lake polygons and NLCD 2021 land cover for the district if not present."""
    import urllib.parse
    import urllib.request
    from rasterio.merge import merge
    os.makedirs(D, exist_ok=True)
    ua = {"User-Agent": "neon-lake-ice-research-script/1.0"}
    gj = os.path.join(D, "nhd_lakes.geojson")
    if not os.path.exists(gj):
        U, feats, off = "https://hydro.nationalmap.gov/arcgis/rest/services/nhd/MapServer/12/query", [], 0
        while True:
            q = dict(geometry="-90.05,45.55,-88.90,46.30", geometryType="esriGeometryEnvelope", inSR=4326,
                     spatialRel="esriSpatialRelIntersects", where="ftype IN (390,436) AND areasqkm >= 0.05",
                     outFields="permanent_identifier,gnis_name,ftype,areasqkm", outSR=4326, f="geojson",
                     resultOffset=off, resultRecordCount=1000)
            r = json.load(urllib.request.urlopen(urllib.request.Request(U + "?" + urllib.parse.urlencode(q), headers=ua), timeout=300))
            feats += r.get("features", [])
            if len(r.get("features", [])) < 1000:
                break
            off += 1000
        json.dump({"type": "FeatureCollection", "features": feats}, open(gj, "w"))
    tif = os.path.join(D, "nlcd2021.tif")
    if not os.path.exists(tif):     # MRLC WCS, in 4 parts (single large requests can arrive truncated)
        X0, X1, Y0, Y1 = 450789, 562620, 2509847, 2622252
        XM, YM, parts = (X0 + X1) // 2, (Y0 + Y1) // 2, []
        for xr in ((X0, XM), (XM, X1)):
            for yr in ((Y0, YM), (YM, Y1)):
                u = ("https://www.mrlc.gov/geoserver/mrlc_download/wcs?service=WCS&version=2.0.1&request=GetCoverage"
                     f"&coverageid=mrlc_download__NLCD_2021_Land_Cover_L48&subset=X({xr[0]},{xr[1]})&subset=Y({yr[0]},{yr[1]})&format=image/geotiff")
                pth = os.path.join(D, f"nlcd_part{len(parts)}.tif")
                open(pth, "wb").write(urllib.request.urlopen(urllib.request.Request(u, headers=ua), timeout=300).read())
                parts.append(pth)
        srcs = [rasterio.open(x) for x in parts]
        arr, tr = merge(srcs)
        prof = srcs[0].profile
        prof.update(height=arr.shape[1], width=arr.shape[2], transform=tr, compress="deflate", tiled=True)
        with rasterio.open(tif, "w", **prof) as dst:
            dst.write(arr)
        for x in parts:
            os.remove(x)


def load_lakes():
    j = json.load(open(os.path.join(D, "nhd_lakes.geojson")))
    to = Transformer.from_crs(4326, 5070, always_xy=True)
    rows = []
    for f in j["features"]:
        p = {k.lower(): v for k, v in f["properties"].items()}
        g = shape(f["geometry"]).buffer(0)
        g5 = shp_transform(lambda x, y, z=None: to.transform(x, y), g)
        rows.append({"id": p["permanent_identifier"], "name": p.get("gnis_name") or "", "geom4326": g, "geom": g5})
    L = pd.DataFrame(rows)
    L["area_ha"] = L["geom"].apply(lambda g: g.area / 1e4)
    L = L[L["area_ha"] >= 5].reset_index(drop=True)
    L["perimeter_m"] = L["geom"].apply(lambda g: g.length)
    L["sdi"] = L["perimeter_m"] / (2 * np.sqrt(np.pi * L["area_ha"] * 1e4))
    def fetch(g):
        r = g.minimum_rotated_rectangle
        xs, ys = r.exterior.coords.xy
        e = [np.hypot(xs[i + 1] - xs[i], ys[i + 1] - ys[i]) for i in range(4)]
        return max(e)
    L["fetch_m"] = L["geom"].apply(fetch)
    c = L["geom4326"].apply(lambda g: g.representative_point())
    L["lat"], L["lon"] = c.apply(lambda p: p.y), c.apply(lambda p: p.x)
    return L


def landcover(L):
    with rasterio.open(os.path.join(D, "nlcd2021.tif")) as src:
        lc = src.read(1)
        tr = src.transform
    allwater = unary_union(list(L["geom"]))
    f100, w500 = [], []
    for g in L["geom"]:
        out = []
        for dist, cls in ((100, TREES), (500, WET)):
            ring = g.buffer(dist).difference(g).difference(allwater)
            if ring.is_empty:
                out.append(np.nan)
                continue
            minx, miny, maxx, maxy = ring.bounds
            win = from_bounds(minx, miny, maxx, maxy, tr).round_offsets().round_lengths()
            r0, c0 = int(win.row_off), int(win.col_off)
            sub = lc[max(r0, 0):r0 + int(win.height), max(c0, 0):c0 + int(win.width)]
            if sub.size == 0:
                out.append(np.nan)
                continue
            m = rasterize([(mapping(ring), 1)], out_shape=sub.shape,
                          transform=rasterio.windows.transform(rasterio.windows.Window(max(c0, 0), max(r0, 0), sub.shape[1], sub.shape[0]), tr),
                          fill=0).astype(bool)
            v = sub[m]
            v = v[(v != 0) & (v != 11)]                    # drop no-data and open water
            out.append(100 * np.isin(v, list(cls)).mean() if v.size else np.nan)
        f100.append(out[0])
        w500.append(out[1])
    L["forest100"], L["wetland500"] = f100, w500
    return L


def colour(L, years=(2022, 2023, 2024), max_scenes=4):
    """Lake-median blue/green/red from a few very clear summer Sentinel-2 scenes per MGRS tile."""
    cat = Client.open(STAC)
    bbox = [L["lon"].min() - 0.02, L["lat"].min() - 0.02, L["lon"].max() + 0.02, L["lat"].max() + 0.02]
    items = []
    for y in years:
        items += list(cat.search(collections=["sentinel-2-l2a"], bbox=bbox, datetime=f"{y}-07-01/{y}-09-15",
                                 query={"eo:cloud_cover": {"lt": 3}}, max_items=300).items())
    by_tile = {}
    for it in sorted(items, key=lambda i: i.properties["eo:cloud_cover"]):
        t = it.properties.get("grid:code") or it.properties.get("s2:mgrs_tile")
        by_tile.setdefault(t, [])
        if len(by_tile[t]) < max_scenes:
            by_tile[t].append(it)
    print("tiles/scenes:", {k: len(v) for k, v in by_tile.items()})
    acc = {i: [] for i in L.index}

    def per_scene(it):
        res = {}
        with rasterio.open(it.assets["scl"].href) as s:
            crs, tr20, shp = s.crs, s.transform, (s.height, s.width)
            scl = s.read(1)
        to = Transformer.from_crs(5070, crs, always_xy=True)
        bands = {}
        for k in ("blue", "green", "red"):
            with rasterio.open(it.assets[k].href) as s:
                bands[k] = s.read(1, out_shape=shp, resampling=rasterio.enums.Resampling.average).astype("float32") / 1e4
        shapes = []
        for i, g in L["geom"].items():
            gi = shp_transform(lambda x, y, z=None: to.transform(x, y), g.buffer(-20))
            if not gi.is_empty:
                shapes.append((mapping(gi), i + 1))
        lab = rasterize(shapes, out_shape=shp, transform=tr20, fill=0, dtype="int32")
        ok = (lab > 0) & (scl == 6)                         # SCL water only (no cloud, shadow, glint-as-other)
        idx = lab[ok] - 1
        df = pd.DataFrame({"i": idx, "b": bands["blue"][ok], "g": bands["green"][ok], "r": bands["red"][ok]})
        g = df.groupby("i").agg(b=("b", "median"), g=("g", "median"), r=("r", "median"), n=("b", "size"))
        for i, row in g[g["n"] >= 10].iterrows():
            res[i] = (row.b, row.g, row.r)
        return res

    with ThreadPoolExecutor(4) as ex:
        for res in ex.map(per_scene, [it for v in by_tile.values() for it in v]):
            for i, v in res.items():
                acc[i].append(v)
    med = {i: np.median(np.array(v), axis=0) if v else (np.nan,) * 3 for i, v in acc.items()}
    L["blue"], L["green"], L["red"] = [[med[i][k] for i in L.index] for k in range(3)]
    L["n_scenes"] = [len(acc[i]) for i in L.index]
    L["bg_ratio"] = L["blue"] / L["green"]
    return L


def zs(x):
    return (x - x.mean()) / x.std()


def main():
    fetch_inputs()
    L = load_lakes()
    print(f"{len(L)} lakes >= 5 ha")
    L = landcover(L)
    L = colour(L)
    ok = L[["bg_ratio", "forest100", "fetch_m"]].notna().all(axis=1)
    L.loc[ok, "z_colour"] = zs(-L.loc[ok, "bg_ratio"])
    L.loc[ok, "z_shelter"] = zs(L.loc[ok, "forest100"])
    L.loc[ok, "z_smallfetch"] = zs(-np.log(L.loc[ok, "fetch_m"]))
    L["light_limitation_index"] = L[["z_colour", "z_shelter", "z_smallfetch"]].mean(axis=1)
    out = L.drop(columns=["geom", "geom4326"])
    out.to_csv(os.path.join(D, "lake_inventory.csv"), index=False)
    # simplified outlines for mapping
    simp = [{"type": "Feature", "properties": {"id": r.id}, "geometry": mapping(r.geom4326.simplify(0.0004, preserve_topology=True))}
            for r in L.itertuples()]
    json.dump({"type": "FeatureCollection", "features": simp}, open(os.path.join(D, "lakes_simplified.geojson"), "w"))
    print(out[["area_ha", "fetch_m", "sdi", "forest100", "wetland500", "bg_ratio", "n_scenes", "light_limitation_index"]].describe().round(3))


if __name__ == "__main__":
    main()
