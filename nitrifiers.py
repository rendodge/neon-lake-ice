#!/usr/bin/env python3
"""Nitrate-making microbes (nitrifiers) in Crampton and Little Rock, from NEON 16S taxon tables (DP1.20141.002).

NEON's genus labels are not used on their own: each abundant candidate was aligned to NCBI type-strain 16S sequences
(BioProjects 33175 and 33317; about 373 bases). Kept:
  ammonia oxidizers   otu.5433 Nitrosospira multiformis 99.7%;
                      otu.1301 Nitrosotalea devaniterrae 99.7% (archaeon; NEON calls it Nitrosarchaeum, confidence 0.44)
  nitrite oxidizers   otu.511 Nitrospira 95.4%
Uncertain, shown separately: otu.398 and otu.1514 (NEON: Nitrosospira, only ~94% to any ammonia oxidizer).
Dropped: otu.427531 (NEON: Nitrosospira; its first 150 bases are identical to the abundant methylotroph otu.101, so it is probably
a PCR hybrid), and otu.25403 and otu.673986 (NEON: Nitrosospira, but closer to Sulfuricella/Gallionella).
OTU names differ between releases (the provisional 2025 tables use release27_16s_OTU_...), so samples are matched by DNA sequence. Shares are % of 16S reads: they compare samples, not
cell numbers, and presence of a gene sequence is not proof of activity.
Out: data/microbes_tidy/nitrifiers.csv, nitrifier_tests.json, nitrifiers.png
Run: .venv/bin/python nitrifiers.py   (after download_microbes.py)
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

from nitrate_vs_algae import nitrogen

OUT = os.path.join("data", "microbes_tidy")
G = {"nitrosospira": ["5433"], "nitrosotalea": ["1301"], "nitrospira": ["511"], "uncertain": ["398", "1514"]}


def load():
    M = pd.concat([pd.read_csv(f) for f in glob.glob("data/microbes/*/*/*SampleMetadata_16S*")]).drop_duplicates("dnaSampleID")
    T = pd.concat([pd.read_csv(f, usecols=["dnaSampleID", "sequenceName", "taxonSequence", "individualCount"]) for f in glob.glob("data/microbes/*/*/*_16S_map*")])
    T["id"], M["id"] = T.dnaSampleID.str.upper(), M.dnaSampleID.str.upper()
    tot = T.groupby("id").individualCount.sum()
    seq = T.drop_duplicates("sequenceName").set_index("sequenceName").taxonSequence
    D = M[["id", "siteID", "collectDate", "namedLocation", "sequencerRunID"]].set_index("id")
    D["reads"] = tot
    for g, o in G.items():
        D[g] = 100 * T[T.taxonSequence.isin([seq[f"ay26_16s_otu.{k}"] for k in o])].groupby("id").individualCount.sum().reindex(D.index).fillna(0) / tot
    D["ammonia_oxidizers"] = D.nitrosospira + D.nitrosotalea
    D["date"] = pd.to_datetime(D.collectDate, utc=True).dt.tz_localize(None).dt.normalize()
    D["depth"] = D.namedLocation.str[-2:]
    ice = pd.read_csv("data/sentinel2/ice_dates.csv", parse_dates=["ice_on", "ice_off"])
    D["under_ice"] = [bool(((ice.site == s) & (ice.ice_on <= d) & (ice.ice_off >= d)).any()) for s, d in zip(D.siteID, D.date)]
    D["days_since_ice_on"] = [next(((d - i.ice_on).days for i in ice[ice.site == s].itertuples() if i.ice_on <= d <= i.ice_off), np.nan) for s, d in zip(D.siteID, D.date)]
    for a, c in (("NO3+NO2 - N", "no3"), ("NH4 - N", "nh4")):
        N = nitrogen(a)
        v = []
        for r in D.itertuples():
            q = N[(N.siteID == r.siteID) & (N["loc"].str.upper() == r.depth.upper()) & ((N.date - r.date).abs().dt.days <= 7)]
            v.append(q.v.loc[(q.date - r.date).abs().idxmin()] if len(q) else np.nan)
        D[c] = v
    return D.reset_index().sort_values(["siteID", "date", "depth"])


def main():
    os.makedirs(OUT, exist_ok=True)
    D = load()
    D.round(4).to_csv(os.path.join(OUT, "nitrifiers.csv"), index=False)
    R = {"samples": D.groupby(["siteID", "under_ice"]).size().unstack().to_dict()}
    D["layer"] = np.where(D.depth == "c2", "deep", "surface")
    print(D.groupby(["siteID", "layer", "under_ice"])[["nitrosospira", "nitrosotalea", "nitrospira", "uncertain", "ammonia_oxidizers"]].agg(["mean", "median"]).round(3).to_string())
    print(D.groupby(["siteID", "layer", "under_ice"])[["nitrosospira", "nitrosotalea", "nitrospira"]].agg(lambda x: f"{(x > 0).sum()}/{len(x)}").to_string())
    print(D[D.under_ice][["siteID", "date", "depth", "sequencerRunID", "reads", "days_since_ice_on", "nitrosospira", "nitrosotalea", "nitrospira", "uncertain", "no3", "nh4"]].round(3).to_string())
    print(D[~D.under_ice & (D.ammonia_oxidizers > .02)][["siteID", "date", "depth", "nitrosospira", "nitrosotalea", "nitrospira", "no3", "nh4"]].round(3).to_string())
    S = D[D.layer == "surface"]
    for g in ("ammonia_oxidizers", "nitrosospira", "nitrosotalea", "nitrospira", "uncertain"):
        for s, x in S.groupby("siteID"):
            R[f"{g} {s} under ice vs open"] = {"ice_median": round(x[x.under_ice][g].median(), 4), "open_median": round(x[~x.under_ice][g].median(), 4), "p": round(float(mannwhitneyu(x[x.under_ice][g], x[~x.under_ice][g]).pvalue), 5)}
        w = S[S.under_ice]
        a, b = w[w.siteID == "LIRO"][g], w[w.siteID == "CRAM"][g]
        R[f"{g} under ice, LIRO vs CRAM"] = {"LIRO": round(a.median(), 4), "CRAM": round(b.median(), 4), "n": [len(a), len(b)], "p": round(float(mannwhitneyu(a, b).pvalue), 5)}
        for s in ("LIRO", "CRAM"):
            x = w[(w.siteID == s)].dropna(subset=["no3"])
            for c in ("no3", "days_since_ice_on"):
                if x[g].nunique() > 1:
                    q = spearmanr(x[g], x[c])
                    R[f"{g} under ice {s} vs {c}"] = {"n": len(x), "rho": round(float(q.statistic), 2), "p": round(float(q.pvalue), 3)}
    json.dump(R, open(os.path.join(OUT, "nitrifier_tests.json"), "w"), indent=1, default=str)
    print(json.dumps(R, indent=0, default=str))

    plt.rcParams.update({"font.family": ["Helvetica Neue", "Arial", "DejaVu Sans"], "font.size": 10.5})
    C, NM = {"CRAM": "#257de0", "LIRO": "#f47230"}, {"CRAM": "Crampton", "LIRO": "Little Rock"}
    fig, ax = plt.subplots(1, 2, figsize=(13, 4.8), gridspec_kw={"width_ratios": [1.5, 1]})
    ice = pd.read_csv("data/sentinel2/ice_dates.csv", parse_dates=["ice_on", "ice_off"])
    for i in ice[(ice.site == "LIRO") & (ice.winter >= 2019)].itertuples():
        ax[0].axvspan(i.ice_on, i.ice_off, color="#9dc8f7", alpha=.25, lw=0)
    for s, x in S.groupby("siteID"):
        x = x.groupby("date").ammonia_oxidizers.mean()
        ax[0].plot(x.index, x, "o-", color=C[s], ms=5, lw=1.2, label=NM[s])
    ax[0].set(ylabel="% of bacterial and archaeal DNA reads", xlim=(pd.Timestamp(2018, 9, 15), pd.Timestamp(2025, 12, 31)))
    ax[0].set_title("Ammonia-oxidizing microbes in surface water (shaded: ice)", loc="left")
    ax[0].legend(frameon=False)
    w = S[S.under_ice].dropna(subset=["no3"])
    for s, x in w.groupby("siteID"):
        ax[1].scatter(x.ammonia_oxidizers, x.no3, s=50, color=C[s], edgecolor="white", label=NM[s])
        for r in x.itertuples():
            ax[1].annotate(f"{r.date:%b} ’{r.date:%y}", (r.ammonia_oxidizers, r.no3), xytext=(5, 3), textcoords="offset points", fontsize=8, color="#666")
    ax[1].set(xlabel="ammonia oxidizers, % of reads", ylabel="nitrate, µg N/L")
    ax[1].set_title("Same samples under the ice: nitrate", loc="left")
    for a in ax:
        a.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "nitrifiers.png"), dpi=150)


if __name__ == "__main__":
    main()
