#!/usr/bin/env python3
"""Study-area map for the dashboard: land cover background plus outlines, sites and a locator.

Land cover: NLCD 2021 (data/landscape/nlcd2021.tif) grouped into forest, wetland, open water, developed and open land.
Lake outlines: USGS NHD (data/landscape/nhd_lakes.geojson). State lines: US Census TIGERweb (generalized). Locator: Natural Earth 1:50m.
Out: assets/study_area_landcover.png, data/landscape/study_map.json   (build_dashboard.py reads the JSON)
Run: .venv/bin/python study_map.py
"""
import json
import math
import os
import urllib.parse
import urllib.request

import numpy as np
import rasterio
from PIL import Image
from rasterio.transform import from_bounds
from rasterio.warp import Resampling, reproject
from shapely.geometry import LineString, box, mapping, shape
from shapely.ops import unary_union

W, E, S, N = -90.0, -89.2, 45.87, 46.30
K = math.cos(math.radians((S + N) / 2))
PW = 700
PH = round(PW * (N - S) / ((E - W) * K))
GROUP = {11: "water", 90: "wetland", 95: "wetland", 41: "forest", 42: "forest", 43: "forest", 21: "developed", 22: "developed", 23: "developed", 24: "developed"}
COLOR = {"forest": (126, 166, 120), "wetland": (186, 164, 122), "water": (120, 170, 214), "developed": (176, 110, 104), "open": (214, 214, 186)}
NTL = {"Trout": "TR", "Sparkling": "SP", "Crystal": "CR", "Big Muskellunge": "BM", "Allequash": "AL"}


def get(url):
    return json.load(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "neon-lake-ice-research/1.0"}), timeout=120))


def px(lon, lat):
    return [round((lon - W) / (E - W) * PW, 1), round((N - lat) / (N - S) * PH, 1)]


def path(g, f=px):
    polys = [g] if g.geom_type == "Polygon" else [p for p in getattr(g, "geoms", []) if p.geom_type == "Polygon"]
    return "".join("M" + "L".join(",".join(map(str, f(*c[:2]))) for c in r.coords) + "Z" for p in polys for r in [p.exterior, *p.interiors])


def main():
    w2, h2 = PW * 2, PH * 2
    with rasterio.open("data/landscape/nlcd2021.tif") as r:
        a = np.zeros((h2, w2), "uint8")
        reproject(rasterio.band(r, 1), a, dst_transform=from_bounds(W, S, E, N, w2, h2), dst_crs="EPSG:4326", resampling=Resampling.mode)
    rgb = np.zeros((h2, w2, 3), "uint8")
    rgb[:] = COLOR["open"]
    for k, g in GROUP.items():
        rgb[a == k] = COLOR[g]
    Image.fromarray(rgb).quantize(8).save("assets/study_area_landcover.png", optimize=True)
    land = a[a != 11]
    share = {g: round(float(np.isin(land, [k for k, v in GROUP.items() if v == g]).mean()), 3) for g in ("forest", "wetland", "developed")}

    F = json.load(open("data/landscape/nhd_lakes.geojson"))["features"]
    from s2_ice import LAKES
    from shapely.geometry import Point
    G = [(f["properties"], shape(f["geometry"])) for f in F]
    out = {"w": PW, "h": PH, "bounds": [W, E, S, N], "land": share, "lakes": {}, "ntl": []}
    for s, (lat, lon) in LAKES.items():
        p, g = min(G, key=lambda t: t[1].distance(Point(lon, lat)))
        c = g.centroid
        out["lakes"][s] = {"path": path(g), "xy": px(c.x, c.y), "ha": round(p["AREASQKM"] * 100)}
    for name in NTL:
        m = [t for t in G if (t[0]["GNIS_NAME"] or "").lower().startswith(name.lower() + " lake") and -89.75 < t[1].centroid.x < -89.55 and 45.95 < t[1].centroid.y < 46.12]
        if m:
            p, g = max(m, key=lambda t: t[0]["AREASQKM"])
            out["ntl"].append({"name": name, "path": path(g.simplify(.0004)), "xy": px(g.centroid.x, g.centroid.y)})
    out["sites"] = [{"name": "UNDE tower (NEON)", "kind": "tower", "xy": px(-89.537254, 46.23391)}, {"name": "South Sparkling Bog", "kind": "bog", "xy": px(-89.705, 46.003)},
                    {"name": "Minocqua weather station", "kind": "station", "xy": px(-89.7322, 45.8865)}]
    q = urllib.parse.urlencode({"where": "STUSAB IN ('WI','MI')", "outFields": "STUSAB", "outSR": 4326, "f": "geojson", "geometry": f"{W},{S},{E},{N}", "geometryType": "esriGeometryEnvelope", "inSR": 4326})
    st = get("https://tigerweb.geo.census.gov/arcgis/rest/services/Generalized_ACS2023/State_County/MapServer/7/query?" + q)["features"]
    P = {f["properties"]["STUSAB"]: shape(f["geometry"]).buffer(0) for f in st}
    line = P["WI"].boundary.intersection(box(W, S, E, N))
    segs = [line] if isinstance(line, LineString) else [x for x in line.geoms if x.geom_type == "LineString"]
    out["border"] = "".join("M" + "L".join(",".join(map(str, px(*c[:2]))) for c in x.coords) for x in segs)
    # locator: upper Midwest, 190 px wide
    lw, (a0, a1, b0, b1) = 190, (-98, -81, 41.3, 49.6)
    kk = math.cos(math.radians(45.4))
    lh = round(lw * (b1 - b0) / ((a1 - a0) * kk))
    lp = lambda lon, lat: [round((lon - a0) / (a1 - a0) * lw, 1), round((b1 - lat) / (b1 - b0) * lh, 1)]
    ne = "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/"
    bx = box(a0, b0, a1, b1)
    states = [(f["properties"], shape(f["geometry"]).buffer(0).intersection(bx).simplify(.04)) for f in get(ne + "ne_50m_admin_1_states_provinces.geojson")["features"]]
    lakes = unary_union([shape(f["geometry"]).buffer(0).intersection(bx) for f in get(ne + "ne_50m_lakes.geojson")["features"] if (f["properties"].get("name") or "").startswith("Lake")]).simplify(.04)
    out["loc"] = {"w": lw, "h": lh, "states": [path(g, lp) for p, g in states if not g.is_empty], "wi": next(path(g, lp) for p, g in states if p.get("name") == "Wisconsin"),
                  "lakes": path(lakes, lp), "box": [*lp(W, N), *lp(E, S)]}
    from pyproj import Geod
    (la, lo), (la2, lo2) = LAKES["CRAM"], LAKES["LIRO"]
    out["km_apart"] = round(Geod(ellps="WGS84").inv(lo, la, lo2, la2)[2] / 1000, 1)
    out["px_per_km"] = round(PW / ((E - W) * K * 111.32), 3)
    json.dump(out, open("data/landscape/study_map.json", "w"), separators=(",", ":"))
    print({k: (v if len(str(v)) < 200 else len(str(v))) for k, v in out.items()}, os.path.getsize("assets/study_area_landcover.png"), [n["name"] for n in out["ntl"]], {k: (v["ha"], v["xy"]) for k, v in out["lakes"].items()})


if __name__ == "__main__":
    main()
