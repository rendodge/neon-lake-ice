#!/usr/bin/env python3
"""Tidy and summarise NEON riparian, isotope and surface-water microbe products for CRAM and LIRO.

Inputs (from download_extra.py, data/extra/<product>/<site>/<month>/):
  DP1.20275.001 Riparian composition and structure  -> rip_assessment (10 shoreline points per lake per year)
  DP1.20276.001 Stable isotopes in groundwater      -> gsi_externalLabH2OIsotopes (wells around each lake)
  DP1.20206.001 Stable isotopes in surface water    -> asi_externalLabH2OIsotopes (lake water, for contrast)
  DP1.20278.001 Surface water microbe group abundances (qPCR 16S bacteria+archaea, ITS fungi; copies per ng DNA)
  DP1.20281.001 Surface water microbe metagenome sequences (sample + sequencing metadata)
  DP1.20282.001 Surface water microbe marker gene sequences (16S / ITS amplicon sequencing metadata)
Benthic microbe products (DP1.20277/20279/20280) are not collected at CRAM or LIRO.

Ice status of a sample date uses the Sentinel-2 ice-on/ice-off dates (data/sentinel2/ice_dates.csv);
winters without a Sentinel-2 date fall back to Dec-Mar = under ice.

Outputs in data/extra_tidy/: riparian_points.csv, riparian_summary.json, isotopes.csv, isotope_stats.json,
microbe_qpcr.csv, microbe_qpcr_tests.csv, sequencing_inventory.csv.
Run: .venv/bin/python extra_products.py
"""
import glob
import json
import os

import numpy as np
import pandas as pd
from scipy import stats

D = os.path.join("data", "extra")
OUT = os.path.join("data", "extra_tidy")
COVER_MID = {"Absent (0 %)": 0, "Sparse (0 to 10 %)": 5, "Moderate (10 to 40 %)": 25,
             "Heavy (40 to 75 %)": 57.5, "Very Heavy (> 75 %)": 87.5}
LAYERS = {"bigTreeCoverClass": "Big trees", "smallTreeCoverClass": "Small trees",
          "woodyShrubSaplingCoverClass": "Shrubs/saplings", "tallHerbCoverClass": "Tall herbs",
          "woodyShrubGroundCoverClass": "Woody ground cover", "shortHerbCoverClass": "Short herbs",
          "bareDirtCoverClass": "Bare ground", "standingWaterCoverClass": "Standing water"}
CONIFER = {"TSCA", "TSUGASPP", "PIST", "PIGL", "PIRE", "PINUSSPP", "ABBA", "THOC2"}


def cat(product, table):
    fs = glob.glob(os.path.join(D, product, "*", "*", f"*.{table}.*.csv"))
    return pd.concat((pd.read_csv(f, low_memory=False) for f in fs), ignore_index=True) if fs else pd.DataFrame()


def ice_status(site, dates):
    """'under-ice' / 'open water' for each timestamp, from Sentinel-2 ice dates (fallback Dec-Mar)."""
    s2 = pd.read_csv(os.path.join("data", "sentinel2", "ice_dates.csv"))
    s2 = s2[s2.site == site].set_index("winter")
    out = []
    for t in pd.to_datetime(dates):
        w = t.year + (t.month >= 10)
        on = pd.to_datetime(s2.at[w, "ice_on"]) if w in s2.index and isinstance(s2.at[w, "ice_on"], str) else None
        off = pd.to_datetime(s2.at[w, "ice_off"]) if w in s2.index and isinstance(s2.at[w, "ice_off"], str) else None
        if on is not None and off is not None:
            out.append("under-ice" if on <= t <= off else "open water")
        elif off is not None and t.month <= 6:
            out.append("under-ice" if t <= off else "open water")
        else:
            out.append("under-ice" if t.month in (12, 1, 2, 3) else "open water")
    return out


def riparian():
    r = cat("DP1.20275.001", "rip_assessment")
    r["year"] = pd.to_datetime(r["startDate"]).dt.year
    r["point"] = r["namedLocation"].str.extract(r"point\.(\d+)").astype(int)
    for c in LAYERS:
        r[c + "_pct"] = r[c].map(COVER_MID)
    # unrecorded dominant species stay missing so they do not count as "not conifer"
    r["conifer_dominant"] = r["riparianDominantVegetation"].isin(CONIFER).where(r["riparianDominantVegetation"].notna())
    keep = ["siteID", "year", "point", "decimalLatitude", "decimalLongitude", "riparianSubclass", "riparianDominantVegetation",
            "scientificName", "dominantBankAngle", "dominantBankTexture", "roadPresence", "boatRampPresence",
            "buildingPresence", "pavementPresence", "trashPresence", "conifer_dominant"] + [c + "_pct" for c in LAYERS]
    r = r[keep].sort_values(["siteID", "year", "point"])
    r.to_csv(os.path.join(OUT, "riparian_points.csv"), index=False)
    summ = {}
    for site, g in r.groupby("siteID"):
        sp = g["scientificName"].fillna("unrecorded").str.replace(r" \(.*|( [A-Z][a-z]*\.?)+$| L\.$", "", regex=True)
        sp = sp.str.replace(r"\s+(Marshall|Aiton|Carrière|Voss|L\.)$", "", regex=True)
        share = (sp.value_counts(normalize=True) * 100).round(1)
        yearly = g.groupby("year").agg(conifer=("conifer_dominant", lambda x: x.dropna().astype(float).mean()),
                                       n_rec=("conifer_dominant", "count"),
                                       big=("bigTreeCoverClass_pct", "mean"), small=("smallTreeCoverClass_pct", "mean"))
        yy = yearly[yearly.n_rec >= 5]
        tr = stats.kendalltau(yy.index, yy["conifer"]) if len(yy) > 3 else None
        summ[site] = {
            "n_obs": len(g), "years": [int(g.year.min()), int(g.year.max())], "n_points": int(g.point.nunique()),
            "species": [[k, float(v)] for k, v in share.items()],
            "layers": [[LAYERS[c], round(float(g[c + "_pct"].mean()), 1)] for c in LAYERS],
            "conifer_by_year": [[int(y), round(float(v.conifer) * 100) if v.n_rec else None, round(float(v.big), 1), round(float(v.small), 1), int(v.n_rec)]
                                for y, v in yearly.iterrows()],
            "conifer_tau_p": [round(float(tr.statistic), 2), round(float(tr.pvalue), 3)] if tr else None,
            "texture": (g["dominantBankTexture"].value_counts(normalize=True) * 100).round(0).to_dict(),
            "human_pct": round(float(g[["roadPresence", "boatRampPresence", "buildingPresence", "pavementPresence"]]
                                     .eq("Y").any(axis=1).mean() * 100), 1),
        }
    # canopy over the water edge differs between lakes?
    a = r[r.siteID == "CRAM"]["bigTreeCoverClass_pct"].dropna(); b = r[r.siteID == "LIRO"]["bigTreeCoverClass_pct"].dropna()
    summ["big_tree_mwu_p"] = round(float(stats.mannwhitneyu(a, b).pvalue), 4)
    json.dump(summ, open(os.path.join(OUT, "riparian_summary.json"), "w"), indent=1)
    return summ


def isotopes():
    gw = cat("DP1.20276.001", "gsi_externalLabH2OIsotopes")
    gw["type"] = "groundwater"
    gw["loc"] = gw["namedLocation"].str.extract(r"well\.(\d+)")[0].radd("well ")
    sw = cat("DP1.20206.001", "asi_externalLabH2OIsotopes")
    sw["type"] = "lake"
    sw["loc"] = sw["namedLocation"].str.replace(r"^\w+\.AOS\.", "", regex=True)
    cols = ["siteID", "type", "loc", "collectDate", "d18OWater", "d2HWater"]
    iso = pd.concat([gw[cols], sw[cols]], ignore_index=True).dropna(subset=["d18OWater", "d2HWater"])
    iso["date"] = pd.to_datetime(iso["collectDate"].str[:10])
    iso["dxs"] = iso["d2HWater"] - 8 * iso["d18OWater"]  # deuterium excess; low = evaporated
    iso["ice"] = ""
    for site in iso.siteID.unique():
        m = iso.siteID == site
        iso.loc[m, "ice"] = ice_status(site, iso.loc[m, "date"])
    iso = iso.sort_values(["siteID", "type", "loc", "date"])
    iso.drop(columns="collectDate").to_csv(os.path.join(OUT, "isotopes.csv"), index=False)
    st = {}
    for site, g in iso.groupby("siteID"):
        lk, gwg = g[g.type == "lake"], g[g.type == "groundwater"]
        sl = stats.linregress(lk["d18OWater"], lk["d2HWater"]) if len(lk) > 5 else None
        wells = {w: {"d18O": round(float(q["d18OWater"].mean()), 2), "sd": round(float(q["d18OWater"].std()), 2), "n": len(q)}
                 for w, q in gwg.groupby("loc")}
        ui, ow = lk[lk.ice == "under-ice"]["d18OWater"], lk[lk.ice == "open water"]["d18OWater"]
        st[site] = {"lake_d18O": round(float(lk["d18OWater"].mean()), 2), "gw_d18O": round(float(gwg["d18OWater"].mean()), 2),
                    "lake_dxs": round(float(lk["dxs"].mean()), 1), "gw_dxs": round(float(gwg["dxs"].mean()), 1),
                    "lel_slope": round(float(sl.slope), 2) if sl else None, "lel_int": round(float(sl.intercept), 1) if sl else None,
                    "lel_r2": round(float(sl.rvalue ** 2), 2) if sl else None, "wells": wells,
                    "n_lake": len(lk), "n_gw": len(gwg),
                    "underice_d18O": round(float(ui.mean()), 2) if len(ui) else None, "open_d18O": round(float(ow.mean()), 2),
                    "ice_p": round(float(stats.mannwhitneyu(ui, ow).pvalue), 4) if len(ui) > 2 else None, "n_ui": len(ui)}
    json.dump(st, open(os.path.join(OUT, "isotope_stats.json"), "w"), indent=1)
    return iso, st


def microbes():
    q = cat("DP1.20278.001", "mga_swGroupAbundances")
    q["date"] = pd.to_datetime(q["collectDate"].str[:10])
    q["loc"] = q["namedLocation"].str.replace(r"^\w+\.AOS\.", "", regex=True)
    q["group"] = q["targetGene"].map({"16S": "bacteria+archaea (16S)", "ITS": "fungi (ITS)"})
    q = q[q["meanCopyNumber"] > 0]
    q["ice"] = ""
    for site in q.siteID.unique():
        m = q.siteID == site
        q.loc[m, "ice"] = ice_status(site, q.loc[m, "date"])
    # the lab's qPCR SOP changed in Nov 2018 (v6 -> v7), raising copies per ng ~15-28x; compare within protocol version
    q["protocol"] = q["testProtocolVersion"].str.extract(r"(v\d+)")[0]
    q["log10"] = np.log10(q["meanCopyNumber"])
    ref = q[q.ice == "open water"].groupby(["siteID", "targetGene", "protocol"])["log10"].median().rename("ref")
    q = q.join(ref, on=["siteID", "targetGene", "protocol"])
    q["anom"] = q["log10"] - q["ref"]  # log10 departure from the open-water median of the same protocol era
    q["subversion"] = q["testProtocolVersion"].str.extract(r"(v[\d.]+)$")[0].replace({"v7": "v7.1"})  # v7 and v7.1 cover the same dates
    q = q[["siteID", "loc", "date", "dnaSampleID", "targetGene", "group", "protocol", "subversion", "meanCopyNumber", "copyNumberStandardDeviation",
           "anom", "nucleicAcidConcentration", "ice"]].sort_values(["siteID", "date", "loc", "targetGene"])
    q.to_csv(os.path.join(OUT, "microbe_qpcr.csv"), index=False)
    w = None
    rows = []
    for site in ("CRAM", "LIRO"):
        for gene in ("16S", "ITS"):
            g = q[(q.siteID == site) & (q.targetGene == gene)].dropna(subset=["anom"])
            a, b = g[g.ice == "under-ice"]["anom"], g[g.ice == "open water"]["anom"]
            if len(a) > 2 and len(b) > 2:
                rows.append({"site": site, "var": gene, "n_under": len(a), "n_open": len(b),
                             "median_under": a.median(), "median_open": b.median(),
                             "fold": 10 ** (a.median() - b.median()), "p": stats.mannwhitneyu(a, b).pvalue})
    t = pd.DataFrame(rows)
    t.to_csv(os.path.join(OUT, "microbe_qpcr_tests.csv"), index=False)
    # protocol steps (open water, Mann-Whitney) and the trend within the long v7 era (Kendall tau, Theil-Sen % per year)
    rows = []
    for site in ("CRAM", "LIRO"):
        for gene in ("16S", "ITS"):
            o = q[(q.siteID == site) & (q.targetGene == gene) & (q.ice == "open water")]
            lg = {p: np.log10(o[o.protocol == p]["meanCopyNumber"]) for p in ("v6", "v7", "v8")}
            r = {"site": site, "var": gene, "n_v6": len(lg["v6"]), "n_v7": len(lg["v7"]), "n_v8": len(lg["v8"])}
            for a, b in (("v6", "v7"), ("v7", "v8")):
                if len(lg[a]) > 2 and len(lg[b]) > 2:
                    r[f"step_{a}_{b}"] = 10 ** (lg[b].median() - lg[a].median())
                    r[f"p_{a}_{b}"] = stats.mannwhitneyu(lg[a], lg[b]).pvalue
            v7 = o[o.protocol == "v7"]
            yr = v7["date"].dt.year + v7["date"].dt.dayofyear / 365.25
            ly = np.log10(v7["meanCopyNumber"])
            tau = stats.kendalltau(yr, ly)
            sl = stats.theilslopes(ly, yr)
            r.update({"v7_tau": tau.statistic, "v7_p": tau.pvalue, "v7_pct_yr": (10 ** sl[0] - 1) * 100,
                      "v7_pct_lo": (10 ** sl[2] - 1) * 100, "v7_pct_hi": (10 ** sl[3] - 1) * 100})
            dna = stats.kendalltau(yr, v7["nucleicAcidConcentration"])
            r.update({"v7_dna_tau": dna.statistic, "v7_dna_p": dna.pvalue})
            # the longest single revision (v7.2, Nov 2019 - Oct 2023): does the trend survive without the v7.x steps?
            for sv in ("v7.1", "v7.2", "v7.3"):
                r[f"med_{sv}"] = 10 ** np.log10(v7[v7.subversion == sv]["meanCopyNumber"]).median()
            u = v7[v7.subversion == "v7.2"]
            uy = u["date"].dt.year + u["date"].dt.dayofyear / 365.25
            ul = np.log10(u["meanCopyNumber"])
            r.update({"v72_n": len(u), "v72_p": stats.kendalltau(uy, ul).pvalue,
                      "v72_pct_yr": (10 ** stats.theilslopes(ul, uy)[0] - 1) * 100})
            # least-squares line drawn on the dashboard (t0 = Nov 2018), plain and with an offset for each v7.x revision
            tt = (v7["date"] - pd.Timestamp("2018-11-01")).dt.days.to_numpy() / 365.25
            lv = np.log10(v7["meanCopyNumber"]).to_numpy()
            lr = stats.linregress(tt, lv)
            X = np.column_stack([np.ones(len(tt)), tt, v7.subversion == "v7.2", v7.subversion == "v7.3"]).astype(float)
            coef = np.linalg.lstsq(X, lv, rcond=None)[0]
            res = lv - X @ coef
            dof = len(lv) - X.shape[1]
            se = np.sqrt(res @ res / dof * np.linalg.inv(X.T @ X)[1, 1])
            r.update({"ols_pct_yr": (10 ** lr.slope - 1) * 100, "ols_r2": lr.rvalue ** 2, "ols_p": lr.pvalue,
                      "adj_pct_yr": (10 ** coef[1] - 1) * 100, "adj_p": 2 * stats.t.sf(abs(coef[1] / se), dof)})
            rows.append(r)
    pd.DataFrame(rows).to_csv(os.path.join(OUT, "microbe_qpcr_trends.csv"), index=False)
    return q, w, t


def sequencing():
    parts = []
    for prod, table, kind in (("DP1.20282.001", "mmg_swMarkerGeneSequencing_16S", "16S amplicon"),
                              ("DP1.20282.001", "mmg_swMarkerGeneSequencing_ITS", "ITS amplicon"),
                              ("DP1.20281.001", "mms_swMetagenomeSequencing", "metagenome")):
        s = cat(prod, table)
        if s.empty:
            continue
        s["kind"] = kind
        s["reads"] = s["sampleFilteredReadNumber"].fillna(s["sampleTotalReadNumber"])
        parts.append(s[["siteID", "namedLocation", "collectDate", "dnaSampleID", "kind", "qaqcStatus", "reads",
                        "sampleTotalReadNumber", "ncbiProjectID"]])
    s = pd.concat(parts, ignore_index=True)
    s["date"] = pd.to_datetime(s["collectDate"].str[:10])
    s["loc"] = s["namedLocation"].str.replace(r"^\w+\.AOS\.", "", regex=True)
    s["ice"] = ""
    for site in s.siteID.unique():
        m = s.siteID == site
        s.loc[m, "ice"] = ice_status(site, s.loc[m, "date"])
    raw = cat("DP1.20282.001", "mmg_swRawDataFiles")
    rawm = cat("DP1.20281.001", "mms_swRawDataFiles")
    s = s.drop(columns="collectDate").sort_values(["siteID", "date", "kind"])
    s.to_csv(os.path.join(OUT, "sequencing_inventory.csv"), index=False)
    return s, len(raw) + len(rawm)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    rs = riparian()
    for k in ("CRAM", "LIRO"):
        print(k, "riparian:", rs[k]["species"][:4], "conifer trend", rs[k]["conifer_tau_p"], "human %", rs[k]["human_pct"])
    print("big-tree cover CRAM vs LIRO p =", rs["big_tree_mwu_p"])
    iso, st = isotopes()
    print(json.dumps({k: {kk: vv for kk, vv in v.items() if kk != "wells"} for k, v in st.items()}, indent=1))
    q, w, t = microbes()
    print(t.round(4).to_string())
    s, nraw = sequencing()
    print(s.groupby(["siteID", "kind", "ice"]).size().unstack(fill_value=0))
    print("raw FASTQ files listed:", nraw)
