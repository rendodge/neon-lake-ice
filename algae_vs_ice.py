#!/usr/bin/env python3
"""Do winter/ice conditions relate to algal (periphyton, seston/phytoplankton) chemistry the
following open-water season? NEON DP1.20163.001 at Crampton (CRAM) and Little Rock (LIRO).

Responses (unit-free, measured on the same filter, so no volume conversions are needed):
  CN_molar     molar C:N of the algal material (nutrient status; higher = more N-limited)
  d13C, d15N   stable isotopes (per mil)
  chl_active   chlorophyll a / (chlorophyll a + pheophytin): share of pigment that is intact
Sample types: phytoplankton (open water) and epixylon (periphyton on submerged wood, littoral).
Seasons: spring (Apr-Jun bout), summer (Jul), fall (Sep).

Winter predictors (same lake, the winter just before sampling):
  ice_off_doy, ice_duration_days (Sentinel-2), white_frac and white_cm (ice model),
  snow_decmar_cm (NOAA station), tavg_decmar_C and ft_days (NOAA nClimGrid-Daily, Vilas County),
  days_since_iceoff (spring sample date minus ice-off).

Tests: Spearman rank correlation per lake x sample type x season x response x predictor, with
Benjamini-Hochberg false-discovery-rate correction across all tests. Data: 2015/2017-2025 (n <= 9-11
winters per lake), so treat results as exploratory.

Run: .venv/bin/python algae_vs_ice.py   (needs data/algae/DP1.20163.001 from NEON; see README)
Outputs: data/algae/algae_season_summary.csv, data/algae/algae_ice_correlations.csv
"""
import glob
import os

import numpy as np
import pandas as pd
from scipy import stats

A = os.path.join("data", "algae", "DP1.20163.001")


def rd(t):
    fs = glob.glob(os.path.join(A, "*", "*", f"*{t}*"))
    return pd.concat([pd.read_csv(f) for f in fs], ignore_index=True).drop_duplicates("uid") if fs else pd.DataFrame()


def lab_samples():
    """One row per analyte per lab sample, with sample type and date (2015-2023 + 2024+ composites)."""
    P, D, F = rd("alg_algaeExternalLabDataPerSample"), rd("alg_domainLabChemistry."), rd("alg_fieldData")
    D = D.drop_duplicates("sampleID")[["sampleID", "parentSampleID"]]
    F = F.drop_duplicates("parentSampleID")[["parentSampleID", "algalSampleType"]]
    old = P.merge(D, on="sampleID", how="left").merge(F, on="parentSampleID", how="left")
    old = old[["siteID", "collectDate", "sampleID", "algalSampleType", "analyte", "analyteConcentration"]]
    parts = [old]
    for t in ("alg_algaeDataPerSampleCompCNPS", "alg_algaeDataPerSampleCompChl"):
        C = rd(t)
        if len(C):
            C["algalSampleType"] = C["sampleID"].str.extract(r"\.(PHYTOPLANKTON|EPIXYLON|EPILITHON|EPIPHYTON|EPIPSAMMON)\.", expand=False).str.lower()
            parts.append(C[["siteID", "collectDate", "sampleID", "algalSampleType", "analyte", "analyteConcentration"]])
    s = pd.concat(parts, ignore_index=True).dropna(subset=["analyteConcentration", "algalSampleType"])
    s["date"] = pd.to_datetime(s["collectDate"], utc=True).dt.tz_localize(None).dt.normalize()
    return s


def per_sample_ratios(s):
    w = s.pivot_table(index=["siteID", "date", "sampleID", "algalSampleType"], columns="analyte",
                      values="analyteConcentration", aggfunc="mean").reset_index()
    out = pd.DataFrame({"siteID": w["siteID"], "date": w["date"], "type": w["algalSampleType"]})
    if {"carbon", "nitrogen"} <= set(w):
        out["CN_molar"] = (w["carbon"] / 12.011) / (w["nitrogen"] / 14.007)
    for k in ("d13C", "d15N"):
        if k in w:
            out[k] = w[k]
    if {"chlorophyll a", "pheophytin"} <= set(w):
        out["chl_active"] = w["chlorophyll a"] / (w["chlorophyll a"] + w["pheophytin"])
    out.loc[(out["CN_molar"] <= 0) | (out["CN_molar"] > 100), "CN_molar"] = np.nan   # implausible ratios
    out.loc[(out["chl_active"] < 0) | (out["chl_active"] > 1), "chl_active"] = np.nan
    return out


def season(m):
    return "spring" if m in (4, 5, 6) else "summer" if m in (7, 8) else "fall" if m in (9, 10) else None


def winter_predictors():
    d = pd.read_csv(os.path.join("data", "sentinel2", "ice_dates.csv"))
    d["ice_off_doy"] = pd.to_datetime(d["ice_off"]).dt.dayofyear
    p = d[["site", "winter", "ice_off", "ice_off_doy", "ice_duration_days"]].rename(columns={"site": "siteID", "winter": "year"})
    m = pd.read_csv(os.path.join("data", "model", "ice_model_summary.csv"))
    m = m.rename(columns={"site": "siteID", "winter": "year", "white_frac_at_max": "white_frac", "max_white_cm": "white_cm"})
    p = p.merge(m[["siteID", "year", "white_frac", "white_cm"]], on=["siteID", "year"], how="left")
    sn = pd.read_csv(os.path.join("data", "winter_tidy", "snow_daily.csv"))
    sn = sn[sn["day"].str[5:7].isin(["12", "01", "02", "03"])]
    sn = sn.groupby(["lake", "winter"])["snow_depth_cm"].mean().rename("snow_decmar_cm").reset_index()
    p = p.merge(sn.rename(columns={"lake": "siteID", "winter": "year"}), on=["siteID", "year"], how="left")
    nf = os.path.join("data", "noaa", "nclimgrid_daily_counties.csv")
    if os.path.exists(nf):
        c = pd.read_csv(nf, dtype={"fips": str}, parse_dates=["date"])
        c = c[c["fips"] == "55125"].copy()
        c["year"] = c["date"].dt.year + (c["date"].dt.month == 12).astype(int)
        c["ft"] = (c["tmin"] < 0) & (c["tmax"] > 0)
        g = c.groupby("year").agg(tavg_decmar_C=("tavg", "mean"), ft_days=("ft", "sum")).reset_index()
        p = p.merge(g, on="year", how="left")
    return p


def main():
    r = per_sample_ratios(lab_samples())
    r["season"] = r["date"].dt.month.map(season)
    r["year"] = r["date"].dt.year
    r = r.dropna(subset=["season"])
    resp = [c for c in ("CN_molar", "d13C", "d15N", "chl_active") if c in r]
    summ = r.groupby(["siteID", "type", "year", "season"]).agg(
        date=("date", "min"), n=("date", "size"), **{c: (c, "mean") for c in resp}).reset_index()
    pred = winter_predictors()
    X = summ.merge(pred, on=["siteID", "year"], how="left")
    X["days_since_iceoff"] = np.where(X["season"] == "spring",
                                      (X["date"] - pd.to_datetime(X["ice_off"])).dt.days, np.nan)
    X.to_csv(os.path.join("data", "algae", "algae_season_summary.csv"), index=False)
    preds = ["ice_off_doy", "ice_duration_days", "white_frac", "white_cm", "snow_decmar_cm", "tavg_decmar_C",
             "ft_days", "days_since_iceoff"]
    rows = []
    for (site, typ, sea), g in X.groupby(["siteID", "type", "season"]):
        for y in resp:
            for x in preds:
                q = g[[x, y]].dropna()
                if len(q) >= 6 and q[x].nunique() > 2 and q[y].nunique() > 2:
                    rho, p = stats.spearmanr(q[x], q[y])
                    rows.append({"site": site, "type": typ, "season": sea, "response": y, "predictor": x,
                                 "n": len(q), "rho": rho, "p": p})
    R = pd.DataFrame(rows)
    # Benjamini-Hochberg FDR across all tests
    R = R.sort_values("p").reset_index(drop=True)
    m = len(R)
    R["q_fdr"] = np.minimum.accumulate((R["p"] * m / (np.arange(m) + 1))[::-1])[::-1].clip(upper=1)
    R.to_csv(os.path.join("data", "algae", "algae_ice_correlations.csv"), index=False)
    print(f"{m} tests; years per lake: {X.groupby('siteID')['year'].nunique().to_dict()}")
    print(R.head(20).round(3).to_string(index=False))
    print(f"\nexpected false positives at p<0.05 by chance: {0.05 * m:.0f}; observed p<0.05: {(R['p'] < 0.05).sum()};"
          f" q<0.10: {(R['q_fdr'] < 0.10).sum()}")


if __name__ == "__main__":
    main()
