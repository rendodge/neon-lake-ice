#!/usr/bin/env python3
"""Download NEON surface water bacteria and archaea identifications (DP1.20141.002, 16S) for CRAM and LIRO into data/microbes/.

Keeps the per-sample 16S taxon tables and sample metadata; skips fungi (ITS) tables and EML.
Run: .venv/bin/python download_microbes.py
"""
import os
import urllib.request

from neon_download import HEADERS, api

P, OUT = "DP1.20141.002", os.path.join("data", "microbes")


def main():
    d = api(f"/products/{P}")
    for s in d.get("data", d)["siteCodes"]:
        if s["siteCode"] not in ("CRAM", "LIRO"):
            continue
        for m in s["availableMonths"]:
            r = api(f"/data/{P}/{s['siteCode']}/{m}?package=expanded")
            r = r.get("data", r)
            out = os.path.join(OUT, s["siteCode"], m)
            os.makedirs(out, exist_ok=True)
            n = 0
            for f in r["files"]:
                if "_16S" not in f["name"] and "LabSummary" not in f["name"]:
                    continue
                p = os.path.join(out, f["name"])
                if not os.path.exists(p):
                    with urllib.request.urlopen(urllib.request.Request(f["url"], headers=HEADERS), timeout=300) as a, open(p, "wb") as b:
                        b.write(a.read())
                n += "_16S_map" in f["name"]
            print(s["siteCode"], m, r.get("release"), n, "sample tables", flush=True)


if __name__ == "__main__":
    main()
