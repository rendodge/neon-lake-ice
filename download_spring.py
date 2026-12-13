#!/usr/bin/env python3
"""Download the NEON data used for the March 2024 opening and refreeze (refreeze_2024.py).

  DP1.20219.001 zooplankton, all bouts                      -> data/zooplankton/
  DP1.20254.001 depth profiles, April-June                  -> data/spring/
  DP1.20288.001 buoy water quality, April-May               -> data/spring/  (about 25 MB)
  DP1.20264.001 buoy temperature, March 2024                -> data/spring/
  DP1.20055.001 temperature chain, April 2024 (30-minute)   -> data/spring/
  DP1.20261.001 underwater light, April 2024 (30-minute)    -> data/spring/
  DP1.00024.001 light above the lake (shore), Feb-Apr 2024  -> data/spring/
Run: .venv/bin/python download_spring.py
"""
import os
import urllib.request

from neon_download import HEADERS, api

WANT = {
    "DP1.20219.001": ("data/zooplankton", "expanded", lambda m: True, ""),
    "DP1.20254.001": ("data/spring", "basic", lambda m: m[5:] in ("04", "05", "06"), ""),
    "DP1.20288.001": ("data/spring", "basic", lambda m: m[5:] in ("04", "05"), ""),
    "DP1.20264.001": ("data/spring", "basic", lambda m: m == "2024-03", "30"),
    "DP1.20055.001": ("data/spring", "basic", lambda m: m == "2024-04", "30"),
    "DP1.20261.001": ("data/spring", "basic", lambda m: m == "2024-04", "30"),
    "DP1.00024.001": ("data/spring", "basic", lambda m: m in ("2024-02", "2024-03", "2024-04"), "30"),
}
SKIP = ("validation", "categorical", "variables")

for p, (out, package, keep, interval) in WANT.items():
    for s in api(f"/products/{p}")["siteCodes"]:
        if s["siteCode"] not in ("CRAM", "LIRO"):
            continue
        for m in filter(keep, s["availableMonths"]):
            folder = os.path.join(out, p, s["siteCode"], m)
            os.makedirs(folder, exist_ok=True)
            for f in api(f"/data/{p}/{s['siteCode']}/{m}?package={package}")["files"]:
                n = f["name"]
                if not n.endswith(".csv") or any(k in n for k in SKIP):
                    continue
                if interval and "sensor_positions" not in n and interval not in n.split(f".{m}")[0].split(".")[-1] + n.split(".")[-5]:
                    continue
                path = os.path.join(folder, n)
                if not os.path.exists(path):
                    with urllib.request.urlopen(urllib.request.Request(f["url"], headers=HEADERS), timeout=300) as a, open(path, "wb") as b:
                        b.write(a.read())
        print(p, s["siteCode"], "done", flush=True)
