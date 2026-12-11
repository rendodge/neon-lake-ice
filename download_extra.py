#!/usr/bin/env python3
"""Download NEON riparian, groundwater-isotope and surface-water microbe products for CRAM and LIRO.

Products (expanded package where offered, else basic; all months):
  DP1.20275.001 Riparian composition and structure
  DP1.20276.001 Stable isotopes in groundwater
  DP1.20206.001 Stable isotopes in surface water (lake water, to compare with groundwater)
  DP1.20278.001 Surface water microbe group abundances (qPCR)
  DP1.20281.001 Surface water microbe metagenome sequences (sample + sequencing metadata only)
  DP1.20282.001 Surface water microbe marker gene sequences (sample + sequencing metadata only)
Benthic microbe products (DP1.20277/20279/20280) have no data at CRAM or LIRO (stream sites only).
Raw FASTQ files are not downloaded: NEON serves them as external links listed in the metadata.
"""
import os, sys, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from neon_download import api, HEADERS

PRODUCTS = ["DP1.20275.001", "DP1.20276.001", "DP1.20206.001", "DP1.20278.001", "DP1.20281.001", "DP1.20282.001"]
SITES = ["CRAM", "LIRO"]
OUT = "data/extra"
# lab-wide QA/summary tables repeated in every month, not site data
SKIP = ("externalLabSummary", "ExternalLabQA", "QA", "labSummary", "perSampleQA", "batchResults")

def main():
    for p in PRODUCTS:
        info = api(f"/products/{p}")
        for s in info["siteCodes"] or []:
            if s["siteCode"] not in SITES:
                continue
            for m in s["availableMonths"]:
                outdir = os.path.join(OUT, p, s["siteCode"], m)
                if os.path.isdir(outdir) and os.listdir(outdir):
                    continue
                try:
                    d = api(f"/data/{p}/{s['siteCode']}/{m}?package=expanded")
                except Exception:  # product has no expanded package
                    d = api(f"/data/{p}/{s['siteCode']}/{m}?package=basic")
                os.makedirs(outdir, exist_ok=True)
                for f in d["files"]:
                    n = os.path.basename(f["name"])
                    if any(k in n for k in SKIP) or n.endswith((".zip", ".fastq", ".gz")):
                        continue
                    with urllib.request.urlopen(urllib.request.Request(f["url"], headers=HEADERS)) as r, open(os.path.join(outdir, n), "wb") as o:
                        o.write(r.read())
                print(p, s["siteCode"], m, flush=True)

if __name__ == "__main__":
    main()
