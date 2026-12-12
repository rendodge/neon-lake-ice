#!/usr/bin/env python3
"""Water clarity vs colour at the NEON lakes, and an under-ice light budget per lake-winter.

1. Clarity vs colour: NEON Secchi / euphotic depth (DP1.20252.001) paired with same-day surface
   DOC and UV254 (chem_vs_ice.py output). Kd from Secchi = 1.7 / Secchi; from euphotic depth =
   4.605 / z_eu. Spearman correlations, pooled and within each lake.
2. Light budget: daily share of incoming light transmitted through snow, white ice and black ice
   from ice_model.py, using Donini et al. (2026, GRL) median albedo and attenuation coefficients:
     albedo   snow 0.94, white ice 0.60, black ice 0.55 (top layer only)
     kappa    snow 8.96, white ice 4.35, black ice 0.79 per m
     T = (1 - albedo_top) * exp(-kappa_s h_s - kappa_w h_w - kappa_b h_b)
   Summarised as the 15 Feb - 31 Mar mean over ice-covered days (OPEN_WATER days are left out: the model
   runs from one ice-on to one ice-off date per winter, so it keeps ice through a mid-winter opening). Checked against NEON under-water PAR (DP1.20261.001,
   daily, both sensor generations), and compared with spring phytoplankton C:N.

Run: .venv/bin/python underice_light.py
Outputs: data/secchi/secchi_chem_pairs.csv, data/model/underice_light_index.csv
"""
import glob
import os

import numpy as np
import pandas as pd
from scipy import stats

ALB = {"snow": 0.94, "white": 0.60, "black": 0.55}
KAP = {"snow": 8.96, "white": 4.35, "black": 0.79}
# Days the lakes were mostly open before refreezing (approximate). Sentinel-2: 25% ice on LIRO on 13 Mar 2024, none on either lake
# on 21 Mar, full again by 23 Mar; lakeshore photos open 14-17 Mar; NTL-LTER lists four of seven nearby lakes open about 14-23 Mar.
OPEN_WATER = {("CRAM", 2024): ("2024-03-13", "2024-03-22"), ("LIRO", 2024): ("2024-03-13", "2024-03-22")}


def clarity():
    S = pd.concat([pd.read_csv(f) for f in glob.glob("data/secchi/DP1.20252.001/*/*/*dep_secchi*")]).drop_duplicates("uid")
    S["date"] = pd.to_datetime(S["date"], utc=True).dt.tz_localize(None).dt.normalize()
    S = S[S["clearToBottom"].astype(str).str.upper() != "Y"]
    S = S.groupby(["siteID", "date"]).agg(secchi=("secchiMeanDepth", "mean"), euph=("euphoticDepth", "mean")).reset_index()
    S["Kd_secchi"], S["Kd_euph"] = 1.7 / S["secchi"], 4.605 / S["euph"]
    T = pd.read_csv("data/chemistry/chem_tidy.csv", parse_dates=["date"])
    T = T[T["loc"].isin(["C0", "C1"])].groupby(["siteID", "date"])[["DOC", "UV254"]].mean().reset_index()
    M = S.merge(T, on=["siteID", "date"])
    M.to_csv("data/secchi/secchi_chem_pairs.csv", index=False)
    print("median Kd (Secchi):", M.groupby("siteID")["Kd_secchi"].median().round(2).to_dict())
    for y in ("Kd_secchi", "Kd_euph"):
        for x in ("DOC", "UV254"):
            q = M[[x, y]].dropna()
            r = stats.spearmanr(q[x], q[y])
            print(f"{y} vs {x}: n={len(q)} rho={r.statistic:+.2f} p={r.pvalue:.2g}")
    return M.groupby("siteID")["Kd_secchi"].median().to_dict()


def light_budget():
    d = pd.read_csv("data/model/ice_model_daily.csv", parse_dates=["day"])
    hs, hw, hb = d["snow_on_ice_cm"] / 100, d["white_cm"] / 100, d["black_cm"] / 100
    top = np.where(hs > 0.01, "snow", np.where(hw > 0.005, "white", "black"))
    d["T_ice"] = (1 - pd.Series(top).map(ALB).values) * np.exp(-KAP["snow"] * hs - KAP["white"] * hw - KAP["black"] * hb)
    d["open"] = False
    for (site, w), (o, c) in OPEN_WATER.items():
        d.loc[(d.site == site) & (d.winter == w) & d.day.between(o, c), "open"] = True
    d.loc[d["open"], "T_ice"] = np.nan
    md = d["day"].dt.strftime("%m-%d")
    late = d[(md >= "02-15") & (md <= "03-31")]
    L = late.assign(**{c: late[c].where(~late["open"]) for c in ("snow_on_ice_cm", "white_cm", "black_cm")}).groupby(["site", "winter"]).agg(T_ice=("T_ice", "mean"), snow=("snow_on_ice_cm", "mean"),
                                             white=("white_cm", "mean"), black=("black_cm", "mean"), open_days=("open", "sum")).reset_index()
    L.to_csv("data/model/underice_light_index.csv", index=False)
    # check against NEON under-water PAR (daily, Jan-Mar)
    p = pd.read_csv("data/winter_tidy/par_daily.csv", parse_dates=["day"])
    j = p.merge(d[["site", "day", "T_ice"]], on=["site", "day"])
    j = j[j["day"].dt.month.isin([1, 2, 3])].dropna(subset=["T_ice", "par_mean"])
    for (s, hv), q in j.groupby(["site", "hor_ver"]):
        r = stats.spearmanr(q["T_ice"], q["par_mean"])
        print(f"daily T_ice vs measured PAR {s} sensor {hv}: n={len(q)} rho={r.statistic:.2f}")
    # vs spring phytoplankton C:N (lake-centred)
    A = pd.read_csv("data/algae/algae_season_summary.csv")
    A = A[(A["type"] == "phytoplankton") & (A["season"] == "spring")][["siteID", "year", "CN_molar", "white_frac"]]
    z = A.merge(L.rename(columns={"site": "siteID", "winter": "year"}), on=["siteID", "year"]).dropna(subset=["CN_molar", "T_ice"])
    z["logT"] = np.log10(z["T_ice"])
    for c in ("CN_molar", "logT", "white_frac"):
        z[c + "_c"] = z[c] - z.groupby("siteID")[c].transform("mean")
    for x in ("logT_c", "white_frac_c"):
        r = stats.spearmanr(z[x], z["CN_molar_c"])
        print(f"spring C:N vs {x}: n={len(z)} rho={r.statistic:+.2f} p={r.pvalue:.3f}")
    print(L.round(3).to_string(index=False))


if __name__ == "__main__":
    clarity()
    light_budget()
