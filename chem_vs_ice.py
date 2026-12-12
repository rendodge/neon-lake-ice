#!/usr/bin/env python3
"""NEON surface water chemistry (DP1.20093.001) at Crampton (CRAM) and Little Rock (LIRO):
under-ice vs open-water chemistry, and links to the preceding winter's ice.

Locations: C0 = buoy station (winter samples are taken here, through the ice, 0.5 m);
C1 = open-water surface 0.5 m; C2 = deep water (hypolimnion); IN/OT = CRAM inlet/outlet.
Analytes kept (mg/L unless noted; N and P converted to µg/L):
  DOC, TOC, DIC, UV254 (absorbance units; SUVA254 = UV254 / DOC x 100, L mg-C^-1 m^-1),
  NO3+NO2-N, NH4-N, TN, TDN, TP, TDP, Ortho-P, Fe, Si.
Derived: DIN = NO3+NO2 + NH4; TN:TP molar ratio.
Nitrate and ammonium non-detects are kept at half the lab's detection limit (nitrate_vs_algae.nitrogen); dropping them lost the low values.
Iron and silica are compared (question 1) in the newer lab's samples only (Illinois State, 2023 on).

Questions
 1. How does under-ice (Dec-Mar) surface chemistry differ from open water (May-Oct)?
 2. Does late-winter under-ice chemistry vary with that winter's ice (duration, white ice, snow)?
 3. Does spring (first open-water sample) nutrient availability relate to the spring phytoplankton
    C:N result in algae_vs_ice.py (light vs nutrient explanation)?
 4. Any long-term change (e.g. DOC / colour 'browning')?
Small samples (~8-10 winters per lake): Spearman tests, Benjamini-Hochberg FDR across all tests.

Run: .venv/bin/python chem_vs_ice.py
Outputs: data/chemistry/chem_tidy.csv, chem_season_summary.csv, chem_tests.csv
"""
import glob
import os

import numpy as np
import pandas as pd
from scipy import stats

from nitrate_vs_algae import nitrogen

C = os.path.join("data", "chemistry")
KEEP = {"DOC": "DOC", "TOC": "TOC", "DIC": "DIC", "UV Absorbance (254 nm)": "UV254", "NO3+NO2 - N": "NO3",
        "NH4 - N": "NH4", "TN": "TN", "TDN": "TDN", "TP": "TP", "TDP": "TDP", "Ortho - P": "PO4", "Fe": "Fe", "Si": "Si"}
UG = {"NO3", "NH4", "TN", "TDN", "TP", "TDP", "PO4"}           # convert mg/L -> µg/L


def tidy():
    fs = glob.glob(os.path.join(C, "DP1.20093.001", "*", "*", "*swc_externalLabDataByAnalyte*"))
    E = pd.concat([pd.read_csv(f, low_memory=False) for f in fs], ignore_index=True).drop_duplicates("uid")
    E = E[E["analyte"].isin(KEEP)].copy()
    E["var"] = E["analyte"].map(KEEP)
    E["value"] = pd.to_numeric(E["analyteConcentration"], errors="coerce")
    E.loc[E["var"].isin(UG), "value"] *= 1000
    bad = E["externalLabDataQF"].astype(str).str.contains("legacy|suspect|flag", case=False, na=False)
    E = E[~bad & E["value"].notna() & (E["value"] >= 0)]
    E["date"] = pd.to_datetime(E["collectDate"], utc=True).dt.tz_localize(None).dt.normalize()
    E["loc"] = E["sampleID"].str.split(".").str[1]
    T = E.groupby(["siteID", "date", "loc", "var"])["value"].mean().unstack("var").reset_index()
    for v, a in (("NO3", "NO3+NO2 - N"), ("NH4", "NH4 - N")):   # keep non-detects (half the detection limit) instead of dropping them
        T = T.drop(columns=v).merge(nitrogen(a)[["siteID", "date", "loc", "v"]].rename(columns={"v": v}), on=["siteID", "date", "loc"], how="left")
    T["DIN"] = T.get("NO3") + T.get("NH4")
    new = E[E["laboratoryName"].str.contains("Illinois") & (E["var"] == "Fe")][["siteID", "date", "loc"]].drop_duplicates().assign(metals_new_lab=True)
    T = T.merge(new, on=["siteID", "date", "loc"], how="left")
    T["metals_new_lab"] = T["metals_new_lab"].eq(True)
    T["SUVA254"] = T["UV254"] / T["DOC"] * 100
    T["TN_TP"] = (T["TN"] / 14.007) / (T["TP"] / 30.974)
    T["month"] = T["date"].dt.month
    T["winter"] = T["date"].dt.year + (T["month"] >= 10).astype(int)
    T["period"] = np.where(T["month"].isin([12, 1, 2, 3]), "under-ice", np.where(T["month"].isin([5, 6, 7, 8, 9, 10]), "open water", "transition"))
    T.to_csv(os.path.join(C, "chem_tidy.csv"), index=False)
    return T


def ice_preds():
    d = pd.read_csv(os.path.join("data", "sentinel2", "ice_dates.csv"))
    d["ice_off_doy"] = pd.to_datetime(d["ice_off"]).dt.dayofyear
    p = d.rename(columns={"site": "siteID"})[["siteID", "winter", "ice_on", "ice_off", "ice_off_doy", "ice_duration_days"]]
    m = pd.read_csv(os.path.join("data", "model", "ice_model_summary.csv")).rename(columns={"site": "siteID", "white_frac_at_max": "white_frac"})
    p = p.merge(m[["siteID", "winter", "white_frac"]], on=["siteID", "winter"], how="left")
    sn = pd.read_csv(os.path.join("data", "winter_tidy", "snow_daily.csv"))
    sn = sn[sn["day"].str[5:7].isin(["12", "01", "02", "03"])].groupby(["lake", "winter"])["snow_depth_cm"].mean()
    p = p.merge(sn.rename("snow_cm").reset_index().rename(columns={"lake": "siteID"}), on=["siteID", "winter"], how="left")
    return p


def bh(p):
    p = np.asarray(p, float)
    o = np.argsort(p)
    q = p[o] * len(p) / (np.arange(len(p)) + 1)
    q = np.minimum.accumulate(q[::-1])[::-1].clip(max=1)
    out = np.empty_like(q)
    out[o] = q
    return out


def main():
    T = tidy()
    V = ["DOC", "SUVA254", "DIC", "NO3", "NH4", "DIN", "TN", "TP", "TDP", "TN_TP", "Fe", "Si"]
    surf = T[T["loc"].isin(["C0", "C1"])]
    # 1. under-ice vs open water (surface), per lake
    rows = []
    for site, g in surf.groupby("siteID"):
        for v in V:
            h = g[g["metals_new_lab"]] if v in ("Fe", "Si") else g   # the older lab reported many Fe and Si values at or below its detection limit
            a = h[h["period"] == "under-ice"][v].dropna()
            b = h[h["period"] == "open water"][v].dropna()
            if len(a) >= 5 and len(b) >= 5:
                u = stats.mannwhitneyu(a, b)
                rows.append({"test": "under-ice vs open water", "site": site, "var": v, "x": "period",
                             "n": f"{len(a)}/{len(b)}", "stat": a.median() / b.median() if b.median() else np.nan,
                             "rho": np.nan, "p": u.pvalue, "under_ice_median": a.median(), "open_median": b.median()})
    # 2. late-winter (Feb-Mar) under-ice values vs that winter's ice
    P = ice_preds()
    late = surf[surf["month"].isin([2, 3])].groupby(["siteID", "winter"])[V].mean().reset_index().merge(P, on=["siteID", "winter"], how="left")
    for site, g in late.groupby("siteID"):
        for v in V:
            for x in ("ice_duration_days", "white_frac", "snow_cm"):
                q = g[[x, v]].dropna()
                if len(q) >= 6:
                    r = stats.spearmanr(q[x], q[v])
                    rows.append({"test": "late-winter vs ice", "site": site, "var": v, "x": x, "n": len(q), "rho": r.statistic, "p": r.pvalue})
    # 3. spring nutrients vs spring phytoplankton C:N
    alg = pd.read_csv(os.path.join("data", "algae", "algae_season_summary.csv"))
    alg = alg[(alg["type"] == "phytoplankton") & (alg["season"] == "spring")][["siteID", "year", "CN_molar", "date"]]
    spring = surf[surf["month"].isin([4, 5, 6])].sort_values("date").groupby(["siteID", "winter"]).first().reset_index()
    sp = spring.merge(alg.rename(columns={"year": "winter", "date": "alg_date"}), on=["siteID", "winter"], how="inner")
    for v in ("DIN", "NO3", "NH4", "TN", "TP", "TDP", "TN_TP", "DOC", "SUVA254"):
        q = sp[["siteID", v, "CN_molar"]].dropna()
        if len(q) >= 8:
            z = q.copy()
            for c in (v, "CN_molar"):
                z[c] = z[c] - z.groupby("siteID")[c].transform("mean")
            r = stats.spearmanr(z[v], z["CN_molar"])
            rows.append({"test": "spring nutrients vs algal C:N (lake-centred)", "site": "both", "var": v, "x": "CN_molar", "n": len(q), "rho": r.statistic, "p": r.pvalue})
    # 4. long-term change in open-water surface values (annual medians)
    ann = surf[surf["period"] == "open water"].groupby(["siteID", "winter"])[V].median().reset_index()
    for site, g in ann.groupby("siteID"):
        for v in V:
            q = g[["winter", v]].dropna()
            if len(q) >= 7:
                k = stats.kendalltau(q["winter"], q[v])
                ts = stats.theilslopes(q[v], q["winter"])
                rows.append({"test": "trend (open water, annual median)", "site": site, "var": v, "x": "year", "n": len(q),
                             "rho": k.statistic, "p": k.pvalue, "stat": ts.slope})
    R = pd.DataFrame(rows)
    R["q_fdr"] = bh(R["p"])
    R.to_csv(os.path.join(C, "chem_tests.csv"), index=False)
    late.to_csv(os.path.join(C, "chem_latewinter_vs_ice.csv"), index=False)
    sp.to_csv(os.path.join(C, "chem_spring_vs_algae.csv"), index=False)
    pd.set_option("display.width", 200)
    for t, g in R.groupby("test"):
        print(f"\n== {t}: {len(g)} tests, {(g['p'] < 0.05).sum()} p<0.05, {(g['q_fdr'] < 0.1).sum()} q<0.10")
        print(g.sort_values("p").head(12).round(3).to_string(index=False))


if __name__ == "__main__":
    main()
