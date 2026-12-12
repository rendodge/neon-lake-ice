#!/usr/bin/env python3
"""Does nitrate explain spring phytoplankton C:N better than white ice, and what drives nitrate in Crampton and Little Rock?

Nitrate = NO3+NO2-N (DP1.20093.001), micrograms N per litre, surface samples (C0/C1), from the raw lab table. The lab changed from
Colorado State (CSU; flags values up to ~25 as below detection) to Florida International (FIU; ~1) in 2019-2020. Non-detects
are kept as half those limits (chem_tidy.csv drops them, which loses the low values). FIU is used where both labs ran a sample.
  late_winter  last under-ice sample, Feb-Mar
  spring       surface sample nearest the algae sample, within 21 days
Correlations are Spearman after removing lake means; partial ones also remove a linear year trend within each lake.
Out: data/chemistry/nitrate_vs_algae.csv, nitrate_tests.json, nitrate_vs_algae.png
Run: .venv/bin/python nitrate_vs_algae.py
"""
import glob
import json

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.stats import spearmanr

LIM = {"CSU": 25.0, "FIU": 1.0}


def nitrogen(analyte):
    E = pd.concat([pd.read_csv(f, low_memory=False) for f in glob.glob("data/chemistry/DP1.20093.001/*/*/*swc_externalLabDataByAnalyte*")]).drop_duplicates("uid")
    E = E[(E.analyte == analyte)].copy()
    E["lab"] = np.where(E.laboratoryName.str.contains("CSU"), "CSU", "FIU")
    E["v"] = 1000 * E.analyteConcentration
    nd = E.belowDetectionQF.eq("ND") & E.v.isna()
    E.loc[nd, "v"] = E[nd].lab.map(LIM) / 2
    E = E[E.v.notna() & (E.v >= 0)]
    E["loc"] = E.sampleID.str.split(".").str[1]
    E["date"] = pd.to_datetime(E.collectDate, utc=True).dt.tz_localize(None).dt.normalize()
    g = E.groupby(["siteID", "loc", "date", "lab"]).v.mean().reset_index()
    return g.sort_values("lab", ascending=False).drop_duplicates(["siteID", "loc", "date"]).sort_values(["siteID", "date"])   # FIU first


def center(d, cols, year=False):
    z = d.dropna(subset=cols + ["year"]).copy()
    for _, i in z.groupby("siteID").groups.items():
        for c in cols:
            y = z.loc[i, c].astype(float)
            z.loc[i, c] = y - (np.polyval(np.polyfit(z.loc[i, "year"] - 2020, y, 1), z.loc[i, "year"] - 2020) if year else y.mean())
    return z


def rho(d, x, y, year=False):
    z = center(d, [x, y], year)
    r = spearmanr(z[x], z[y])
    return {"n": len(z), "rho": round(float(r.statistic), 2), "p": round(float(r.pvalue), 3)}


def main():
    N = nitrogen("NO3+NO2 - N")
    S = N[N["loc"].isin(["C0", "C1"])]
    A = pd.read_csv("data/algae/algae_season_summary.csv", parse_dates=["date", "ice_off"])
    A = A[(A.type == "phytoplankton") & (A.season == "spring")]
    ice = pd.read_csv("data/sentinel2/ice_dates.csv", parse_dates=["ice_on", "ice_off"])
    H = nitrogen("NH4 - N")
    H = H[H["loc"].isin(["C0", "C1"])]
    rows = []
    for (s, w), _ in ice[ice.winter >= 2018].groupby(["site", "winter"]):
        i = ice[(ice.site == s) & (ice.winter == w)].iloc[0]
        q = S[(S.siteID == s) & S.date.between(f"{w}-02-01", f"{w}-03-31") & (S.date < i.ice_off)]
        r = {"siteID": s, "year": w, "ice_duration": (i.ice_off - i.ice_on).days}
        if len(q):
            r |= {"late_winter_no3": q.v.iloc[-1], "late_lab": q.lab.iloc[-1], "days_since_ice_on": (q.date.iloc[-1] - i.ice_on).days}
        a = A[(A.siteID == s) & (A.year == w)]
        if len(a):
            a = a.iloc[0]
            r |= {"CN": a.CN_molar, "algae_date": a.date, "white_frac": a.white_frac, "snow_cm": a.snow_decmar_cm, "after_ice_off": (a.date - i.ice_off).days}
            q = S[(S.siteID == s) & ((S.date - a.date).abs().dt.days <= 21) & (S.date > i.ice_off - pd.Timedelta(days=3))]
            if len(q):
                k = (q.date - a.date).abs().idxmin()
                r |= {"spring_no3": q.v[k], "spring_lab": q.lab[k], "spring_date": q.date[k], "gap_days": abs((q.date[k] - a.date).days)}
        rows.append(r)
    D = pd.DataFrame(rows)
    D["late_detection_limited"] = D.late_lab.eq("CSU")
    D.round(3).to_csv("data/chemistry/nitrate_vs_algae.csv", index=False)
    print(D[["siteID", "year", "late_winter_no3", "late_lab", "days_since_ice_on", "spring_no3", "spring_lab", "gap_days", "after_ice_off", "CN", "white_frac", "ice_duration"]].round(2).to_string())
    R = {"cn": {}, "drivers": {}}
    sets = {"all": D, "FIU only": D[D.year >= 2021]}
    for n, d in sets.items():
        for x in ("spring_no3", "late_winter_no3", "white_frac", "ice_duration", "snow_cm"):
            R["cn"][f"{n}: {x}"] = {**rho(d, x, "CN"), "detrended": rho(d, x, "CN", True)}
        for x in ("ice_duration", "days_since_ice_on", "white_frac", "snow_cm", "year"):
            if x != "year":
                R["drivers"][f"{n}: late_winter_no3 vs {x}"] = rho(d, x, "late_winter_no3")
                if x != "days_since_ice_on":
                    R["drivers"][f"{n}: spring_no3 vs {x}"] = rho(d, x, "spring_no3")
        R["drivers"][f"{n}: spring_no3 vs days after ice-off"] = rho(d, "after_ice_off", "spring_no3")
        R["drivers"][f"{n}: spring_no3 vs late_winter_no3"] = rho(d, "late_winter_no3", "spring_no3")
    # build-up within each winter: slope of nitrate and ammonium over time under ice (surface, at least two samples, one lab)
    B = []
    for i in ice[ice.winter >= 2018].itertuples():
        q, h = [x[(x.siteID == i.site) & (x.date > i.ice_on) & (x.date < min(i.ice_off, pd.Timestamp(i.winter, 4, 1)))] for x in (S, H)]
        if len(q) >= 2 and q.lab.nunique() == 1:
            t = (q.date - i.ice_on).dt.days
            B.append({"siteID": i.site, "winter": i.winter, "lab": q.lab.iloc[0], "n": len(q), "first": q.v.iloc[0], "last": q.v.iloc[-1], "no3_per_day": np.polyfit(t, q.v, 1)[0], "nh4_per_day": np.polyfit((h.date - i.ice_on).dt.days, h.v, 1)[0] if len(h) >= 2 else np.nan})
    B = pd.DataFrame(B)
    print(B.round(2).to_string())
    R["buildup"] = {s: {"winters": len(g), "rising": int((g.no3_per_day > 0).sum()), "median_ug_per_L_per_day": round(g.no3_per_day.median(), 2)} for s, g in B.groupby("siteID")}
    m = S[S.lab == "FIU"].assign(m=lambda d: d.date.dt.month)
    R["monthly_median_FIU"] = {s: g.groupby("m").v.median().round(1).to_dict() for s, g in m.groupby("siteID")}
    json.dump(R, open("data/chemistry/nitrate_tests.json", "w"), indent=1)
    print(json.dumps(R, indent=1))

    plt.rcParams.update({"font.family": ["Helvetica Neue", "Arial", "DejaVu Sans"], "font.size": 10.5})
    C = {"CRAM": "#257de0", "LIRO": "#f47230"}
    NM = {"CRAM": "Crampton", "LIRO": "Little Rock"}
    fig, ax = plt.subplots(1, 3, figsize=(15, 4.8))
    for s, g in m.groupby("siteID"):
        ax[0].scatter(g.date.dt.dayofyear, g.v, s=20, color=C[s], alpha=.55, edgecolor="none")
        z = g.groupby("m").v.median()
        ax[0].plot([30.4 * (k - .5) for k in z.index], z, color=C[s], lw=2, label=NM[s])
    ax[0].axvspan(0, 105, color="#9dc8f7", alpha=.22, lw=0)
    ax[0].axvspan(330, 366, color="#9dc8f7", alpha=.22, lw=0)
    ax[0].set(xlim=(0, 366), ylabel="surface nitrate, µg N/L")
    ax[0].set_xticks([30.4 * k + 15 for k in range(0, 12, 2)], ["Jan", "Mar", "May", "Jul", "Sep", "Nov"])
    ax[0].set_title("Nitrate through the year, 2019–2026\n(shaded: typical ice season; lines: monthly medians)", loc="left", fontsize=11)
    ax[0].legend(frameon=False)
    for a, x, t in ((ax[1], "spring_no3", "Spring nitrate and algal C:N"), (ax[2], "white_frac", "White ice and algal C:N")):
        for s, g in D.dropna(subset=[x, "CN"]).groupby("siteID"):
            k = 100 if x == "white_frac" else 1
            old = g.spring_lab.eq("CSU") & (x == "spring_no3")
            a.scatter(k * g[x][~old], g.CN[~old], s=50, color=C[s], edgecolor="white", label=NM[s])
            a.scatter(k * g[x][old], g.CN[old], s=45, facecolor="none", edgecolor=C[s])
            for r in g.itertuples():
                a.annotate(f"’{str(r.year)[2:]}", (k * getattr(r, x), r.CN), xytext=(5, 4), textcoords="offset points", fontsize=8.5, color="#666")
        a.set(ylabel="spring phytoplankton C:N", xlabel="nitrate near the algae sample, µg N/L (open: older lab)" if x == "spring_no3" else "modelled white ice, % of total")
        a.set_title(t, loc="left", fontsize=11)
    for a in ax:
        a.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig("data/chemistry/nitrate_vs_algae.png", dpi=150)


if __name__ == "__main__":
    main()
