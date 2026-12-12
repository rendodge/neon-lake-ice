#!/usr/bin/env python3
"""Was the ice unusual on the days people died? Same lake, same calendar date, in the other winters 2005-06 to 2025-26.

For each modelled incident the ice model is run to the incident's month and day in all 21 winters with an estimated ice-on
date every time (also for the incident's own winter, so the comparison is like for like). Winters in which the lake had
not frozen by that date are counted but have no ice values: the baseline is "normal, given that there was ice".

Outputs: data/ice_fatalities/ice_same_date_all_winters.csv (one row per incident and winter),
         data/ice_fatalities/ice_vs_normal.json (tests)
Run: .venv/bin/python fatality_normals.py
"""
import json
import os
import tempfile
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import pandas as pd

import fatality_ice as F
import point_weather as W

D = os.path.join("data", "ice_fatalities")
WX = os.path.join(D, "raw", "weather_2005_2026")
WINTERS = range(2006, 2027)


def weather(lat, lon):
    p = os.path.join(WX, f"{lat:.3f}_{lon:.3f}.csv.gz")
    if not os.path.exists(p):
        W.point(lat, lon, "2005-08-01", "2026-05-10").round(2).to_csv(p)
    return pd.read_csv(p, index_col=0, parse_dates=True)


def tests(R, rng):
    """Compare each incident winter with the other winters at the same site and date."""
    out = {}
    for v in ("white_share", "white", "total", "days_since_ice_on"):
        rows = []
        for i, g in R.dropna(subset=[v]).groupby("incident_id"):
            a, b = g[g.is_incident][v], g[~g.is_incident][v]
            if len(a) and len(b) >= 5:
                x = a.iloc[0]
                rows.append((i, int(g[g.is_incident].winter.iloc[0]), x, b.median(), ((b < x).sum() + .5 * (b == x).sum()) / len(b)))
        q = pd.DataFrame(rows, columns=["id", "winter", "value", "normal", "pct"])
        # deaths in one winter share their weather, so resample whole winters
        ws = [g.pct.to_numpy() for _, g in q.groupby("winter")]
        boot = [np.concatenate([ws[k] for k in rng.integers(0, len(ws), len(ws))]).mean() for _ in range(10000)]
        lo, hi = np.percentile(boot, [2.5, 97.5])
        p = 2 * min(np.mean(np.array(boot) >= .5), np.mean(np.array(boot) <= .5))
        out[v] = {"incidents": len(q), "mean_percentile": round(q.pct.mean(), 3), "ci95": [round(lo, 3), round(hi, 3)], "p": round(float(p), 4),
                  "median_on_day": round(q.value.median(), 3), "median_normal": round(q.normal.median(), 3), "below_normal": int((q.value < q.normal).sum())}
    return out


def main():
    os.makedirs(WX, exist_ok=True)
    W.CACHE = tempfile.mkdtemp()
    cal = json.load(open(os.path.join("data", "model", "ice_model_calibration.json")))
    S = pd.read_csv(os.path.join(D, "sites.csv"))
    S = S[S.model_fit != "N"]
    A = pd.read_csv(os.path.join(D, "white_ice_at_fatalities.csv")).set_index("incident_id")
    with ThreadPoolExecutor(5) as ex:
        list(ex.map(lambda q: weather(*q), {(a, b) for a, b in zip(S.lat, S.lon)}))
    rows = []
    for s in S.itertuples():
        wx, day0 = weather(s.lat, s.lon), pd.Timestamp(s.date)
        z = s.max_depth_m if s.max_depth_m == s.max_depth_m else 7.5
        ha = s.area_ha if s.area_ha == s.area_ha and s.area_ha > 0 else (5 if "pond" in s.waterbody.lower() or "quarry" in s.waterbody.lower() else 100)
        own = day0.year + (day0.month >= 9)
        for w in WINTERS:
            md = (day0.month, min(day0.day, 28) if day0.month == 2 else day0.day)
            day = pd.Timestamp(w - (day0.month >= 9), *md)
            on = W.ice_on_estimate(wx.t[f"{w - 1}-08-01":f"{w}-05-10"], w, z, ha)
            r = {"incident_id": s.incident_id, "winter": w, "is_incident": w == own, "flag": A.white_ice_flag[s.incident_id]}
            if w == own and (on is None or on >= day):
                on = day - pd.Timedelta(days=1)            # there was ice, whatever the estimate says
            if on is not None and on < day:
                fl, sl, bl, _, _ = F.state(wx, on, day, cal)
                t = fl + sl + bl
                r |= {"total": round(t, 2), "white": round(fl + sl, 2), "white_share": round((fl + sl) / t, 4) if t > .5 else None, "days_since_ice_on": (day - on).days}
            rows.append(r)
    R = pd.DataFrame(rows)
    R.to_csv(os.path.join(D, "ice_same_date_all_winters.csv"), index=False)
    o = R[~R.is_incident]
    res = {"all": tests(R, np.random.default_rng(3)), "usable_only": tests(R[R.flag == "usable"], np.random.default_rng(3)),
           "other_winters_not_frozen_by_date": round(float(o.total.isna().mean()), 3)}
    json.dump(res, open(os.path.join(D, "ice_vs_normal.json"), "w"), indent=1)
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
