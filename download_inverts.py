#!/usr/bin/env python3
"""Download NEON macroinvertebrate data for CRAM and LIRO (all months) into data/inverts/.

  DP1.20120.001 Macroinvertebrate collection (field data, per-sample lab data, raw and processed taxonomy)
  DP1.20126.001 Macroinvertebrate metabarcoding (COI DNA taxonomy of separate field samples)
Keeps data tables plus one copy of the readme, variables and codes files per product; skips EML and sequence files.
Run: .venv/bin/python download_inverts.py
"""
import os
import urllib.request

from neon_download import HEADERS, api

OUT = os.path.join("data", "inverts")


def fetch(products, OUT):
    for p in products:
        d = api(f"/products/{p}")
        for s in d.get("data", d)["siteCodes"]:
            if s["siteCode"] not in ("CRAM", "LIRO"):
                continue
            for m in s["availableMonths"]:
                out = os.path.join(OUT, p, s["siteCode"], m)
                if os.path.isdir(out) and os.listdir(out):
                    continue
                try:
                    r = api(f"/data/{p}/{s['siteCode']}/{m}?package=expanded")
                except Exception:
                    r = api(f"/data/{p}/{s['siteCode']}/{m}?package=basic")
                os.makedirs(out, exist_ok=True)
                for f in r["files"]:
                    n = f["name"]
                    doc = [k for k in ("readme", "variables", "categoricalCodes", "validation") if f".{k}." in n]
                    if doc:
                        dest = os.path.join(OUT, p, f"{doc[0]}{os.path.splitext(n)[1]}")
                        if os.path.exists(dest):
                            continue
                    elif n.endswith(".csv"):
                        dest = os.path.join(out, n)
                    else:
                        continue
                    with urllib.request.urlopen(urllib.request.Request(f["url"], headers=HEADERS), timeout=300) as a, open(dest, "wb") as b:
                        b.write(a.read())
                print(p, s["siteCode"], m, r.get("release"), flush=True)


if __name__ == "__main__":
    fetch(("DP1.20120.001", "DP1.20126.001"), OUT)
