#!/usr/bin/env python3
"""Nitrosospira in NTL-LTER's bog lake bacteria series (2005, 2007-2009), compared with the NEON lakes.

Data: Linz et al. 2017 (mSphere, doi:10.1128/mSphere.00169-17), 16S V4, eight bog lakes in Vilas County, WI; every sample is
rarefied to 2,500 reads, so one read = 0.04% and rarer microbes are invisible. Tables from the CRAN package OTUtable 1.1.2
(same data as EDI knb-lter-ntl.349), representative sequences from github.com/McMahonLab/North_Temperate_Lakes-Microbial_Observatory.
Otu1024 is named Nitrosovibrio tenuis there, now Nitrosospira tenuis. Its 148 bases match Nitrosospira type strains at 99.3%
(nearest other genus 98.0%) and the main NEON sequence at 98.6%: same genus, not the same strain.
Replicates from one lake, layer and day are averaged. Ice dates are Trout Bog's (knb-lter-ntl.32), used for all eight bogs.
Out: data/ntl_microbes/bog_nitrosospira.csv, bog_nitrosospira_tests.json, bog_nitrosospira.png
Run: .venv/bin/python bog_nitrifiers.py
"""
import json

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import pyreadr
from scipy.stats import fisher_exact

D = "data/ntl_microbes/"
LAKES = {"FB": ("Forestry Bog", 2), "CB": ("Crystal Bog", 2.5), "NS": ("North Sparkling Bog", 4.5), "WS": ("West Sparkling Bog", 4.6),
         "TB": ("Trout Bog", 7), "SS": ("South Sparkling Bog", 8), "HK": ("Hell's Kitchen", 19.3), "MA": ("Mary Lake", 21.5)}


def main():
    O = next(iter(pyreadr.read_r(D + "otu_table.rda").values()))
    x = O.columns.to_series().str.extract(r"^([A-Z]{2})([EHU])(\d{1,2}[A-Za-z]{3}\d{2})")
    c = pd.DataFrame({"lake": x[0], "layer": x[1].map({"E": "upper", "H": "deep", "U": "unknown"}), "date": pd.to_datetime(x[2].str.zfill(7).str.title(), format="%d%b%y"), "reads": O.loc["Otu1024"]})
    assert c.date.notna().all()
    g = c.groupby(["lake", "layer", "date"]).agg(samples=("reads", "size"), reads=("reads", "sum")).reset_index()
    g["share_pct"] = 100 * g.reads / (2500 * g.samples)
    ice = pd.read_csv("data/ntl32_v10.csv", parse_dates=["ice_on", "ice_off"])
    ice = ice[ice.lakeid == "TB"]
    g["under_ice"] = [bool(((ice.ice_on <= d) & (ice.ice_off >= d)).any()) for d in g.date]
    g.to_csv(D + "bog_nitrosospira.csv", index=False)
    k = g[g.layer != "unknown"]
    T = k.groupby(["lake", "layer"]).agg(days=("reads", "size"), found=("reads", lambda v: int((v > 0).sum())), mean_pct=("share_pct", "mean")).reset_index()
    T["lake_name"], T["depth_m"] = T.lake.map(lambda s: LAKES[s][0]), T.lake.map(lambda s: LAKES[s][1])
    print(T.sort_values(["depth_m", "layer"]).round(4).to_string(index=False))
    u = g[g.under_ice]
    print(u.to_string(index=False))
    h = k[k.layer == "deep"]
    m, o = h[h.lake.isin(["HK", "MA"])], h[~h.lake.isin(["HK", "MA"])]
    t = [[int((m.reads > 0).sum()), int((m.reads == 0).sum())], [int((o.reads > 0).sum()), int((o.reads == 0).sum())]]
    N = pd.read_csv("data/microbes_tidy/nitrifiers.csv", parse_dates=["date"])
    w = N[(N.siteID == "LIRO") & N.under_ice & (N.date.dt.year >= 2020)]
    res = {"samples": int(len(c)), "reads_total": int(2500 * len(c)), "reads_found": int(c.reads.sum()), "samples_found": int((c.reads > 0).sum()),
           "deep_water_HK_MA_vs_other_bogs": {"table": t, "p_fisher": float(fisher_exact(t).pvalue)}, "under_ice": {"lake_layer_days": len(u), "samples": int(u.samples.sum()), "found": int((u.reads > 0).sum())},
           "max_share_pct": round(float(g.share_pct.max()), 3), "reads_expected_per_bog_sample_at_little_rock_median": round(25 * float(w.nitrosospira.median()), 1), "little_rock_winter_median_pct": round(float(w.nitrosospira.median()), 3)}
    json.dump(res, open(D + "bog_nitrosospira_tests.json", "w"), indent=1)
    print(json.dumps(res, indent=1))

    plt.rcParams.update({"font.family": ["Helvetica Neue", "Arial", "DejaVu Sans"], "font.size": 12})
    fig, ax = plt.subplots(figsize=(12, 6))
    rows = [(l, y) for l in sorted(LAKES, key=lambda s: LAKES[s][1]) for y in ("upper", "deep")][::-1]
    ax.axvspan(1, 112, color="#9dc8f7", alpha=.25, lw=0)
    ax.axvspan(327, 366, color="#9dc8f7", alpha=.25, lw=0)
    for i, (l, y) in enumerate(rows):
        q = k[(k.lake == l) & (k.layer == y)]
        d = q.date.dt.dayofyear
        ax.scatter(d[q.reads == 0], [i] * int((q.reads == 0).sum()), s=16, color="#c4c4c4", lw=0)
        p = q[q.reads > 0]
        ax.scatter(p.date.dt.dayofyear, [i] * len(p), s=30 + 500 * p.share_pct, color="#c2572b", edgecolor="white", zorder=3)
        ax.text(370, i, f"{len(p)} of {len(q)}", va="center", fontsize=11, color="#c2572b" if len(p) else "#777")
        if y == "upper":
            ax.axhline(i + .5, color="#e5e5e5", lw=.8, zorder=0)
    ax.text(370, len(rows) - .2, "days found", fontsize=11, color="#555")
    ax.set_yticks(range(len(rows)), [f"{LAKES[l][0]} ({LAKES[l][1]:g} m), upper" if y == "upper" else "deep" for l, y in rows])
    ax.set_xticks([1, 60, 121, 182, 244, 305], ["Jan", "Mar", "May", "Jul", "Sep", "Nov"])
    ax.set(xlim=(0, 366), ylim=(-.7, len(rows) - .3))
    ax.spines[["top", "right"]].set_visible(False)
    ax.set_title("Nitrosospira in eight bog lakes, 2005–2009: found mostly in the deep water of the two deepest\n", loc="left", fontsize=14)
    ax.text(0, 1.02, "orange: found (bigger = more); grey: sampled, not found; blue: usual ice season", transform=ax.transAxes, color="#555")
    fig.tight_layout()
    fig.savefig(D + "bog_nitrosospira.png", dpi=150)


if __name__ == "__main__":
    main()
