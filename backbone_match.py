#!/usr/bin/env python3
"""Match NEON macroinvertebrate names (microscope and DNA) to the GBIF Backbone Taxonomy and the Catalogue of Life.

The GBIF backbone (doi:10.15468/39omei) was last rebuilt 2023-08-28; the Catalogue of Life release served by the same
matching service is newer, so names are matched to both. NEON's class/order/family are sent as hints to avoid homonyms.
' sp.' and ' gr.' are stripped; 'A/B' names are matched one part at a time. Neither list is proof an identification is right:
they only say whether the name is valid and where it belongs. Species also get counts of GBIF records in North America and
Wisconsin; those can include NEON's own specimens, so they test DNA names better than microscope names. Responses are cached in data/inverts_tidy/backbone_cache.json.
Out: data/inverts_tidy/backbone_names.csv
Run: .venv/bin/python backbone_match.py     (after invert_taxonomy.py)
"""
import json
import os
import re
import time
import urllib.parse
import urllib.request

import pandas as pd

from invert_taxonomy import MACRO, MICROCRUST, OUT, cat

LISTS = {"gbif": "d7dddbf4-2cf0-4f39-9b2a-bb099caae36c", "col": "7ddf754f-d193-4cc9-b351-99906754a03b"}
CACHE = os.path.join(OUT, "backbone_cache.json")
UP = ["phylum", "class", "order", "family"]


def match(cache, checklist, name, hints, rank):
    p = {"scientificName": name, "kingdom": "Animalia", "checklistKey": LISTS[checklist], **{k: v for k, v in hints.items() if isinstance(v, str)}}
    if rank:
        p["taxonRank"] = rank
    q = urllib.parse.urlencode(p)
    if q not in cache:
        for i in range(4):
            try:
                cache[q] = json.load(urllib.request.urlopen("https://api.gbif.org/v2/species/match?" + q, timeout=60))
                break
            except OSError:
                if i == 3:
                    raise
                time.sleep(3 * (i + 1))
        time.sleep(.05)
    r = cache[q]
    u, a = r.get("usage") or {}, r.get("acceptedUsage") or {}
    c = {x["rank"].lower(): x["name"] for x in r.get("classification", [])}
    return {"match": r["diagnostics"]["matchType"], "matched": u.get("canonicalName"), "status": u.get("status"), "accepted": (a or u).get("canonicalName"), "rank": (a or u).get("rank"),
            "key": (a or u).get("key"), **{k: c.get(k) for k in UP + ["genus"]}}


def records(cache, key, **where):
    q = urllib.parse.urlencode({"taxonKey": key, "limit": 0, **where})
    if q not in cache:
        cache[q] = json.load(urllib.request.urlopen("https://api.gbif.org/v1/occurrence/search?" + q, timeout=60))["count"]
        time.sleep(.05)
    return cache[q]


def parts(name):
    """'Nais communis/variabilis' -> two species; 'Bezzia/Palpomyia sp.' -> two genera; 'X (Y) sp.' -> X."""
    n = re.sub(r"\s*\([^)]*\)", "", name)
    n = re.sub(r"\s+(spp?|gr|nr|cf)\.?(?=\s|$)", "", n).strip()
    w = n.split(" ")
    if "/" in w[0]:
        return w[0].split("/")
    if len(w) > 1 and "/" in w[1]:
        return [f"{w[0]} {s}" for s in w[1].split("/")]
    return [" ".join(w[:2])]


def names():
    T = cat("DP1.20120.001", "inv_taxonomyProcessed")
    T = T[T.targetTaxaPresent == "Y"]
    T["n"] = T.estimatedTotalCount.fillna(T.individualCount)
    g = T.groupby("scientificName").agg(amount=("n", "sum"), samples=("sampleID", "nunique"), neon_rank=("taxonRank", "first"), **{k: (k, "first") for k in UP}, labs=("laboratoryName", lambda x: "/".join(sorted({s.split()[0] for s in x})))).reset_index()
    g["source"] = "microscope"
    D = cat("DP1.20126.001", "inv_metabarcodeTaxonomy")
    D = D[D.phylum.isin(MACRO) & ~D["class"].isin(MICROCRUST) & D.genus.notna()]
    ep = D.specificEpithet.fillna("").str.split(" ").str[-1]
    D["q"] = pd.to_numeric(D.percentSequenceMatch, errors="coerce")
    D["q"] = D.q.where(D.laboratoryName.str.startswith("Jonah"), 100 * D.q)
    D["scientificName"] = D.genus.where(~ep.str.fullmatch(r"[a-z-]{3,}"), D.genus + " " + ep)
    d = D.groupby("scientificName").agg(best_match_pct=("q", "max"), amount=("individualCount", "sum"), samples=("dnaSampleID", "nunique"), **{k: (k, "first") for k in UP}, labs=("laboratoryName", lambda x: "/".join(sorted({s.split()[0] for s in x})))).reset_index()
    d["source"], d["neon_rank"] = "dna", d.scientificName.str.contains(" ").map({True: "species", False: "genus"})
    return pd.concat([g, d], ignore_index=True)


def main():
    cache = json.load(open(CACHE)) if os.path.exists(CACHE) else {}
    rows = []
    for r in names().to_dict("records"):
        for p in parts(r["scientificName"]):
            rank = "SPECIES" if " " in p else {"speciesGroup": "GENUS", "subgenus": "GENUS", "species": "GENUS"}.get(r["neon_rank"], str(r["neon_rank"]).upper())
            hints = {k: r[k] for k in UP if not (isinstance(r[k], str) and r[k] == p)}
            o = {**r, "part": p}
            for k in LISTS:
                m = match(cache, k, p, hints, rank)
                if m["match"] == "HIGHERRANK":  # an outdated family or order in the hints can block a match: retry with phylum only
                    m2 = match(cache, k, p, {"phylum": r["phylum"]} if p != r["phylum"] else {}, rank)
                    m = m2 if m2["match"] in ("EXACT", "VARIANT") else m
                o |= {f"{k}_{a}": b for a, b in m.items()}
            # the two lists can 'match' a group to the wrong rank (Oribatida -> family Oribatidae), so only same-rank answers are used
            o["use_name"], o["use_from"] = p, "NEON"
            for k in LISTS:
                if o[f"{k}_match"] in ("EXACT", "VARIANT") and o[f"{k}_rank"] == rank and o["use_from"] == "NEON":
                    o["use_name"], o["use_from"] = o[f"{k}_accepted"], k
            if rank == "SPECIES" and o["gbif_rank"] == "SPECIES":
                o["gbif_records_north_america"] = records(cache, o["gbif_key"], continent="NORTH_AMERICA")
                o["gbif_records_wisconsin"] = records(cache, o["gbif_key"], stateProvince="Wisconsin")
            rows.append(o)
    json.dump(cache, open(CACHE, "w"))
    X = pd.DataFrame(rows)
    X.to_csv(os.path.join(OUT, "backbone_names.csv"), index=False)
    print(len(X), "name parts")
    for k in LISTS:
        print(k, X.groupby(["source", f"{k}_match"]).size().to_dict(), X.groupby(["source", f"{k}_status"]).size().to_dict())


if __name__ == "__main__":
    main()
