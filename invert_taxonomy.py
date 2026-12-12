#!/usr/bin/env python3
"""How good is NEON's macroinvertebrate taxonomy at CRAM and LIRO, and what can it support?

Inputs: download_inverts.py -> data/inverts/. Outputs (data/inverts_tidy/):
  genus_by_sample.csv     analysis-ready counts: one row per sample and harmonized taxon (see harmonize())
  taxonomy_evaluation.json, taxonomy_evaluation.png

1. Detail: share of individuals identified to genus or finer, by group.
2. Lab switch: three contract labs did the identifications (GEI 2015-Apr 2016, EcoAnalysts Jul 2016-Jul 2021, Rhithron from
   Sep 2021). Turnover between consecutive years (same lake, season and sampler) across the 2021 switch is compared with
   turnover within one lab, at several name levels. If taxonomy were consistent the two would be equal.
3. DNA: COI metabarcoding of 30 July sweeps (2018-2022) vs microscope identifications of the same sweeps.
   percentSequenceMatch is a percentage from Jonah Ventures but a 0-1 confidence from Laragen (2022), so cut-offs differ.
Run: .venv/bin/python invert_taxonomy.py
"""
import glob
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.stats import mannwhitneyu

OUT = os.path.join("data", "inverts_tidy")
# same animals, different names between labs or methods
FAMILY = {"Pisidiidae": "Sphaeriidae"}
GENUS = {"Tetragoneuria": "Epitheca", "Conchapelopia": "Thienemannimyia"}
MACRO = ["Arthropoda", "Annelida", "Mollusca", "Platyhelminthes", "Cnidaria"]
MICROCRUST = ["Branchiopoda", "Hexanauplia", "Maxillopoda"]


def cat(p, t):
    return pd.concat([pd.read_csv(f, low_memory=False) for f in sorted(glob.glob(f"data/inverts/{p}/*/*/NEON.D05.*.{t}.*.csv"))], ignore_index=True)


def first(s):
    """'Bezzia/Palpomyia' -> 'Bezzia'; drops subgenus and group words."""
    return s.where(s.isna(), s.astype(str).str.split("/").str[0].str.split(" ").str[0])


def load():
    T, F = cat("DP1.20120.001", "inv_taxonomyProcessed"), cat("DP1.20120.001", "inv_fieldData")
    T = T[T.targetTaxaPresent == "Y"].merge(F[["sampleID", "samplerType", "habitatType", "benthicArea", "boutNumber"]], on="sampleID")
    T["lab"] = T.laboratoryName.str.split().str[0]
    T["year"] = T.collectDate.str[:4].astype(int)
    T["n"] = T.estimatedTotalCount.fillna(T.individualCount)
    T["genus"] = first(T.genus)
    T.loc[T.scientificName.str.contains("Thienemannimyia|Conchapelopia", na=False), "genus"] = "Thienemannimyia"
    T["genus"], T["family"] = T.genus.replace(GENUS), T.family.replace(FAMILY)
    T["level"] = np.where(T.taxonRank.isin(["species", "speciesGroup", "subgenus", "genus"]), "genus or finer",
                          np.where(T.taxonRank.isin(["family", "subfamily", "tribe"]), "family, subfamily or tribe", "coarser"))
    return T, F


def harmonize(T):
    """Genus where known, else the finest coarser name. Ostracods are dropped: only Rhithron counted them routinely."""
    x = T[T["class"].ne("Ostracoda") & ~T.scientificName.str.contains("Ostracod", na=False)].copy()
    coarse = x.subfamily.where(x.family == "Chironomidae").fillna(x.family).fillna(x["order"]).fillna(x["class"]).fillna(x.phylum)
    x["taxon"], x["taxon_level"] = x.genus.fillna(coarse), np.where(x.genus.notna(), "genus", "coarser")
    k = ["siteID", "sampleID", "collectDate", "year", "boutNumber", "samplerType", "benthicArea", "lab", "phylum", "class", "order", "family", "taxon", "taxon_level"]
    g = x.groupby(k, dropna=False).n.sum().reset_index()
    g["per_m2"] = (g.n / g.benthicArea).round(1)
    return g


def turnover(T, col):
    k = ["siteID", "samplerType", "boutNumber"]
    M = T.dropna(subset=[col]).pivot_table(index=k + ["year"], columns=col, values="n", aggfunc="sum", fill_value=0) > 0
    lab = T.groupby(k + ["year"]).lab.first()
    rows = []
    for i in M.index:
        j = i[:3] + (i[3] + 1,)
        if j in M.index and "GEI" not in (lab[i], lab[j]):
            a, b = M.loc[i], M.loc[j]
            rows.append((lab[i] != lab[j], 1 - (a & b).sum() / (a | b).sum()))
    d = pd.DataFrame(rows, columns=["switch", "v"])
    w, s = d[~d.switch].v, d[d.switch].v
    return {"within_lab": round(w.mean(), 3), "across_switch": round(s.mean(), 3), "n_within": len(w), "n_across": len(s), "p": round(float(mannwhitneyu(s, w).pvalue), 4)}


def dna(T):
    D = cat("DP1.20126.001", "inv_metabarcodeTaxonomy")
    D["sampleID"], D["q"], D["reads"] = D.dnaSampleID.str.replace(r"\.DNA.*", "", regex=True), pd.to_numeric(D.percentSequenceMatch, errors="coerce"), D.individualCount
    D["genus"], D["family"] = first(D.genus).replace(GENUS), D.family.replace(FAMILY)
    tot = D.groupby("sampleID").reads.sum()
    jv = D.laboratoryName.str.startswith("Jonah")
    M, out, miss = T[T.sampleID.isin(tot.index)], {}, {}
    for rank, cut in (("family", 90), ("genus", 95)):
        ok = np.where(jv, D.q >= cut, D.q >= .8)
        q = D[ok & D.phylum.isin(MACRO) & ~D["class"].isin(MICROCRUST) & D[rank].notna()].groupby(["sampleID", rank]).reads.sum().reset_index()
        q = q[(q.reads >= 5) & (q.reads / q.sampleID.map(tot) >= 1e-4)]
        m = M.dropna(subset=[rank]).groupby(["sampleID", rank]).n.sum().reset_index()
        rows = []
        for s in tot.index:
            a, b = m[m.sampleID == s].set_index(rank).n, set(q[q.sampleID == s][rank])
            both = [t for t in a.index if t in b]
            rows.append((s[5:9], len(a), len(b), len(both), len(both) / len(a), len(both) / max(len(b), 1), a[both].sum() / a.sum()))
        r = pd.DataFrame(rows, columns=["year", "microscope", "dna", "both", "microscope_taxa_found_by_dna", "dna_taxa_seen_by_microscope", "individuals_in_taxa_found_by_dna"])
        out[rank] = r.drop(columns="year").mean().round(3).to_dict() | {"by_year": r.groupby("year").microscope_taxa_found_by_dna.mean().round(2).to_dict()}
        c = m.groupby(rank).sampleID.nunique()
        miss[rank] = [t for t in c[c >= 10].sort_values(ascending=False).index if t not in set(q[rank])]
    out["common_under_microscope_never_by_dna"] = miss
    return out


def main():
    os.makedirs(OUT, exist_ok=True)
    T, F = load()
    H = harmonize(T)
    H.to_csv(os.path.join(OUT, "genus_by_sample.csv"), index=False)
    grp = np.where(T.family == "Chironomidae", "Midges (Chironomidae)", np.where(T["class"] == "Insecta", T["order"], T["class"].fillna(T.phylum)))
    lv = T.assign(g=grp).pivot_table(index="g", columns="level", values="n", aggfunc="sum").fillna(0)
    lv = lv.loc[lv.sum(axis=1).sort_values(ascending=False).index[:11]]
    X = T.copy()
    X["species_name"] = X.scientificName
    X["subfam"] = X.family
    res = {"samples": int(T.sampleID.nunique()), "individuals_estimated": int(T.n.sum()), "individuals_identified": int(T.individualCount.sum()), "names": int(T.acceptedTaxonID.nunique()),
           "genera": int(T.genus.nunique()), "families": int(T.family.nunique()), "samples_by_lab": T.groupby("lab").sampleID.nunique().to_dict(),
           "share_by_level": (T.groupby("level").n.sum() / T.n.sum()).round(3).to_dict(),
           "turnover_jaccard": {"as published (species-level names)": turnover(X, "species_name"), "genus": turnover(X, "genus"), "family": turnover(X, "subfam"), "harmonized table": turnover(H.assign(x=H.taxon), "x")},
           "ostracod_share_of_samples": (T[T["class"].eq("Ostracoda")].groupby("lab").sampleID.nunique() / T.groupby("lab").sampleID.nunique()).fillna(0).round(3).to_dict(), "dna": dna(T)}
    # for the dashboard: identification level by group, and composition by year (mean of sample shares, harmonized table)
    res["level_by_group"] = {g: {"share_of_all": round(float(r.sum() / T.n.sum()), 3), **(r / r.sum()).round(3).to_dict()} for g, r in lv.iterrows()}
    H["g"] = np.select([H.family == "Chironomidae", H["order"] == "Diptera", H["order"] == "Ephemeroptera", H["order"] == "Trichoptera", H["class"] == "Oligochaeta", H["class"] == "Arachnida", H.phylum == "Nematoda"],
                       ["Midges", "Other flies", "Mayflies", "Caddisflies", "Segmented worms", "Mites", "Roundworms"], "Other")
    P = H.pivot_table(index=["siteID", "year", "sampleID"], columns="g", values="n", aggfunc="sum", fill_value=0)
    P = P.div(P.sum(axis=1), axis=0)
    c = P.groupby(level=[0, 1]).mean().round(4)
    ns = P.groupby(level=[0, 1]).size()
    res["composition"] = {s: [{"year": int(y), "samples": int(ns[s, y]), **r.to_dict()} for (_, y), r in c.loc[[s]].iterrows()] for s in ("CRAM", "LIRO")}
    json.dump(res, open(os.path.join(OUT, "taxonomy_evaluation.json"), "w"), indent=1)
    print(json.dumps(res, indent=1))

    plt.rcParams.update({"font.family": ["Helvetica Neue", "Arial", "DejaVu Sans"], "font.size": 10.5})
    fig, ax = plt.subplots(1, 3, figsize=(15, 5.2), gridspec_kw={"width_ratios": [1.35, 1, 1]})
    p, left = 100 * lv.div(lv.sum(axis=1), axis=0), np.zeros(len(lv))
    y = np.arange(len(lv))[::-1]
    for k, c in (("genus or finer", "#1f7a6d"), ("family, subfamily or tribe", "#8cc9bf"), ("coarser", "#d9d9d9")):
        ax[0].barh(y, p[k], left=left, color=c, label=k, edgecolor="white")
        left += p[k].to_numpy()
    ax[0].set(yticks=y, yticklabels=[f"{g}  ({100 * lv.loc[g].sum() / T.n.sum():.0f}%)" for g in lv.index], xlabel="% of individuals", xlim=(0, 100))
    ax[0].set_title("How finely each group is identified", loc="left", pad=26)
    ax[0].legend(frameon=False, ncol=3, loc="lower left", bbox_to_anchor=(-.28, 1.0), fontsize=9, handlelength=1, columnspacing=1)
    t = res["turnover_jaccard"]
    for i, k in enumerate(["as published (species-level names)", "genus", "family"]):
        a, b = 100 * t[k]["within_lab"], 100 * t[k]["across_switch"]
        ax[1].bar(i - .2, a, .38, color="#bdbdbd", label="same lab" if i == 0 else None)
        ax[1].bar(i + .2, b, .38, color="#c2572b", label="across the 2021 lab switch" if i == 0 else None)
        for x, v in ((i - .2, a), (i + .2, b)):
            ax[1].text(x, v + 1, f"{v:.0f}%", ha="center")
        ax[1].text(i, max(a, b) + 6, "p < 0.001" if t[k]["p"] < .001 else f"p = {t[k]['p']:.2f}", ha="center", fontsize=9, color="#555")
    ax[1].set(xticks=range(3), xticklabels=["names as\npublished", "genus", "family"], ylim=(0, 84), ylabel="% of taxa not shared between years")
    ax[1].set_title("Change from one year to the next", loc="left", pad=26)
    ax[1].legend(frameon=False, loc="upper right", fontsize=9)
    for i, k in enumerate(("family", "genus")):
        for j, (v, c, l) in enumerate((("microscope_taxa_found_by_dna", "#4a6fa5", "microscope taxa found by DNA"), ("dna_taxa_seen_by_microscope", "#a9bedb", "DNA taxa seen by microscope"))):
            z = 100 * res["dna"][k][v]
            ax[2].bar(i + (j - .5) * .4, z, .38, color=c, label=l if i == 0 else None)
            ax[2].text(i + (j - .5) * .4, z + 1, f"{z:.0f}%", ha="center")
    ax[2].set(xticks=range(2), xticklabels=["family", "genus"], ylim=(0, 84), ylabel="% of taxa per sample")
    ax[2].set_title("Agreement with DNA, same 30 sweeps", loc="left", pad=26)
    ax[2].legend(frameon=False, loc="upper right", fontsize=9)
    for a in ax:
        a.spines[["top", "right"]].set_visible(False)
    fig.suptitle("NEON macroinvertebrate taxonomy at Crampton and Little Rock lakes", x=.01, ha="left", fontsize=14)
    fig.tight_layout(rect=(0, 0, 1, .98))
    fig.savefig(os.path.join(OUT, "taxonomy_evaluation.png"), dpi=150)


if __name__ == "__main__":
    main()
