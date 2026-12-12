#!/usr/bin/env python3
"""Match NEON phytoplankton names to the GBIF Backbone Taxonomy and the Catalogue of Life (see backbone_match.py).

Full names with authors are sent. NEON's algal classes are outdated, so they are not sent as hints; when a name fails (often a
genus shared with an animal, such as Nitzschia) it is retried with the modern kingdom of its group. use_name takes the Catalogue
of Life answer first: the 2023 GBIF backbone moves many diatoms back to their original genus (Achnanthidium minutissimum ->
Achnanthes minutissima), which is not current usage.
Out: data/phytoplankton_tidy/backbone_names.csv
Run: .venv/bin/python phytoplankton_backbone.py   (after phytoplankton_composition.py)
"""
import json
import os
import re
import time
import urllib.parse
import urllib.request

import pandas as pd

from backbone_match import LISTS
from phytoplankton_composition import OUT, load

CACHE = os.path.join(OUT, "backbone_cache.json")
KINGDOM = {"Green algae": ["Plantae"], "Cyanobacteria": ["Bacteria", "Bacillati"], "Euglenoids and other": ["Protozoa"]}


def ask(cache, **p):
    q = urllib.parse.urlencode(p)
    if q not in cache:
        cache[q] = json.load(urllib.request.urlopen("https://api.gbif.org/v2/species/match?" + q, timeout=60))
        time.sleep(.04)
    return cache[q]


def main():
    cache = json.load(open(CACHE)) if os.path.exists(CACHE) else {}
    T = load()
    T["name"] = T.scientificName.str.replace(r"\s+spp?\.?(\s.*)?$", "", regex=True).str.strip()
    K = T[T.algalAnalysisMethod.isin(["soft algae", "diatom slide"])].groupby("name").agg(samples=("sid", "nunique"), labs=("lab", lambda x: "/".join(sorted(set(x)))), group=("group", "first"), neon_genus=("genus", "first")).reset_index()
    rows = []
    for r in K.to_dict("records"):
        one = " " not in r["name"]
        for k, key in LISTS.items():
            z = ask(cache, scientificName=r["name"], checklistKey=key)
            if z["diagnostics"]["matchType"] not in ("EXACT", "VARIANT") and one and r["name"] == r["neon_genus"]:
                for kd in KINGDOM.get(r["group"], ["Chromista"]):
                    z2 = ask(cache, scientificName=r["name"], checklistKey=key, kingdom=kd, taxonRank="GENUS")
                    if z2["diagnostics"]["matchType"] in ("EXACT", "VARIANT"):
                        z = z2
            u = z.get("usage") or {}
            a, c = z.get("acceptedUsage") or u, {x["rank"].lower(): x["name"] for x in z.get("classification", [])}
            r |= {f"{k}_match": z["diagnostics"]["matchType"], f"{k}_status": u.get("status"), f"{k}_accepted": a.get("canonicalName"), f"{k}_genus": c.get("genus"), f"{k}_phylum": c.get("phylum"), f"{k}_kingdom": c.get("kingdom")}
        r["use_name"], r["use_genus"], r["use_from"] = r["name"], r["neon_genus"], "NEON"
        for k in ("gbif", "col"):
            if r[f"{k}_match"] in ("EXACT", "VARIANT"):
                r["use_name"], r["use_genus"], r["use_from"] = r[f"{k}_accepted"], r[f"{k}_genus"], k
        rows.append(r)
    json.dump(cache, open(CACHE, "w"))
    B = pd.DataFrame(rows)
    B.to_csv(os.path.join(OUT, "backbone_names.csv"), index=False)
    for k in LISTS:
        print(k, len(B), B[f"{k}_match"].value_counts().to_dict(), B[f"{k}_status"].value_counts().to_dict())
    print(B[(B.use_from == "NEON")].sort_values("samples", ascending=False)[["name", "samples", "labs", "group"]].head(20).to_string())


if __name__ == "__main__":
    main()
