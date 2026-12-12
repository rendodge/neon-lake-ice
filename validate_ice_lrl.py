#!/usr/bin/env python3
"""Test the black/white ice model on Little Rock Lake itself, with ice cores from 1984-2000.

Cores: NTL-LTER knb-lter-ntl.249.5 (Little Rock Lake Experiment: Snow and Ice Depth), downloaded by the user from EDI into
data/knb-lter-ntl.249.5/. These were never used to fit the model. Parameters are the saved calibration, unchanged.
The calibration did use EVEN winters from other lakes 20 km away (same weather), so odd winters are also reported alone.
Ice-on/off were not recorded here. They are the median of Crystal Bog, Trout Bog and Allequash, each shifted by its median
difference from Little Rock in 2018-2025 (Sentinel-2 at Little Rock). Runs with ice-on 7 days earlier/later show the effect.
Cores from one visit (2-4 basin stations) are averaged. Confidence intervals resample whole winters.
Reference predictions: the mean of the neighbour lakes' own cores within 10 days, and Little Rock's long-term mean by month
from the other winters.
Also compares South Sparkling Bog (knb-lter-ntl.419.1, 0.7 km away) with the Little Rock run in 2019, its one winter without
snow clearing.
Out: data/model/lrl_ice_validation.csv, lrl_ice_validation_stats.json, lrl_ice_validation.png
Run: .venv/bin/python validate_ice_lrl.py
"""
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.stats import pearsonr, spearmanr

import ice_model as M
import validate_ice_ntl as V

OUT = os.path.join("data", "model")
NEAR = ["CB", "TB", "AL"]


def ice_dates():
    n = pd.read_csv("data/ntl32_v10.csv", parse_dates=["ice_on", "ice_off"]).rename(columns={"year": "winter"})
    n = n[n.lakeid.isin(NEAR)][["lakeid", "winter", "ice_on", "ice_off"]]
    L = pd.read_csv("data/sentinel2/ice_dates.csv", parse_dates=["ice_on", "ice_off"])
    L = L[L.site == "LIRO"][["winter", "ice_on", "ice_off"]].dropna()
    m, est, err = n.merge(L, on="winter", suffixes=("", "_L")), {}, {}
    for c in ("ice_on", "ice_off"):
        d = (m[c + "_L"] - m[c]).dt.days
        off = d.groupby(m.lakeid).median()
        x = n[c] + pd.to_timedelta(n.lakeid.map(off).round(), unit="D")
        est[c] = x.groupby(n.winter).median().dt.normalize()
        loo = []   # leave-one-winter-out error of the rule
        for w in m.winter.unique():
            o = d[m.winter != w].groupby(m.lakeid).median()
            q = m[m.winter == w]
            p = (q[c] + pd.to_timedelta(q.lakeid.map(o).round(), unit="D")).median()
            loo.append((p - q[c + "_L"].iloc[0]).days)
        err[c] = round(float(np.sqrt(np.mean(np.square(loo)))), 1)
    return pd.DataFrame(est), err


def stat(v, m, o):
    e = v[m] - v[o]
    w = v.winter.unique()
    rng = np.random.default_rng(1)
    g = {k: x for k, x in e.groupby(v.winter)}
    b = [np.concatenate([g[k] for k in rng.choice(w, len(w))]).mean() for _ in range(4000)]
    return {"n": len(v), "winters": len(w), "observed": round(v[o].mean(), 1), "predicted": round(v[m].mean(), 1), "bias": round(e.mean(), 1),
            "bias_ci": [round(float(q), 1) for q in np.percentile(b, [2.5, 97.5])], "rmse": round(float(np.sqrt((e ** 2).mean())), 1), "r": round(float(pearsonr(v[m], v[o])[0]), 2)}


def main():
    cal = json.load(open(os.path.join(OUT, "ice_model_calibration.json")))
    M.set_params(cal["rho_s"], cal["h_air"], cal.get("f_keep", 1.0), cal.get("refreeze", .002), cal.get("ddf_snow", .004))
    obs, _, met, air, _, offset = V.load()
    dates, derr = ice_dates()
    c = pd.read_csv("data/knb-lter-ntl.249.5/lrwinter.csv", parse_dates=["sampledate"])
    c["winter"] = V.winter_of(c.sampledate)
    basin = (c[c.sta == 1].set_index("sampledate").whiteice - c[c.sta == 2].set_index("sampledate").whiteice).dropna()
    c["sampledate"] = c.sampledate.replace({pd.Timestamp("1984-12-04"): pd.Timestamp("1984-12-03"), pd.Timestamp("1994-01-26"): pd.Timestamp("1994-01-24")})
    o = c.groupby(["winter", "sampledate"])[["totice", "whiteice", "blueice", "avsnow"]].mean().reset_index()
    rows, skipped = [], []
    for shift in (0, -7, 7):
        for w, g in o.groupby("winter"):
            on, off = dates.loc[w, "ice_on"] + pd.Timedelta(days=shift), dates.loc[w, "ice_off"]
            cov = air.reindex(pd.date_range(on, off)).notna().mean()
            if cov < .9:
                skipped.append((int(w), round(float(cov), 2)))
                continue
            d = pd.DataFrame(M.run("LIRO", int(w), on, max(off, g.sampledate.max()), air + offset, met, 1.0, cal["f_w"], cal["drain"]), columns=M.COLS).assign(day=lambda x: pd.to_datetime(x.day))
            rows.append(g.merge(d[["day", "snow_on_ice_cm", "black_cm", "white_cm"]], left_on="sampledate", right_on="day", how="left").assign(shift=shift))
    v = pd.concat(rows).drop(columns="day").rename(columns={"totice": "obs_total", "whiteice": "obs_white", "blueice": "obs_black", "avsnow": "obs_snow", "snow_on_ice_cm": "mod_snow", "black_cm": "mod_black", "white_cm": "mod_white"})
    v["mod_total"] = v.mod_black + v.mod_white
    nb = []
    for x in v.itertuples():
        q = obs[obs.lakeid.isin(NEAR) & ((obs.sampledate - x.sampledate).abs().dt.days <= 10)]
        z = v[(v["shift"] == 0) & (v.winter != x.winter) & ((v.sampledate.dt.dayofyear - x.sampledate.dayofyear).abs() <= 20)]
        nb.append((q.whiteice.mean(), q.totice.mean(), z.obs_white.mean(), z.obs_total.mean()))
    v[["near_white", "near_total", "clim_white", "clim_total"]] = nb
    v.to_csv(os.path.join(OUT, "lrl_ice_validation.csv"), index=False)
    b = v[v["shift"] == 0].dropna(subset=["mod_total"])
    res = {"skipped_winters_temperature_gaps": sorted(set(skipped)), "ice_date_rule_error_days": derr, "unmatched": int(v[v["shift"] == 0].mod_total.isna().sum())}
    for k in ("total", "white", "black"):
        res[k] = {"all": stat(b, f"mod_{k}", f"obs_{k}"), "odd_winters": stat(b[b.winter % 2 == 1], f"mod_{k}", f"obs_{k}")}
        for s in (-7, 7):
            q = v[v["shift"] == s].dropna(subset=[f"mod_{k}"])
            res[k][f"ice_on_{s:+d}d"] = stat(q, f"mod_{k}", f"obs_{k}")
    q = b.dropna(subset=["near_white", "clim_white"])
    res["same_visits_white"] = {"model": stat(q, "mod_white", "obs_white"), "neighbour_lakes": stat(q, "near_white", "obs_white"), "other_winters": stat(q, "clim_white", "obs_white")}
    res["same_visits_total"] = {"model": stat(q, "mod_total", "obs_total"), "neighbour_lakes": stat(q, "near_total", "obs_total"), "other_winters": stat(q, "clim_total", "obs_total")}
    late = b[b.sampledate.dt.month.isin([2, 3])].groupby("winter")[["obs_white", "mod_white", "obs_total", "mod_total"]].mean()
    res["winter_means_feb_mar"] = {"n": len(late), **{f"{k}_r": round(float(pearsonr(late[f"obs_{k}"], late[f"mod_{k}"])[0]), 2) for k in ("white", "total")}, "white_p": round(float(pearsonr(late.obs_white, late.mod_white)[1]), 4), "white_rho": round(float(spearmanr(late.obs_white, late.mod_white)[0]), 2)}
    res["over_10.5cm_white"] = {"observed": round(float((b.obs_white > 10.5).mean()), 2), "model": round(float((b.mod_white > 10.5).mean()), 2), "agree": round(float(((b.obs_white > 10.5) == (b.mod_white > 10.5)).mean()), 2)}
    res["basin_difference_white_sd"] = round(float(basin.std()), 1)
    s = pd.read_csv("data/knb-lter-ntl.419.1/SSB_ice_snow_secchi.csv", parse_dates=["sample_date"])
    d = pd.read_csv(os.path.join(OUT, "ice_model_daily.csv"), parse_dates=["day"])
    j = s.merge(d[d.site == "LIRO"], left_on="sample_date", right_on="day")
    j = j.rename(columns={"totice": "obs_total", "whiteice": "obs_white", "blackice": "obs_black"})
    res["bog_2019"] = j[j.sample_date.dt.year == 2019][["sample_date", "obs_total", "total_cm", "obs_white", "white_cm", "obs_black", "black_cm", "avsnow", "snow_on_ice_cm"]].astype({"sample_date": str}).to_dict("records")
    json.dump(res, open(os.path.join(OUT, "lrl_ice_validation_stats.json"), "w"), indent=1, default=str)
    print(json.dumps(res, indent=1, default=str))
    print(b[["sampledate", "obs_total", "mod_total", "obs_white", "mod_white", "near_white"]].round(0).to_string())

    plt.rcParams.update({"font.family": ["Helvetica Neue", "Arial", "DejaVu Sans"], "font.size": 10.5})
    fig, ax = plt.subplots(1, 3, figsize=(14, 4.9), gridspec_kw={"width_ratios": [1, 1, 1.45]})
    for a, k, t in ((ax[0], "total", "Total ice"), (ax[1], "white", "White ice")):
        a.plot([0, 70], [0, 70], color="#999", lw=1)
        a.scatter(b[f"obs_{k}"], b[f"mod_{k}"], s=34, color="#4a6fa5", alpha=.8, edgecolor="white")
        r = res[k]["all"]
        a.set(xlim=(0, 70), ylim=(0, 70), xlabel="measured, cm", ylabel="model, cm", aspect="equal")
        a.set_title(t, loc="left")
        a.text(3, 66, f"average error {r['bias']:+.1f} cm\ntypical miss {r['rmse']:.0f} cm\ncorrelation {r['r']:.2f}", va="top", fontsize=9.5)
    x = np.arange(len(late))
    ax[2].bar(x - .2, late.obs_white, .38, color="#8f8f8f", label="measured")
    ax[2].bar(x + .2, late.mod_white, .38, color="#4a6fa5", label="model")
    ax[2].set_xticks(x, late.index, rotation=45)
    ax[2].set_ylabel("white ice, cm")
    ax[2].set_title("White ice by winter, Feb–Mar average", loc="left")
    ax[2].legend(frameon=False, ncol=2)
    for a in ax:
        a.spines[["top", "right"]].set_visible(False)
    fig.suptitle("Ice model against Little Rock Lake ice cores, 1984–2000", x=.01, ha="left", fontsize=14)
    fig.tight_layout(rect=(0, 0, 1, .99))
    fig.savefig(os.path.join(OUT, "lrl_ice_validation.png"), dpi=150)


if __name__ == "__main__":
    main()
