#!/usr/bin/env python3
"""Modelled white, black and total ice thickness at each ice-fatality site on the day of the incident.

  site     data/ice_fatalities/sites.csv (fatality_sites.py)
  weather  PRISM daily temperature/precipitation at the point, snow phase helped by nearby stations (point_weather.py)
  ice-on   the lake's own MN DNR ice-in record for that winter if there is one, otherwise estimated from air temperature
           and lake depth/area; always at least one day before the incident (someone was on the ice)
  model    ice_model.py with its calibrated parameters

The result is the lake's TYPICAL ice that day. It is not the thickness of the ice that failed: people go through where
ice is locally thin (inlets, springs, ridges, refrozen open water). Column local_hazard lists the known cases.

Uncertainty: 400 runs per site drawing the ice-on error (from lakes left out of the ice-on fit), the parameter set (the
calibration ensemble) and unknown depth. Those runs miss errors in the model itself, so where NTL-LTER cores with similar
modelled ice exist the range is what was actually measured on them (5th-95th percentile of the 40 nearest cores, same
recipe); on held-out winters that range contains about four in five measurements.
--test checks the recipe and that range on NTL-LTER cores (range built on even winters, checked on odd winters).

Run: .venv/bin/python fatality_ice.py
Outputs: data/ice_fatalities/white_ice_at_fatalities.csv, data/ice_fatalities/white_ice_method_test.json
"""
import json
import os

import numpy as np
import pandas as pd

import ice_model as M
import point_weather as W
import validate_ice_ntl as V

D = os.path.join("data", "ice_fatalities")
NTL = {"AL": (46.038, -89.621, 8, 168), "BM": (46.021, -89.612, 20.4, 396), "CB": (46.008, -89.606, 2.5, .5), "CR": (46.003, -89.612, 20.4, 37),
       "SP": (46.008, -89.701, 20, 64), "TB": (46.041, -89.686, 7.9, 1), "TR": (46.029, -89.665, 35.7, 1608)}  # lat, lon, max depth m, ha
K = 40
CORE_MIN_TOTAL = 15.0     # below this modelled total there are too few cores to judge the error


def params(g):
    M.set_params(g["rho_s"], g["h_air"], g["f_keep"], g["refreeze"], g["ddf_snow"])
    return g["f_w"], g["drain"]


def state(wx, on, day, g):
    """(white flood, white slush, black, snow) in cm on `day`, and the thinnest total after the first 10 days."""
    fw, dr = params(g)
    _, T, P = M.forcing(on, day, wx.t, wx)
    o = M.simulate(T, P, 1.0, fw, dr) * 100
    tot = o[:, 1] + o[:, 2] + o[:, 3]
    return o[-1, 2], o[-1, 3], o[-1, 1], o[-1, 0], (tot[10:].min() if len(tot) > 11 else tot[-1])


def ntl_cores(cal):
    obs, *_ = V.load()
    obs = obs.dropna(subset=["totice", "whiteice", "blueice"])
    obs = obs[obs.totice > 0]
    rows = []
    for k, (lat, lon, z, ha) in NTL.items():
        wx = W.point(lat, lon, "1981-09-01", "2026-04-30")
        for w, o in obs[obs.lakeid == k].groupby("winter"):
            on = W.ice_on_estimate(wx.t, w, z, ha)
            for x in o.itertuples():
                if on is not None and on < x.sampledate:
                    fl, sl, bl, sn, _ = state(wx, on, x.sampledate, cal)
                    rows.append((k, w, x.sampledate, x.totice, x.whiteice, x.blueice, fl + sl + bl, fl + sl, bl))
    return pd.DataFrame(rows, columns="lake winter day obs_total obs_white obs_black mod_total mod_white mod_black".split())


def measured_like(c, total, white, col, q=(5, 95)):
    d = ((c.mod_total - total) / 10) ** 2 + ((c.mod_white - white) / 10) ** 2
    return np.percentile(c[col].to_numpy()[np.argsort(d.to_numpy())[:K]], q)


def score(a, b):
    return {"n": len(a), "bias": round(float((a - b).mean()), 2), "rmse": round(float(((a - b) ** 2).mean() ** .5), 2), "r": round(float(np.corrcoef(a, b)[0, 1]), 2)}


def test(c):
    ev, od = c[c.winter % 2 == 0], c[c.winter % 2 == 1]
    out = {k: score(od[f"mod_{k}"], od[f"obs_{k}"]) for k in ("total", "white", "black")}
    for k in ("white", "total"):
        r = np.array([measured_like(ev, a, b, f"obs_{k}") for a, b in zip(od.mod_total, od.mod_white)])
        out[f"range_{k}_contains"] = round(float(((od[f"obs_{k}"] >= r[:, 0]) & (od[f"obs_{k}"] <= r[:, 1])).mean()), 2)
    thin = c[c.mod_total < 25]
    out["cores_mod_total_under_25cm"] = score(thin.mod_total, thin.obs_total)
    out["cores_mod_total_under_15cm_n"] = int((c.mod_total < CORE_MIN_TOTAL).sum())
    return out


def observed_ice_on(s, winter):
    """MN DNR ice-in date for the same lake (nearest record within 4 km with a matching name)."""
    d = observed_ice_on.d
    d = d[(d.fall == winter - 1)]
    word = max(s.waterbody.replace("Lake", "").replace("(", " ").replace(")", " ").replace("of the", "").replace("'", "").split(), key=len, default="")
    d = d[d.name.str.replace("'", "").str.contains(word, case=False, regex=False)]
    km = np.hypot((d.lat - s.lat) * 111, (d.lon - s.lon) * 111 * np.cos(np.radians(s.lat)))
    d = d[km < max(4, np.sqrt((s.area_ha if s.area_ha == s.area_ha else 100) / 100))]
    return pd.Timestamp(d.ice_in.iloc[0]) if len(d) else None


def main():
    cal = json.load(open(os.path.join("data", "model", "ice_model_calibration.json")))
    ens, rng = cal["ensemble"], np.random.default_rng(7)
    cores = ntl_cores(cal)
    res = test(cores)
    json.dump(res, open(os.path.join(D, "white_ice_method_test.json"), "w"), indent=1)
    print(json.dumps(res))
    observed_ice_on.d = pd.read_csv(os.path.join(D, "raw", "mn_dnr_ice_in_2000_2025.csv"), dtype={"id": str})
    err = pd.read_csv(os.path.join(D, "raw", "ice_on_model_cv.csv")).err.to_numpy()     # estimated - observed, days
    S = pd.read_csv(os.path.join(D, "sites.csv"))
    out = []
    for s in S.itertuples():
        base = {"incident_id": s.incident_id, "waterbody": s.waterbody, "date": s.date}
        if s.model_fit == "N":
            out.append(base | {"white_ice_flag": "not possible", "white_ice_flag_reason": s.model_fit_reason})
            continue
        day = pd.Timestamp(s.date)
        w = day.year + (day.month >= 9)
        wx = W.point(s.lat, s.lon, f"{w - 1}-08-01", s.date)
        z = s.max_depth_m if s.max_depth_m == s.max_depth_m else None
        ha = s.area_ha if s.area_ha == s.area_ha and s.area_ha > 0 else (5 if "pond" in s.waterbody.lower() or "quarry" in s.waterbody.lower() else 100)
        obs_on = observed_ice_on(s, w) if s.incident_id.startswith("MN") else None
        est = W.ice_on_estimate(wx.t, w, z or 7.5, ha)
        last = day - pd.Timedelta(days=1)
        note = []
        if obs_on is not None and obs_on > last:
            note.append(f"DNR ice-in {obs_on.date()} is after the death (whole-lake date); estimate used")
            obs_on = None
        if obs_on is None and (est is None or est > last):
            note.append("air temperature says the lake should not have frozen yet: new, thin ice; ice-on set to the day before")
            est, forced = last, True
        else:
            forced = False
        on = obs_on if obs_on is not None else est
        fl, sl, bl, sn, low = state(wx, on, day, cal)
        runs = []
        for i in range(400):
            if obs_on is not None:
                o = obs_on + pd.Timedelta(days=int(rng.integers(-2, 3)))
            else:
                e0 = est if z else (W.ice_on_estimate(wx.t, w, float(np.exp(rng.uniform(np.log(3), np.log(18)))), ha) or est)
                o = e0 - pd.Timedelta(days=int(round(rng.choice(err))))
            o = min(max(o, pd.Timestamp(f"{w - 1}-10-15")), last)
            a = state(wx, o, day, ens[rng.integers(len(ens))])
            runs.append((a[0] + a[1], a[2]))
        runs = np.array(runs)
        white, total = fl + sl, fl + sl + bl
        wr, tr = np.percentile(runs[:, 0], [10, 90]), np.percentile(runs.sum(1), [10, 90])
        basis = "model runs only"
        if total >= CORE_MIN_TOTAL:
            wr, tr, basis = measured_like(cores, total, white, "obs_white"), measured_like(cores, total, white, "obs_total"), "measured NTL cores"
        if low < 2 and (day - on).days > 20:
            note.append("model has the ice nearly melting out earlier that winter")
        flag = "approximate" if s.model_fit == "B" or forced or total < CORE_MIN_TOTAL else "usable"
        why = [s.model_fit_reason] if s.model_fit == "B" else []
        if total < CORE_MIN_TOTAL:
            why.append("thin early ice: outcome hinges on the freeze-up date, and few cores exist to test it")
        out.append(base | {"white_ice_flag": flag, "white_ice_flag_reason": "; ".join(why), "ice_on": on.strftime("%Y-%m-%d"),
                           "ice_on_source": "MN DNR observed" if obs_on is not None else "estimated from air temperature", "days_since_ice_on": (day - on).days,
                           "white_ice_cm": round(white, 1), "white_lo_cm": round(min(wr[0], white), 1), "white_hi_cm": round(max(wr[1], white), 1),
                           "black_ice_cm": round(bl, 1), "total_ice_cm": round(total, 1), "total_lo_cm": round(min(tr[0], total), 1), "total_hi_cm": round(max(tr[1], total), 1),
                           "white_share": round(white / total, 2) if total > 0 else "", "white_flood_cm": round(fl, 1), "white_slush_cm": round(sl, 1),
                           "snow_on_ice_cm": round(sn, 1), "mean_temp_prev7_C": round(float(wx.t[day - pd.Timedelta(days=7):last].mean()), 1),
                           "range_basis": basis, "local_hazard": s.local_hazard if isinstance(s.local_hazard, str) else "",
                           "reported_ice_cm_lo": s.reported_ice_cm_lo, "reported_ice_cm_hi": s.reported_ice_cm_hi, "notes": "; ".join(note)})
    o = pd.DataFrame(out)
    o.to_csv(os.path.join(D, "white_ice_at_fatalities.csv"), index=False)
    print(o.white_ice_flag.value_counts().to_dict(), "| ice-on:", o.ice_on_source.value_counts().to_dict())
    return o


if __name__ == "__main__":
    pd.set_option("display.width", 260, "display.max_rows", 200, "display.max_colwidth", 30)
    o = main()
    print(o[["incident_id", "waterbody", "white_ice_flag", "ice_on", "days_since_ice_on", "white_ice_cm", "white_lo_cm", "white_hi_cm", "black_ice_cm", "total_ice_cm", "total_lo_cm", "total_hi_cm", "reported_ice_cm_hi", "mean_temp_prev7_C", "notes"]].to_string())
