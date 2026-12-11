#!/usr/bin/env python3
"""Download NEON data products via the public NEON Data API (v0).

API docs: https://data.neonscience.org/data-api/
  GET /api/v0/products                       -> catalog of all data products
  GET /api/v0/products/{productCode}         -> product details + site/month availability
  GET /api/v0/data/{productCode}/{site}/{YYYY-MM} -> file list with download URLs

Usage:
  python3 neon_download.py list                          # list all products
  python3 neon_download.py info DP1.00002.001            # sites & months available
  python3 neon_download.py get DP1.00002.001 HARV 2026-10 [--pkg basic|expanded] [--out data]

Optional: set NEON_TOKEN env var (free from your NEON account) for higher rate limits.
"""
import argparse
import json
import os
import sys
import urllib.error
import urllib.request

BASE = "https://data.neonscience.org/api/v0"
HEADERS = {"User-Agent": "neon-download-script/1.0"}  # default Python UA gets 403


def api(path):
    req = urllib.request.Request(BASE + path, headers=HEADERS)
    token = os.environ.get("NEON_TOKEN")
    token_file = os.path.expanduser("~/.neon_token")
    if not token and os.path.exists(token_file):
        token = open(token_file).read().strip()
    if token:
        req.add_header("X-API-Token", token)
    try:
        with urllib.request.urlopen(req) as r:
            return json.load(r)["data"]
    except urllib.error.HTTPError as e:
        if e.code == 403:
            sys.exit("403 Access Denied: NEON needs a valid API token for data downloads.\n"
                     "Get one at https://data.neonscience.org/myaccount, then either\n"
                     "  export NEON_TOKEN=<your token>   or save it in ~/.neon_token")
        raise


def cmd_list(_):
    for p in api("/products"):
        print(f"{p['productCode']}\t{p['productName']}")


def cmd_info(a):
    p = api(f"/products/{a.product}")
    print(p["productName"])
    print(p["productDescription"][:300], "...\n")
    for s in p["siteCodes"] or []:
        m = s["availableMonths"]
        print(f"{s['siteCode']}\t{len(m)} months\t{m[0]} .. {m[-1]}")


def cmd_get(a):
    d = api(f"/data/{a.product}/{a.site}/{a.month}?package={a.pkg}")
    outdir = os.path.join(a.out, a.product, a.site, a.month)
    os.makedirs(outdir, exist_ok=True)
    files = d["files"]
    for f in files:
        dest = os.path.join(outdir, os.path.basename(f["name"]))
        print(f"  {f['name']} ({int(f['size']) / 1024:.0f} KB)")
        with urllib.request.urlopen(urllib.request.Request(f["url"], headers=HEADERS)) as r, open(dest, "wb") as o:
            o.write(r.read())
    print(f"Downloaded {len(files)} files to {outdir}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("list").set_defaults(fn=cmd_list)
    i = sub.add_parser("info")
    i.add_argument("product")
    i.set_defaults(fn=cmd_info)
    g = sub.add_parser("get")
    g.add_argument("product")
    g.add_argument("site")
    g.add_argument("month", help="YYYY-MM")
    g.add_argument("--pkg", default="basic", choices=["basic", "expanded"])
    g.add_argument("--out", default="data")
    g.set_defaults(fn=cmd_get)
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    sys.exit(main())
