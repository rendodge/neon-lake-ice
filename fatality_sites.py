#!/usr/bin/env python3
"""Location, size, depth and model suitability of each ice-fatality site -> data/ice_fatalities/sites.csv

Outlines/coordinates: OpenStreetMap Nominatim (only lake and county names are sent; cached in raw/osm_lakes.json),
with hand-set points where OSM had no usable hit. Maximum depth: MN DNR LakeFinder, WI DNR lake pages,
Michigan Inland Lake Contours (deepest mapped contour). Blank depth = not found (the model then samples 3-18 m).
"""
import html
import http.cookiejar
import json
import os
import re
import urllib.parse
import urllib.request

import pandas as pd
from pyproj import Geod
from shapely.geometry import shape

D = os.path.join("data", "ice_fatalities")
G = Geod(ellps="WGS84")
UA = {"User-Agent": "Mozilla/5.0 (lake-ice-research-script/1.0)"}

# fit: A = ordinary lake/pond/flowage ice; B = modelled but shaky (large Great Lakes bay, river-influenced water, or
# unnamed water where only the area is known); N = the model does not apply. why = reason for B/N.
# hazard = a known local weak spot or open water at the site: modelled ice is the lake's typical ice, NOT the ice that failed.
# keys are "STATE date"; loc overrides are (lat, lon, precision)
FIT = {
    "MI 2015-01-14": ("B", "shallow river bayou"), "MI 2015-01-16": ("B", "Great Lakes bay"), "MI 2015-01-29": ("N", "power-plant warm-water outflow"),
    "MI 2016-12-16": ("B", "lake not named; township centre used"), "MI 2017-01-25": ("B", "Great Lakes connecting water, currents"),
    "MN 2017-02-28": ("N", "manure pit, not water ice"), "MI 2018-02-04": ("B", "Great Lakes bay; drifting, ridged ice"),
    "MI 2018-03-19": ("N", "location not identified"), "MI 2018-12-09": ("A", ""), "MI 2019-02-01": ("B", "canal with flow between lakes"),
    "MI 2019-02-09": ("N", "flowing river"), "MN 2019-11-23": ("N", "flowing river"), "MI 2020-02-25": ("N", "Lake Michigan shelf ice"),
    "WI 2018-01-29": ("B", "river impoundment with current"), "MI 2018-01-16": ("B", "river impoundment with current"),
    "WI 2024-12-01": ("B", "St. Louis River estuary bay"), "WI 2024-12-09": ("B", "Great Lakes bay"), "WI 2025-01-19": ("B", "Lake Superior bay"),
    "WI 2025-02-27": ("B", "St. Louis River estuary bay"), "MN 2026-02-13": ("N", "flowing river"), "WI 2026-03-23": ("B", "edge of lake, not clearly a break-through"),
    "MI 2020-02-29": ("B", "Great Lakes bay"), "MI 2021-01-21": ("B", "Great Lakes bay"), "MI 2023-02-18": ("B", "Great Lakes bay at a river mouth"), "MI 2024-02-25": ("B", "Great Lakes bay"),
    "MI 2024-01-21": ("B", "Great Lakes bay"), "MI 2024-02-06": ("B", "river impoundment near a dam"), "MI 2025-03-10": ("A", ""),
    "MI 2026-01-21": ("B", "private pond; township centre used"), "MI 2026-03-23": ("B", "quarry; township centre used"),
    "MN 2023-03-17": ("B", "pond not named; county centre used"), "MI 2016-02-13": ("A", ""),
}
HAZARD = {
    "MI 2015-01-14": "under a road bridge", "WI 2015-01-25": "ice crack", "MI 2015-01-16": "near pressure ridge", "MI 2016-02-13": "man-made hole",
    "WI 2016-02-14": "open water", "WI 2017-01-05": "inlet at bridge", "MI 2017-02-10": "open water in narrows", "WI 2018-03-02": "near creek inlet",
    "MN 2017-12-11": "open water refrozen hours earlier", "MN 2018-12-09": "pressure ridge", "WI 2018-12-29": "creek inlet / open water", "WI 2019-01-06": "open water near dam",
    "MI 2019-02-01": "flowing canal", "WI 2020-01-05": "river inlet", "MN 2020-02-22": "open water", "MN 2021-01-10": "river inlet", "WI 2021-01-19": "thin ice / open water",
    "MN 2021-01-28": "open water (news)", "MN 2023-01-07": "open water", "WI 2023-02-25": "channel", "WI 2025-01-30": "open water", "WI 2025-01-19": "open water",
    "WI 2025-02-01": "cracks", "WI 2026-03-23": "open shoreline water", "MI 2020-02-29": "1-inch ice in that area", "MI 2021-01-21": "open water at pressure crack", "MI 2023-02-18": "refrozen crack at river mouth",
    "MI 2024-02-06": "near a dam", "ND 2025-03-02": "near pressure ridge", "MI 2018-01-16": "thin river-fed ice", "MN 2015-03-03": "isolated weak spot",
}
# ice thickness at or near the hole as reported by the source, cm (low, high)
REPORTED = {
    "MN 2017-03-10": (1.3, 7.6, "ice 1/2 in to 3 in (sheriff)"), "MN 2017-12-11": (12.7, 15.2, "5-6 in near shore; the hole itself was hours-old ice"),
    "ND 2020-12-15": (7.6, 7.6, "about 3 in (sheriff)"), "MN 2021-12-24": (10.2, 12.7, "4-5 in (deputies)"), "MN 2024-01-12": (15.2, 15.2, "about 6 in"),
    "WI 2019-01-21": (2.5, 5.1, "1-2 in in that area (deputies)"), "WI 2015-01-25": (35.6, 35.6, "14 in measured where it went in, beside a 10-in-wide crack"),
    "MN 2017-11-25": (7.6, 25.4, "a few inches to nearly ten across the lake (anglers)"), "MI 2020-02-29": (2.5, 2.5, "about 1 in in that area (state police)"),
    "MI 2021-01-21": (10.2, 12.7, "4-5 in in the area, beside an open crack (DNR)"),
}
LOC = {
    "MI 2015-01-16": (45.80, -87.02, "bay"), "MI 2015-01-29": (43.65, -83.84, "bay"), "ND 2016-02-20": (47.60, -102.45, "reservoir arm, about 10 km"),
    "MN 2024-01-05": (47.33, -94.58, "lake"), "MN 2023-12-23": (46.86, -95.48, "lake, about 3 km"), "MN 2023-12-28": (48.90, -94.80, "large lake, south shore"),
    "MN 2023-04-18": (48.62, -93.20, "large lake"), "MI 2024-02-26": (43.70, -85.25, "township"), "MN 2026-02-15": (44.85, -93.24, "city"),
    "MI 2018-02-04": (43.83, -83.45, "bay shore"), "MI 2020-02-29": (44.25, -83.48, "bay"), "MI 2021-01-21": (45.78, -86.62, "bay"), "MI 2023-02-18": (45.77, -87.06, "bay"), "MI 2024-02-25": (45.88, -86.98, "bay"),
    "MI 2024-01-21": (43.98, -83.85, "bay shore"), "MI 2025-03-10": (42.93, -83.63, "township"), "MN 2017-02-28": (45.55, -94.60, "county"), "MN 2023-03-17": (46.60, -93.40, "county"), "WI 2024-12-09": (44.63, -87.98, "bay shore"),
    "MN 2017-12-16": (47.28, -93.60, "lake, about 3 km"), "WI 2016-12-09": (42.60, -88.49, "lake"), "MN 2015-02-01": (44.287, -96.242, "lake"),
}
QUERY = {
    "MI 2015-01-14": ("Millhouse Bayou", "Ottawa"), "WI 2017-01-05": ("Rice Lake", "Barron"), "MI 2017-01-25": ("Anchor Bay", "Macomb"),
    "MI 2020-12-17": ("Shakey Lakes", "Menominee"), "MI 2019-02-13": ("Lincoln Lake", "Kent"), "MI 2018-03-19": ("Beaver Pond Lake", ""),
    "WI 2019-01-06": ("Perch Lake", "Monroe"), "WI 2023-02-25": ("Lake Camelot", "Adams"), "WI 2024-12-01": ("Woodstock Bay", "Douglas"),
    "WI 2025-01-19": ("Chequamegon Bay", "Ashland"), "WI 2025-02-27": ("Kimballs Bay", "Douglas"), "MN 2024-12-02": ("Markgrafs Lake", "Washington"),
    "MI 2019-02-01": ("Sandy Bottom Lake", "Livingston"), "MI 2016-12-17": ("Big Bear Lake", "Otsego"), "MI 2018-02-17": ("Lake Lancer", "Gladwin"), "MI 2018-12-09": ("Battjes Park", "Kent"),
    "MI 2016-12-16": ("Vienna Township", "Montmorency"), "MI 2026-03-23": ("Sherman Township", "Iosco"), "MI 2026-01-21": ("Westphalia Township", "Clinton"),
    "WI 2026-03-23": ("Lake Kaubashine", "Oneida"), "MI 2024-02-06": ("Loud Dam Pond", "Iosco"), "MI 2020-02-25": ("Muskegon State Park", "Muskegon"),
}
# Great Lakes bays and estuaries: water depth near the site is what matters, so a local depth is ASSUMED (m)
LOCAL_DEPTH = {"MI 2018-02-04": 1.2, "MI 2020-02-29": 4, "MI 2021-01-21": 5, "MI 2023-02-18": 4, "MI 2024-02-25": 8, "MI 2015-01-16": 8, "MI 2024-01-21": 2,
               "MI 2017-01-25": 3, "WI 2024-12-09": 2.5, "WI 2025-01-19": 6, "WI 2024-12-01": 3, "WI 2025-02-27": 4.3}
ST = {"MN": "Minnesota", "WI": "Wisconsin", "MI": "Michigan", "ND": "North Dakota"}


def get(url, data=None, opener=None):
    r = urllib.request.Request(url, data=data, headers=UA)
    return (opener.open if opener else urllib.request.urlopen)(r, timeout=60).read()


def osm(q):
    p = os.path.join(D, "raw", "osm_lakes.json")
    cache = json.load(open(p)) if os.path.exists(p) else {}
    if q not in cache:
        import time
        cache[q] = json.loads(get("https://nominatim.openstreetmap.org/search?" + urllib.parse.urlencode(
            {"q": q, "format": "json", "limit": 6, "polygon_geojson": 1, "countrycodes": "us"})))
        time.sleep(1.2)
        json.dump(cache, open(p, "w"))
    return cache[q]


def mn_depth(name, county, lat, lon):
    core = re.sub(r"\b(Lake|of the)\b|'", " ", name).strip()
    core = re.sub(r"\s+", " ", core)
    best = None
    for n in {core, core.split()[0], name}:
        r = json.loads(get("https://maps.dnr.state.mn.us/cgi-bin/lakefinder/search.cgi?" + urllib.parse.urlencode({"name": n}))).get("results") or []
        for x in r:
            pt = (x.get("point") or {}).get("epsg:4326")
            z = (x.get("morphology") or {}).get("max_depth")
            if pt and z:
                k = G.inv(lon, lat, pt[0], pt[1])[2] / 1000
                if best is None or k < best[0]:
                    best = (k, float(z) * .3048, x["id"], (x.get("morphology") or {}).get("area"))
    return best if best and best[0] < (6 if 'Rainy' not in name else 60) else None


def wi_depth(name, county, ha):
    """WI DNR lake page with the same name in the county whose size is closest to the OSM outline."""
    op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
    base = "https://apps.dnr.wi.gov/lakes/lakepages/"
    strip = lambda t: re.sub(r"\s+", " ", re.sub("<[^>]+>", " ", t))
    s = get(base + "Search.aspx", opener=op).decode("utf8", "ignore")
    f = {k: html.unescape(v) for k, v in re.findall(r'type="hidden" name="([^"]+)"[^>]*value="([^"]*)"', s)}
    loc = [v for v, t in re.findall(r'<option[^>]*value="([^"]*)"[^>]*>([^<]*)<', s) if t.strip().lower().startswith(county.lower())]
    f.update({"ctl00$LeftPageContent$txtLakeName": name, "ctl00$LeftPageContent$btnSearchTop": "Search"})
    if loc:
        f["ctl00$LeftPageContent$selectLocation"] = loc[0]
    s = get(base + "Search.aspx", urllib.parse.urlencode(f).encode(), op).decode("utf8", "ignore")
    pages = []
    if re.search(r"maximum depth of", s):                      # a single match opens the lake page directly
        pages = [(strip(s), "single match")]
    else:
        for x in re.findall(r"<tr.*?</tr>", s, flags=re.S):
            w = re.search(r"wbic=(\d+)", x)
            c = [html.unescape(strip(v)).strip() for v in re.findall(r"<td.*?</td>", x, flags=re.S)]
            if w and len(c) >= 3 and county.lower() in c[1].lower() and name.lower().replace("lake", "").strip() in c[0].lower():
                pages.append((float(c[2].replace(",", "") or 0), w[1]))
        if pages and ha:
            pages.sort(key=lambda q: abs(q[0] * .4047 - ha))
            if abs(pages[0][0] * .4047 - ha) > 0.5 * ha:
                return None
        pages = [(strip(get(base + f"LakeDetail.aspx?wbic={q[1]}", opener=op).decode("utf8", "ignore")), "WBIC " + q[1]) for q in pages[:1]]
    for t, src in pages:
        m, a = re.search(r"maximum depth of ([\d,]+)", t), re.search(r"is an? ([\d,]+) acre", t)
        if m and (not ha or not a or abs(float(a[1].replace(",", "")) * .4047 - ha) <= 0.5 * ha):
            return 0, float(m[1].replace(",", "")) * .3048, "WI DNR " + src, None
    return None


def mi_depth(poly):
    b = poly.bounds
    u = "https://gisagocss.state.mi.us/arcgis/rest/services/OpenData/hydro/MapServer/4/query?" + urllib.parse.urlencode(
        {"geometry": ",".join(map(str, b)), "geometryType": "esriGeometryEnvelope", "inSR": 4326, "outFields": "*", "returnGeometry": "false", "f": "json"})
    r = json.loads(get(u)).get("features", [])
    z = [float(v) for a in r for k, v in a["attributes"].items() if "DEPTH" in k.upper() and v not in (None, "")]
    return (0, max(z) * .3048, "MI contours", None) if z and max(z) > 0 else None


WI_NAME = {"Lake Geneva": "Geneva Lake", "Lake Elizabeth": "Elizabeth Lake", "Lake Winnebago": "Winnebago", "Lake Como": "Como", "Lake Wisconsin": "Lake Wisconsin"}


def main():
    d = pd.read_csv(os.path.join(D, "ice_fatalities_2015_2026.csv"), keep_default_na=False)
    out = []
    for r in d.itertuples():
        key = f"{r.state} {r.date}"
        base = r.waterbody.split(" (")[0]
        n, c = QUERY.get(key, (base, r.county if "unknown" not in r.county else ""))
        hits = osm(f"{n}, {c + ' County, ' if c else ''}{ST[r.state]}")
        area = lambda h: abs(G.geometry_area_perimeter(shape(h["geojson"]))[0]) / 1e4 if "Polygon" in h["geojson"]["type"] else 0
        water = sorted([h for h in hits if h["class"] in ("natural", "water", "waterway") and h["type"] in ("water", "bay", "reservoir", "lake", "pond")], key=area, reverse=True)
        h = (water or hits or [None])[0]
        lat = lon = ha = None
        prec, poly = "lake outline (OSM)" if water else "area centre (OSM)", None
        if h:
            poly = shape(h["geojson"])
            p = poly.representative_point()
            lat, lon = p.y, p.x
            ha = area(h) if water and area(h) > 0 else None
        if key in LOC:
            lat, lon, prec = LOC[key]
            ha = ha if water and key in ("WI 2016-12-09",) else None
        fit, why = FIT.get(key, ("A", ""))
        z = None
        try:
            if fit != "N" and lat and n != "pond":
                if r.state == "MN":
                    z = mn_depth(n, c, lat, lon)
                elif r.state == "WI" and "Bay" not in n:  # bays have no lake page
                    z = wi_depth(WI_NAME.get(n, n), c.split()[0] if c else c, ha)
                elif r.state == "MI" and water:
                    z = mi_depth(poly)
        except Exception as e:
            print(key, n, "depth lookup failed:", str(e)[:80])
        if z and z[3] and ha is None:
            ha = float(z[3]) * .4047
        if key in LOCAL_DEPTH:
            z, ha = (0, LOCAL_DEPTH[key], "assumed local depth", None), 500
        rep = REPORTED.get(key, ("", "", ""))
        out.append({"incident_id": r.incident_id, "date": r.date, "waterbody": r.waterbody, "lat": round(lat, 4) if lat else "", "lon": round(lon, 4) if lon else "",
                    "location_precision": prec, "area_ha": round(ha, 1) if ha else "", "max_depth_m": round(z[1], 1) if z else "", "depth_source": z[2] if z else "",
                    "model_fit": fit, "model_fit_reason": why, "local_hazard": HAZARD.get(key, ""), "reported_ice_cm_lo": rep[0], "reported_ice_cm_hi": rep[1], "reported_ice_note": rep[2]})
    o = pd.DataFrame(out)
    o.to_csv(os.path.join(D, "sites.csv"), index=False)
    print(o.model_fit.value_counts().to_dict(), "| depth found:", (o.max_depth_m != "").sum(), "| no location:", (o.lat == "").sum())
    return o


if __name__ == "__main__":
    pd.set_option("display.width", 220, "display.max_rows", 200, "display.max_colwidth", 34)
    print(main()[["incident_id", "waterbody", "lat", "lon", "area_ha", "max_depth_m", "depth_source", "model_fit"]].to_string())
