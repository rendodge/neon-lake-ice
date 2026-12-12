"""Daily weather at any point in the lower 48, from the Regional Climate Centers' ACIS service (no key needed).

PRISM 4 km grid (grid 21): daily max/min temperature and precipitation. Snowfall: median of the stations reporting
within about 35 km, used only to decide whether precipitation fell as snow. Responses are cached as JSON.
Also: ice-on date estimated from air temperature (see ice_on_estimate).
"""
import json
import os
import time
import urllib.request

import numpy as np
import pandas as pd

CACHE = os.path.join("data", "ice_fatalities", "raw", "weather")
# freeze-up: ice forms when the exponentially smoothed daily mean air temperature (mean lag tau days) falls to THR.
# tau = A + B ln(max depth, m) + C ln(area, acres / 300). Fitted to 2,460 lake-winters (334 MN lakes, 2012-2025, MN DNR
# ice-in records); error on lakes left out of the fit: mean absolute 5.8 days, median +0.7, 10-90% -11.5 to +7.4 days.
A, B, C, THR = 4.0, 4.0, 1.0, -0.5


def post(url, body):
    for k in range(4):
        try:
            r = urllib.request.Request(url, data=json.dumps(body).encode(), headers={"Content-Type": "application/json", "User-Agent": "lake-ice-research-script/1.0"})
            return json.loads(urllib.request.urlopen(r, timeout=180).read())
        except Exception:
            if k == 3:
                raise
            time.sleep(4 * (k + 1))


def point(lat, lon, start, end, half=0.35):
    """DataFrame by date: t (daily mean, C), precip_mm, snowfall_cm (NaN where no station reported)."""
    os.makedirs(CACHE, exist_ok=True)
    p = os.path.join(CACHE, f"{lat:.3f}_{lon:.3f}_{start}_{end}.json")
    if not os.path.exists(p):
        # PRISM is blank over the Great Lakes: if so, step outward to the nearest cell with data
        for r in (0, .05, .1, .15, .2, .3):
            ring = [(0, 0)] if r == 0 else [(r, 0), (-r, 0), (0, r * 1.35), (0, -r * 1.35), (r, r * 1.35), (r, -r * 1.35), (-r, r * 1.35), (-r, -r * 1.35)]
            for dy, dx in ring:
                g = post("https://data.rcc-acis.org/GridData", {"loc": f"{lon + dx:.4f},{lat + dy:.4f}", "sdate": start, "edate": end, "grid": "21",
                                                               "elems": [{"name": n} for n in ("maxt", "mint", "pcpn")]}).get("data", [])
                if g and g[0][1] not in (-999, "M", None):
                    break
            else:
                continue
            break
        s = post("https://data.rcc-acis.org/MultiStnData", {"bbox": f"{lon - half * 1.35},{lat - half},{lon + half * 1.35},{lat + half}", "sdate": start,
                                                           "edate": end, "elems": [{"name": "snow"}], "meta": ["name"]}).get("data", [])
        json.dump({"grid": g, "snow": [x["data"] for x in s]}, open(p, "w"))
    j = json.load(open(p))
    g = pd.DataFrame(j["grid"], columns=["d", "x", "n", "p"]).set_index("d").apply(pd.to_numeric, errors="coerce").replace(-999, np.nan)
    g.index = pd.to_datetime(g.index)
    num = lambda v: 0.0 if v == "T" else pd.to_numeric(v, errors="coerce")
    sn = np.array([[num(v[0]) for v in x] for x in j["snow"]], dtype=float) if j["snow"] else np.full((1, len(g)), np.nan)
    with np.errstate(all="ignore"):
        import warnings
        warnings.simplefilter("ignore")
        med = np.nanmedian(sn, axis=0)
    return pd.DataFrame({"t": ((g.x + g.n) / 2 - 32) / 1.8, "precip_mm": g.p * 25.4, "snowfall_cm": med * 2.54}, index=g.index)


def ice_on_estimate(t, winter, max_depth_m, area_ha):
    """First day after 1 Oct when smoothed air temperature reaches THR. t must start by 1 Sep or so."""
    tau = np.clip(A + B * np.log(max(max_depth_m, 0.5)) + C * np.log(np.clip(area_ha / .4047, 10, 20000) / 300), 3, 48)
    e = t.interpolate().ewm(span=2 * tau + 1, adjust=False).mean()[f"{winter - 1}-10-01":f"{winter}-03-01"]
    e = e[e <= THR]
    return e.index[0] if len(e) else None
