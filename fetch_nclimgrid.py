#!/usr/bin/env python3
"""Download NOAA nClimGrid-Daily county averages (Dec-Mar) for Vilas County and neighbours.

nClimGrid-Daily (Durre et al. 2022) grids GHCN-Daily station data on a ~5 km grid. The
"scaled" version is adjusted so each month's mean matches the homogenized monthly nClimGrid
product (corrected for station moves, observation-time changes, etc.). NOAA publishes county
area-averages as monthly parquet files in the public AWS bucket noaa-nclimgrid-daily-pds
(EpiNOAA v1.0.0), which is what this script reads; only the counties below are kept.

Run with the project venv:  .venv/bin/python fetch_nclimgrid.py
Output: data/noaa/nclimgrid_daily_counties.csv  (fips, county, date, tmax, tmin, tavg, prcp; °C, mm)
"""
import datetime as dt
import io
import os
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor

import pandas as pd

COUNTIES = {"55125": "Vilas, WI", "55085": "Oneida, WI", "55051": "Iron, WI", "26053": "Gogebic, MI"}
BASE = "https://noaa-nclimgrid-daily-pds.s3.amazonaws.com/EpiNOAA/v1-0-0/parquet/cty"
OUT = os.path.join("data", "noaa", "nclimgrid_daily_counties.csv")


def month_list():
    today = dt.date.today()
    for y in range(1950, today.year + 1):
        for m in (12, 1, 2, 3):
            if (y, m) >= (1950, 12) and dt.date(y, m, 1) < today.replace(day=1):
                yield y, m


def fetch(ym):
    y, m = ym
    for status in ("scaled", "prelim"):
        url = f"{BASE}/YEAR={y}/STATUS={status}/{y}{m:02d}.parquet"
        try:
            raw = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "nclimgrid-script/1.0"}), timeout=120).read()
        except urllib.error.HTTPError:
            continue
        df = pd.read_parquet(io.BytesIO(raw))
        df = df[df["fips"].isin(COUNTIES)].copy()
        for c in ("tmax", "tmin", "tavg", "prcp"):                      # -999.99 = missing in NOAA files
            df.loc[df[c] <= -999, c] = float("nan")
        df["status"] = status
        return df
    return None


def main():
    have = pd.read_csv(OUT, dtype={"fips": str}) if os.path.exists(OUT) else pd.DataFrame(columns=["date", "status"])
    done = set(have.loc[have["status"] == "scaled", "date"].astype(str).str[:7])
    todo = [ym for ym in month_list() if f"{ym[0]}-{ym[1]:02d}" not in done]
    print(f"{len(todo)} months to fetch")
    with ThreadPoolExecutor(8) as ex:
        parts = [p for p in ex.map(fetch, todo) if p is not None]
    new = pd.concat(parts, ignore_index=True) if parts else pd.DataFrame()
    if len(new):
        new["date"] = pd.to_datetime(new["date"]).dt.strftime("%Y-%m-%d")
        new["county"] = new["fips"].map(COUNTIES)
        new = new[["fips", "county", "date", "tmax", "tmin", "tavg", "prcp", "status"]]
    allc = pd.concat([have[have["date"].astype(str).str[:7].isin(done)], new], ignore_index=True)
    allc = allc.drop_duplicates(["fips", "date"], keep="last").sort_values(["fips", "date"])
    allc.to_csv(OUT, index=False)
    print(f"saved {len(allc)} county-days to {OUT}; statuses: {allc['status'].value_counts().to_dict()}")


if __name__ == "__main__":
    main()
