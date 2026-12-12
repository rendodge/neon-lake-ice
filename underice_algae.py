#!/usr/bin/env python3
"""Under-ice phytoplankton vs white ice, snow and light in South Sparkling Bog, 2019-2021 (0.7 km from Little Rock Lake).

NTL-LTER knb-lter-ntl.418.1 (phytoplankton, Phycotech) and 419.1 (snow, ice, Secchi), downloaded by the user from EDI. Snow was
left in winter 2019 and cleared in 2020 and 2021 (Socha et al. 2023, L&O). Only dates with both measurements are paired.
Light through the ice is CALCULATED from the measured layers with the optics in underice_light.py, not measured.
Three winters only: correlations across dates are pseudo-replicated, so each is also computed after removing winter means.
Out: data/model/underice_algae_pairs.csv, underice_algae_stats.json, underice_algae.png
Run: .venv/bin/python underice_algae.py
"""
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.stats import spearmanr

from underice_light import ALB, KAP

OUT = os.path.join("data", "model")
G = {"Chlorophyta": "Green algae", "Cyanophyta": "Cyanobacteria", "Chrysophyta": "Golden algae"}
COL = {"Green algae": "#6aa84f", "Cyanobacteria": "#2f8f9d", "Golden algae": "#e0a93b", "Other": "#c9c9c9"}


def main():
    p = pd.read_csv("data/knb-lter-ntl.418.1/SSB_phytoplankton.csv", parse_dates=["sampledate"])
    p["g"], p["bv"] = p.division.map(G).fillna("Other"), p.biovolume_conc / 1e6   # cubic um per mL -> cubic mm per L
    B = p.pivot_table(index="sampledate", columns="g", values="bv", aggfunc="sum").fillna(0)[list(COL)]
    I = pd.read_csv("data/knb-lter-ntl.419.1/SSB_ice_snow_secchi.csv", parse_dates=["sample_date"]).set_index("sample_date")
    top = np.where(I.avsnow > 1, "snow", np.where(I.whiteice > .5, "white", "black"))
    I["light_pct"] = 100 * (1 - pd.Series(top, index=I.index).map(ALB)) * np.exp(-KAP["snow"] * I.avsnow / 100 - KAP["white"] * I.whiteice / 100 - KAP["black"] * I.blackice / 100)
    d = B.join(I, how="inner")
    d["biovolume"], d["winter"] = d[list(COL)].sum(axis=1), d.index.year
    d["green_pct"] = 100 * d["Green algae"] / d.biovolume
    d.drop(columns="Lake").round(3).to_csv(os.path.join(OUT, "underice_algae_pairs.csv"))
    print(d[["winter", "avsnow", "whiteice", "blackice", "light_pct", "biovolume", "green_pct"]].round(1).to_string())
    print(d.groupby("winter")[["whiteice", "avsnow", "light_pct", "biovolume", "green_pct"]].mean().round(1).to_string())
    d["log_bv"] = np.log10(d.biovolume)
    d["doy"] = d.index.dayofyear
    res = {}
    for x in ("whiteice", "avsnow", "blackice", "light_pct", "doy"):
        for y in ("log_bv", "green_pct"):
            c = d[[x, y]] - d.groupby("winter")[[x, y]].transform("mean")
            a, b = spearmanr(d[x], d[y]), spearmanr(c[x], c[y])
            res[f"{y}_{x}"] = {"rho": a.statistic, "p": a.pvalue, "rho_within": b.statistic, "p_within": b.pvalue}
            print(f"{y:10s} vs {x:10s} all dates rho {a.statistic:+.2f} (p {a.pvalue:.3f}) | within winters rho {b.statistic:+.2f} (p {b.pvalue:.2f})")
    json.dump(res, open(os.path.join(OUT, "underice_algae_stats.json"), "w"), indent=1)

    plt.rcParams.update({"font.family": ["Helvetica Neue", "Arial", "DejaVu Sans"], "font.size": 10.5})
    fig, ax = plt.subplots(1, 2, figsize=(13, 5), gridspec_kw={"width_ratios": [1.6, 1]})
    x = np.arange(len(d)) + .8 * (d.winter - 2019).to_numpy()
    base = np.zeros(len(d))
    for k, c in COL.items():
        ax[0].bar(x, d[k], .8, bottom=base, color=c, label=k, edgecolor="white", linewidth=.5)
        base += d[k].to_numpy()
    for xi, t, w in zip(x, base, d.whiteice):
        ax[0].text(xi, t + .15, f"{w:.0f}", ha="center", fontsize=9.5, color="#555")
    ax[0].set_xticks(x, [f"{t:%b} {t.day}" for t in d.index], rotation=45)
    for w, g in pd.Series(x, index=d.winter).groupby(level=0):
        ax[0].text(g.mean(), 12.6, f"{w}\n{'snow left' if w == 2019 else 'snow cleared'}", ha="center", va="bottom")
    ax[0].set(ylim=(0, 12.4), ylabel="algal biovolume, mm³ per litre")
    ax[0].legend(frameon=False, loc="upper left", title="numbers: white ice, cm", alignment="left")
    for (w, g), c in zip(d.groupby("winter"), ("#8f8f8f", "#c2572b", "#4a6fa5")):
        ax[1].scatter(g.whiteice, g.biovolume, s=55, color=c, label=str(w), edgecolor="white")
    ax[1].set(yscale="log", xlabel="white ice, cm", ylabel="algal biovolume, mm³ per litre (log scale)", xlim=(-1.5, 50))
    ax[1].set_yticks([.3, 1, 3, 10], ["0.3", "1", "3", "10"])
    ax[1].minorticks_off()
    ax[1].legend(frameon=False)
    for a in ax:
        a.spines[["top", "right"]].set_visible(False)
    fig.suptitle("Algae under the ice, South Sparkling Bog", x=.01, ha="left", fontsize=14)
    fig.tight_layout(rect=(0, 0, 1, .99))
    fig.savefig(os.path.join(OUT, "underice_algae.png"), dpi=150)


if __name__ == "__main__":
    main()
