#!/usr/bin/env python3
"""Phytoplankton composition at CRAM and LIRO from NEON DP1.20166.001, and how far it can be trusted.

Counts exist only for 2015-Sep 2020, from three labs: Drexel (2015-2018; the only one to measure biovolume), EcoAnalysts
(2019-Jul 2020; cells) and Kociolek (Sep 2020; natural units). Diatoms are counted twice (live in the soft-algae count and by
species on a separate slide), so the two counts are never added: biovolume uses Drexel's own totals (species from the slide,
no live-diatom row), counts use the soft-algae count only. QC recounts are dropped.
For labs without biovolume it is ESTIMATED: cells (or units) x Drexel's median biovolume per cell (or unit) for that genus, else
for that group. The same estimate is made for Drexel samples to see how far off the method is.
Out: data/phytoplankton_tidy/: composition.csv (per date), taxa_by_sample.csv, evaluation.json, phytoplankton_composition.png
Run: .venv/bin/python phytoplankton_composition.py   (after download_phytoplankton.py)
"""
import glob
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.stats import mannwhitneyu, spearmanr

OUT = os.path.join("data", "phytoplankton_tidy")
GROUP = {"Bacillariophyceae": "Diatoms", "Chlorophyceae": "Green algae", "Pedinophyceae": "Green algae", "Chrysophyceae": "Golden algae", "Synurophyceae": "Golden algae",
         "Dictyochophyceae": "Golden algae", "Phaeothamniophyceae": "Golden algae", "Cryptophyceae": "Cryptophytes", "Dinophyceae": "Dinoflagellates", "Myxophyceae": "Cyanobacteria",
         "Euglenophyceae": "Euglenoids and other", "Raphidophyceae": "Raphidophytes"}
DIV = {"Chlorophyta": "Green algae", "Cyanophyta": "Cyanobacteria", "Cryptophyta": "Cryptophytes", "Pyrrhophyta": "Dinoflagellates", "Chrysophyta": "Golden algae"}
ORDER = ["Cyanobacteria", "Green algae", "Golden algae", "Diatoms", "Cryptophytes", "Dinoflagellates", "Raphidophytes", "Euglenoids and other"]
COL = ["#2f8f9d", "#6aa84f", "#e0a93b", "#8c6239", "#b5538f", "#c2572b", "#5b4b8a", "#c9c9c9"]


def cat(t):
    return pd.concat([pd.read_csv(f, low_memory=False) for f in sorted(glob.glob(f"data/phytoplankton/DP1.20166.001/*/*/NEON.D05.*.{t}.*.csv"))], ignore_index=True)


def load():
    T = cat("alg_taxonomyProcessed")
    T = T[T.sampleID.str.contains("PHYTOPLANKTON") & (T.qcTaxonomyStatus == "original") & (T.targetTaxaPresent == "Y") & T.scientificName.notna()].copy()
    T["lab"] = T.laboratoryName.str.split().str[0].replace({"Academy": "Drexel"})
    T["date"], T["year"] = T.collectDate.str[:10], T.collectDate.str[:4].astype(int)
    T["bout"] = pd.cut(T.date.str[5:7].astype(int), [0, 6, 8, 12], labels=[1, 2, 3]).astype(int)
    T["sid"] = T.sampleID.str.replace(".TAXONOMY", "", regex=False)
    T["group"] = T["class"].map(GROUP).fillna(T.division.map(DIV)).fillna("Euglenoids and other")
    T["par"] = T.algalParameter.replace({"number of cells": "cells", "number of natural units": "natural units", "number of valves": "valves"})
    T["v"] = T.algalParameterValue
    T["genus"] = T.genus.where(T.genus.notna() & ~T.genus.astype(str).str.contains("nknown|ndeter|ndiff"))
    return T


def bray(a, b):
    return float(np.abs(a - b).sum() / (a + b).sum())


def plot(D, res, n):
    plt.rcParams.update({"font.family": ["Helvetica Neue", "Arial", "DejaVu Sans"], "font.size": 10.5})
    fig, ax = plt.subplots(2, 1, figsize=(13, 8.4), sharex=True)
    months = ["spring", "July", "Sept"]
    for a, (site, name) in zip(ax, (("CRAM", "Crampton Lake"), ("LIRO", "Little Rock Lake"))):
        g = D[D.siteID == site]
        m = g.date.str[5:7].astype(int)
        x = (g.date.str[:4].astype(int) - 2015) * 3.6 + np.where(m < 7, 0, np.where(m < 8, 1, 2))
        base = np.zeros(len(g))
        for k, c in zip(ORDER, COL):
            a.bar(x, 100 * g[k], .9, bottom=base, color=c, label=k, edgecolor="white", linewidth=.6, alpha=1)
            base += 100 * g[k].to_numpy()
        for xi, b in zip(x, g.biovolume):
            if b != "measured":
                a.bar(xi, 100, .9, color="none", edgecolor="#444", hatch="////", linewidth=0, alpha=.35)
        for v in (13.4, 19.5):
            a.axvline(v, color="#333", lw=1, ls=(0, (4, 3)))
        a.set(ylim=(0, 100), ylabel="% of biovolume")
        a.set_title(name, loc="left", fontsize=12)
        a.spines[["top", "right"]].set_visible(False)
        if site == "LIRO":
            a.text(3.0, 50, "not sampled until 2017", ha="center", color="#777")
    for v in (13.4, 19.5):
        ax[0].text(v, 102.5, "lab change", ha="center", fontsize=9.5, color="#333")
    ax[1].set_xticks([y * 3.6 + i for y in range(6) for i in range(3)], [f"{q}\n{2015 + y}" if i == 1 else q for y in range(6) for i, q in enumerate(months)], fontsize=9)
    h, l = ax[0].get_legend_handles_labels()
    h.append(plt.Rectangle((0, 0), 1, 1, fc="white", ec="#444", hatch="////", alpha=.5))
    fig.legend(h[:8] + h[-1:], l[:8] + ["estimated, not measured"], frameon=False, ncol=5, loc="lower left", bbox_to_anchor=(.05, 0), fontsize=10)
    fig.suptitle("Phytoplankton composition by biovolume", x=.01, ha="left", fontsize=14)
    fig.tight_layout(rect=(0, .075, 1, .99))
    fig.savefig(os.path.join(OUT, "phytoplankton_composition.png"), dpi=150)


def main():
    os.makedirs(OUT, exist_ok=True)
    T = load()
    soft = T[T.algalAnalysisMethod == "soft algae"]
    bv = T[T.algalAnalysisMethod == "biovolume"].groupby(["sid", "scientificName", "genus", "group"], dropna=False).v.sum().reset_index(name="bv")
    dens = soft[soft.par == "cell density"].groupby(["sid", "scientificName", "genus", "group"], dropna=False).v.sum().reset_index(name="cells")
    raw = soft[soft.par.isin(["cells", "natural units"])].groupby(["sid", "scientificName", "genus", "group", "par"], dropna=False).v.sum().unstack().reset_index().rename(columns={"cells": "n_cells", "natural units": "n_units"})
    J = dens.merge(raw, on=["sid", "scientificName", "genus", "group"], how="outer").merge(bv[["sid", "scientificName", "bv"]], on=["sid", "scientificName"], how="left")
    J["per_cell"] = J.bv / J.cells
    J["per_unit"] = J.per_cell * J.n_cells / J.n_units
    # cell size by genus and group (diatoms from the slide)
    sl = T[(T.algalAnalysisMethod == "diatom slide") & (T.par == "cell density")].groupby(["sid", "scientificName"]).v.sum().reset_index(name="c").merge(bv, on=["sid", "scientificName"])
    dia = (sl.bv / sl.c).replace([np.inf], np.nan).median()
    ok = J[J.per_cell.gt(0) & np.isfinite(J.per_cell)]
    gsize, grsize = ok.groupby("genus").per_cell.median(), ok.groupby("group").per_cell.median()
    grsize["Diatoms"] = dia
    J["est"] = J.cells * J.genus.map(gsize).fillna(J.group.map(grsize))
    u = J[J.per_unit.gt(0) & np.isfinite(J.per_unit)]
    ug, ur = u.groupby("genus").per_unit.median(), u.groupby("group").per_unit.median()
    ur["Diatoms"] = dia
    J["est"] = J.est.fillna(J.n_units * J.genus.map(ug).fillna(J.group.map(ur)))
    meta = T.drop_duplicates("sid").set_index("sid")[["siteID", "date", "year", "bout", "lab"]]

    def share(d, col):
        p = d.pivot_table(index="sid", columns="group", values=col, aggfunc="sum").reindex(columns=ORDER).fillna(0)
        return p.div(p.sum(axis=1), axis=0)
    M, E, C = share(bv, "bv"), share(J, "est"), share(J, "cells")
    both = M.index.intersection(E.index)
    res = {"samples_by_lab": meta.lab.value_counts().to_dict(), "dates": meta.groupby("siteID").date.nunique().to_dict(),
           "estimate_vs_measured_bray": round(float(np.mean([bray(M.loc[s], E.loc[s]) for s in both])), 2)}

    # per date: measured biovolume when there is one, else estimated
    rows = []
    for (site, date), g in meta.groupby(["siteID", "date"]):
        s = [x for x in g.index if x in M.index]
        src, P = ("measured", M.loc[s]) if s else ("estimated", E.loc[[x for x in g.index if x in E.index]])
        if len(P):
            rows.append({"siteID": site, "date": date, "lab": g.lab.iloc[0], "biovolume": src, "samples": len(P), **P.mean().round(4).to_dict()})
    D = pd.DataFrame(rows)
    D.to_csv(os.path.join(OUT, "composition.csv"), index=False)
    bv.merge(J[["sid", "scientificName", "cells", "est"]], on=["sid", "scientificName"], how="outer").merge(meta, left_on="sid", right_index=True).to_csv(os.path.join(OUT, "taxa_by_sample.csv"), index=False)
    res["mean_share_measured"] = {s: (100 * g[ORDER].mean()).round(1).to_dict() for s, g in D[D.biovolume == "measured"].groupby("siteID")}
    x = D[D.biovolume == "measured"].assign(season=lambda d: pd.cut(d.date.str[5:7].astype(int), [0, 6, 8, 12], labels=["spring", "July", "September"]))
    res["by_season_measured"] = {f"{a} {b}": (100 * g[ORDER].mean()).round(0).to_dict() for (a, b), g in x.groupby(["siteID", "season"], observed=True)}
    top = bv.assign(site=bv.sid.str[:4], f=bv.bv / bv.groupby("sid").bv.transform("sum"))
    res["top_taxa_measured"] = {s: (100 * g.groupby("scientificName").f.sum() / g.sid.nunique()).sort_values(ascending=False).head(10).round(1).to_dict() for s, g in top.groupby("site")}

    # richness and turnover on the one thing every lab has: which soft-algae genera were seen
    G = soft[soft.genus.notna() & (soft.group != "Diatoms")]
    n = G.groupby("sid").genus.nunique().to_frame("genera").join(meta)
    res["soft_genera_per_sample"] = n.groupby("lab").genera.median().to_dict()
    res["unnamed_share_of_cells"] = {k: round(float(v), 3) for k, v in J.join(meta[["lab"]], on="sid").assign(u=lambda d: d.cells.where(d.genus.isna() & (d.group != "Diatoms"), 0)).groupby("lab").apply(lambda d: d.u.sum() / max(d.cells.sum(), 1)).items()}
    S = {k: set(g.genus) for k, g in G.groupby(["siteID", "bout", "year"])}
    lab = meta.groupby(["siteID", "bout", "year"]).lab.first()
    t = [(lab[k] == lab[k2], 1 - len(S[k] & S[k2]) / len(S[k] | S[k2])) for k in S if (k2 := (k[0], k[1], k[2] + 1)) in S]
    w, a = [v for s, v in t if s], [v for s, v in t if not s]
    res["genus_turnover"] = {"same_lab": round(np.mean(w), 2), "n_same": len(w), "across_labs": round(np.mean(a), 2), "n_across": len(a), "p": round(float(mannwhitneyu(a, w).pvalue), 4)}
    r = [bray(M.loc[p], M.loc[q]) for _, g in meta.loc[M.index].groupby(["siteID", "date"]) for i, p in enumerate(g.index) for q in g.index[i + 1:]]
    d = D[D.biovolume == "measured"].reset_index(drop=True)
    b = [bray(d.loc[i, ORDER].astype(float), d.loc[j, ORDER].astype(float)) for i in d.index for j in d.index if i < j and d.siteID[i] == d.siteID[j]]
    res["group_bray"] = {"replicates_same_day": round(float(np.mean(r)), 2), "different_dates_same_lake": round(float(np.mean(b)), 2)}

    plot(D, res, n)
    json.dump(res, open(os.path.join(OUT, "evaluation.json"), "w"), indent=1)
    print(json.dumps(res, indent=1))
    print(D.round(2).to_string())
    return T, J, bv, meta, M, E, C, D


if __name__ == "__main__":
    main()
