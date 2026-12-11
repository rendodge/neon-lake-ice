#!/usr/bin/env python3
"""Tidy the downloaded winter (Dec-Mar) NEON lake data into analysis tables.

Reads data/winter/ (from download_winter.py) and writes data/winter_tidy/*.csv:
  ice_snow.csv        field-visit ice & snow thickness
  do_profiles.csv     field-visit temperature / dissolved-oxygen profiles
  gases.csv           CO2 / CH4 headspace concentrations (mean of replicates; water vs air)
  temp_chain_daily.csv daily mean water temperature by depth (moored chain, QF-passed only)
  par_daily.csv       daily mean & max under-water PAR by littoral sensor (QF-passed only)
  littoral_temp_daily.csv daily mean littoral surface water temperature
  snow_daily.csv      NOAA GHCN-D daily snow depth/snowfall/precipitation near each lake, Nov-May (spikes removed)
  air_temp_daily.csv  UNDE daily mean/min/max air temperature, Oct-May (top of tower, ~26 m, above canopy)
Winter label = year of January (Dec 2023 -> winter 2024).
"""
import glob
import os

import pandas as pd

IN = os.path.join("data", "winter")
OUT = os.path.join("data", "winter_tidy")
os.makedirs(OUT, exist_ok=True)


def read_all(prod, pattern):
    frames = []
    for f in glob.glob(os.path.join(IN, prod, "*", "*", f"*{pattern}*")):
        df = pd.read_csv(f, low_memory=False)
        b = os.path.basename(f).split(".")
        df["site"] = f.split(os.sep)[-3]
        if len(b) > 7 and b[6].isdigit():
            df["hor_ver"] = f"{b[6]}.{b[7]}"
        frames.append(df)
    return pd.concat(frames, ignore_index=True) if frames else pd.DataFrame()


def winter_of(ts):
    return ts.dt.year + (ts.dt.month == 12).astype(int)


def keep_winter(df, col):
    df = df[df[col].dt.month.isin([12, 1, 2, 3])].copy()
    df["winter"] = winter_of(df[col])
    return df


# --- field-visit ice / snow -------------------------------------------------
h = read_all("DP1.20254.001", "dep_profileHeader")
h["date"] = pd.to_datetime(h["date"], utc=True)
h = keep_winter(h, "date")
ice = h[["site", "winter", "date", "iceThickness", "snowThickness", "maxDepth"]].dropna(
    subset=["iceThickness"]).drop_duplicates()
# LIRO 2024-01 snowThickness = 6.50 m is physically implausible (likely cm entered as m)
ice.loc[ice["snowThickness"] > 2, "snowThickness"] = pd.NA
ice.sort_values(["site", "date"]).to_csv(os.path.join(OUT, "ice_snow.csv"), index=False)

# --- DO / temperature profiles ---------------------------------------------
p = read_all("DP1.20254.001", "dep_profileData")
p["date"] = pd.to_datetime(p["date"], utc=True)
p = keep_winter(p, "date")
p[["site", "winter", "date", "sampleDepth", "waterTemp", "dissolvedOxygen",
   "dissolvedOxygenSaturation", "specificConductance"]].drop_duplicates().sort_values(
    ["site", "date", "sampleDepth"]).to_csv(os.path.join(OUT, "do_profiles.csv"), index=False)

# --- dissolved gases ---------------------------------------------------------
g = read_all("DP1.20097.001", "sdg_externalLabData")
g["date"] = pd.to_datetime(g["collectDate"], utc=True)
g = keep_winter(g, "date")
g["kind"] = g["sampleID"].str.contains(".WAT", regex=False).map({True: "water", False: "air"})
g["day"] = g["date"].dt.strftime("%Y-%m-%d")
gas = (g.groupby(["site", "winter", "day", "kind"])[["concentrationCH4", "concentrationCO2"]]
       .mean().round(2).reset_index())
gas.to_csv(os.path.join(OUT, "gases.csv"), index=False)

# --- moored temperature chain ------------------------------------------------
t = read_all("DP1.20055.001", "SST_30min")
t = t[(t["waterTempFinalQF"] == 0) & t["waterTemp"].notna() & t["thermistorDepth"].notna()]
t["time"] = pd.to_datetime(t["startDateTime"], utc=True)
t = keep_winter(t, "time")
t["day"] = t["time"].dt.strftime("%Y-%m-%d")
td = (t.groupby(["site", "winter", "day", "hor_ver"])
      .agg(depth=("thermistorDepth", "mean"), temp=("waterTemp", "mean"), n=("waterTemp", "size"))
      .reset_index())
td = td[td["n"] >= 24]  # at least half a day of 30-min readings
td["depth"] = td["depth"].round(2)
td["temp"] = td["temp"].round(3)
td.drop(columns="n").to_csv(os.path.join(OUT, "temp_chain_daily.csv"), index=False)

# --- under-water PAR (littoral sensors) -------------------------------------
par = read_all("DP1.20261.001", "uPAR_30min")
par = par[(par["uPARFinalQF"] == 0) & par["uPARMean"].notna()]
par["time"] = pd.to_datetime(par["startDateTime"], utc=True)
par = keep_winter(par, "time")
par["uPARMean"] = par["uPARMean"].clip(lower=0)
par["day"] = par["time"].dt.strftime("%Y-%m-%d")
pdaily = (par.groupby(["site", "winter", "day", "hor_ver"])
          .agg(par_mean=("uPARMean", "mean"), par_max=("uPARMean", "max"), n=("uPARMean", "size"))
          .reset_index())
pdaily = pdaily[pdaily["n"] >= 24].drop(columns="n").round(2)
pdaily.to_csv(os.path.join(OUT, "par_daily.csv"), index=False)

# --- littoral surface temperature -------------------------------------------
lt = read_all("DP1.20054.001", "TOSW_30_min")
lt = lt[(lt["sWatTempFinalQF"] == 0) & lt["surfacewaterTempMean"].notna()]
lt["time"] = pd.to_datetime(lt["startDateTime"], utc=True)
lt = keep_winter(lt, "time")
lt["day"] = lt["time"].dt.strftime("%Y-%m-%d")
ltd = (lt.groupby(["site", "winter", "day", "hor_ver"])["surfacewaterTempMean"].mean()
       .round(3).reset_index(name="temp"))
ltd.to_csv(os.path.join(OUT, "littoral_temp_daily.csv"), index=False)

# --- UNDE air temperature (top tower level, VER 050) -------------------------
a = read_all("DP1.00002.001", "SAAT_30min")
a = a[(a["hor_ver"] == "000.050") & (a["finalQF"] == 0) & a["tempSingleMean"].notna()]
a["time"] = pd.to_datetime(a["startDateTime"], utc=True).dt.tz_convert("America/Chicago")
a["day"] = a["time"].dt.strftime("%Y-%m-%d")
a["local"] = a["time"].dt.tz_localize(None)
# Oct-May, labelled by the January year (Oct 2023 - May 2024 = winter 2024)
a = a[a["local"].dt.month.isin([10, 11, 12, 1, 2, 3, 4, 5])].copy()
a["winter"] = a["local"].dt.year + (a["local"].dt.month >= 10).astype(int)
ad = (a.groupby(["winter", "day"])
      .agg(mean=("tempSingleMean", "mean"), min=("tempSingleMinimum", "min"),
           max=("tempSingleMaximum", "max"), n=("tempSingleMean", "size")).reset_index())
ad = ad[ad["n"] >= 36].drop(columns="n").round(2)   # >= 75% of 30-min periods
ad.to_csv(os.path.join(OUT, "air_temp_daily.csv"), index=False)

# --- NOAA snow depth ----------------------------------------------------------
NOAA = {"US1WIVL0009": "CRAM", "USC00475516": "LIRO"}
snow = []
for st, lake in NOAA.items():
    f = os.path.join("data", "noaa", f"{st}.csv")
    if not os.path.exists(f):
        continue
    n = pd.read_csv(f)
    n["DATE"] = pd.to_datetime(n["DATE"])
    n = n.sort_values("DATE").set_index("DATE")
    sd = n["SNWD"].astype(float)
    # drop one-day spikes (e.g. 1778 mm between two 178 mm days = typo)
    med = sd.rolling("7D", center=True, min_periods=3).median()
    sd[(sd > 2.5 * med.clip(lower=50)) & ((sd - med) > 300)] = float("nan")
    out = pd.DataFrame({"lake": lake, "station": st, "station_name": n["NAME"],
                        "snow_depth_cm": (sd / 10).round(1),
                        "snowfall_cm": (n["SNOW"] / 10).round(1) if "SNOW" in n else None,
                        "precip_mm": n["PRCP"].round(1) if "PRCP" in n else None}).reset_index()
    # Nov-May: covers freeze-up and ice-off; labelled by January year (Nov 2023 -> winter 2024)
    out = out[out["DATE"].dt.month.isin([11, 12, 1, 2, 3, 4, 5])].copy()
    out["winter"] = out["DATE"].dt.year + (out["DATE"].dt.month >= 10).astype(int)
    out["day"] = out["DATE"].dt.strftime("%Y-%m-%d")
    snow.append(out.drop(columns="DATE"))
if snow:
    pd.concat(snow).to_csv(os.path.join(OUT, "snow_daily.csv"), index=False)

for name in sorted(os.listdir(OUT)):
    print(f"{name:28s} {sum(1 for _ in open(os.path.join(OUT, name))) - 1:7d} rows")
