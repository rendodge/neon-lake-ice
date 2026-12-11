#!/usr/bin/env python3
"""Download all winter (Dec-Mar) under-ice data for NEON lakes CRAM and LIRO.

Only the files needed for analysis are fetched (30-min sensor averages, field
profile/header tables, gas lab data, sensor positions); 1-min and 5-min files are skipped.
Output: data/winter/<product>/<site>/<YYYY-MM>/...
Token: read from NEON_TOKEN or ~/.neon_token (see neon_download.py).
"""
import json
import os
import urllib.request

from neon_download import api, HEADERS

SITES = ["CRAM", "LIRO"]
WINTER = {"12", "01", "02", "03"}
ICE_SEASON = {"10", "11", "12", "01", "02", "03", "04", "05"}
PRODUCTS = {
    "DP1.20055.001": ["SST_30min", "sensor_positions"],          # moored temperature chain
    "DP1.20261.001": ["uPAR_30min", "sensor_positions"],         # PAR below water surface
    "DP1.20054.001": ["TOSW_30_min", "sensor_positions"],        # littoral surface water temp
    "DP1.20254.001": ["dep_profileData", "dep_profileHeader"],   # DO/temp profiles + ice & snow thickness
    "DP1.20097.001": ["sdg_externalLabData", "sdg_fieldData"],   # dissolved CO2/CH4/N2O
}
# terrestrial tower products at UNDE (UNDERC)
TOWER_SITES = ["UNDE"]
TOWER_PRODUCTS = {
    "DP1.00002.001": ["SAAT_30min", "sensor_positions"],         # single-aspirated air temperature
}
OUT = os.path.join("data", "winter")

# NOAA GHCN-Daily snow depth (NEON's UNDE snow product is images only)
NOAA_STATIONS = {
    "US1WIVL0009": "CRAM",   # LAND O LAKES 11.7 W (CoCoRaHS), ~2 km from Crampton
    "USC00475516": "LIRO",   # MINOCQUA (COOP), ~13 km from Little Rock
}
NOAA_URL = ("https://www.ncei.noaa.gov/access/services/data/v1?dataset=daily-summaries"
            "&stations={st}&dataTypes=SNWD,SNOW,PRCP&startDate=2015-12-01&endDate={end}"
            "&units=metric&includeStationName=true&format=csv")


def fetch(url, dest):
    if os.path.exists(dest):
        return False
    with urllib.request.urlopen(urllib.request.Request(url, headers=HEADERS)) as r, open(dest, "wb") as o:
        o.write(r.read())
    return True


def main():
    n_new = 0
    # lakes: Dec-Mar; UNDE air temperature: Oct-May (covers ice-on and ice-off)
    jobs = ([(p, k, SITES, WINTER) for p, k in PRODUCTS.items()]
            + [(p, k, TOWER_SITES, ICE_SEASON) for p, k in TOWER_PRODUCTS.items()])
    for prod, keep, sites, month_set in jobs:
        info = api(f"/products/{prod}")
        for s in info["siteCodes"]:
            if s["siteCode"] not in sites:
                continue
            months = [m for m in s["availableMonths"] if m[5:] in month_set]
            print(f"{prod} {s['siteCode']}: {len(months)} winter months")
            for m in months:
                files = api(f"/data/{prod}/{s['siteCode']}/{m}?package=basic")["files"]
                d = os.path.join(OUT, prod, s["siteCode"], m)
                os.makedirs(d, exist_ok=True)
                for f in files:
                    if any(k in f["name"] for k in keep):
                        n_new += fetch(f["url"], os.path.join(d, os.path.basename(f["name"])))
    os.makedirs(os.path.join("data", "noaa"), exist_ok=True)
    end = __import__("datetime").date.today().isoformat()
    for st in NOAA_STATIONS:
        dest = os.path.join("data", "noaa", f"{st}.csv")
        if os.path.exists(dest):
            os.remove(dest)  # always refresh: the record grows daily
        fetch(NOAA_URL.format(st=st, end=end), dest)
        print(f"NOAA {st} -> {dest}")
    # long daily max/min temperature record at Minocqua (since 1903) for freeze-thaw history
    dest = os.path.join("data", "noaa", "USC00475516_temp.csv")
    if os.path.exists(dest):
        os.remove(dest)
    fetch("https://www.ncei.noaa.gov/access/services/data/v1?dataset=daily-summaries&stations=USC00475516"
          f"&dataTypes=TMAX,TMIN&startDate=1900-01-01&endDate={end}&units=metric&format=csv", dest)
    print(f"NOAA USC00475516 TMAX/TMIN -> {dest}")
    # NOAA Climate at a Glance: homogenized county (nClimDiv) Dec-Mar means and global/NH Dec-Feb anomalies
    cag = "https://www.ncei.noaa.gov/access/monitoring/climate-at-a-glance"
    os.makedirs(os.path.join("data", "noaa", "regional", "results"), exist_ok=True)
    os.makedirs(os.path.join("data", "noaa", "other_sites"), exist_ok=True)
    yr = int(end[:4])
    for c in ("WI-125", "WI-085", "WI-051", "MI-053"):   # Vilas, Oneida, Iron (WI); Gogebic (MI)
        dest = os.path.join("data", "noaa", "regional", "results", f"county_{c}_DecMar.json")
        if os.path.exists(dest):
            os.remove(dest)
        fetch(f"{cag}/county/time-series/{c}/tavg/4/3/1895-{yr}/data.json", dest)
    for name, path in (("global_land_ocean_DJF", "global/time-series/globe/land_ocean/3/2"),
                       ("global_land_DJF", "global/time-series/globe/land/3/2"),
                       ("nhem_land_DJF", "global/time-series/nhem/land/3/2")):
        dest = os.path.join("data", "noaa", "other_sites", f"{name}.json")
        if os.path.exists(dest):
            os.remove(dest)
        fetch(f"{cag}/{path}/1950-{yr}/data.json", dest)
    print("NOAA Climate at a Glance county + global series updated")

    # NEON algae chemistry (periphyton, seston, phytoplankton), all open-water months, expanded package
    for s in api("/products/DP1.20163.001")["siteCodes"]:
        if s["siteCode"] not in SITES:
            continue
        for m in s["availableMonths"]:
            d = os.path.join("data", "algae", "DP1.20163.001", s["siteCode"], m)
            os.makedirs(d, exist_ok=True)
            for f in api(f"/data/DP1.20163.001/{s['siteCode']}/{m}?package=expanded")["files"]:
                # skip the lab-wide QA tables NEON repeats in every month (~14 MB each, not site data)
                if f["name"].endswith(".csv") and "ExternalLabQA" not in f["name"]:
                    n_new += fetch(f["url"], os.path.join(d, os.path.basename(f["name"])))
    print("NEON algae chemistry DP1.20163.001 updated")

    # NEON surface water chemistry, all months, expanded package (lab-wide summary tables skipped)
    for s in api("/products/DP1.20093.001")["siteCodes"]:
        if s["siteCode"] not in SITES:
            continue
        for m in s["availableMonths"]:
            d = os.path.join("data", "chemistry", "DP1.20093.001", s["siteCode"], m)
            os.makedirs(d, exist_ok=True)
            for f in api(f"/data/DP1.20093.001/{s['siteCode']}/{m}?package=expanded")["files"]:
                if f["name"].endswith(".csv") and "externalLabSummaryData" not in f["name"]:
                    n_new += fetch(f["url"], os.path.join(d, os.path.basename(f["name"])))
    print("NEON surface water chemistry DP1.20093.001 updated")
    # Secchi depth / euphotic depth (DP1.20252.001), all months
    for s in api("/products/DP1.20252.001")["siteCodes"]:
        if s["siteCode"] not in SITES:
            continue
        for m in s["availableMonths"]:
            d = os.path.join("data", "secchi", "DP1.20252.001", s["siteCode"], m)
            os.makedirs(d, exist_ok=True)
            for f in api(f"/data/DP1.20252.001/{s['siteCode']}/{m}?package=basic")["files"]:
                if f["name"].endswith(".csv"):
                    n_new += fetch(f["url"], os.path.join(d, os.path.basename(f["name"])))
    print("NEON Secchi depth DP1.20252.001 updated")
    # lakeshore camera images (DP1.20002.001) come from PhenoCam: run camera_ice.py
    print(f"Done. {n_new} new files in {OUT}")


if __name__ == "__main__":
    main()
