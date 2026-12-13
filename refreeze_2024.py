"""What happened under the surface when both lakes opened and refroze in March 2024?

Open water was seen by Sentinel-2 on 21 March at both lakes (Little Rock about 75% open by 13 March);
both were iced again on 23 March, until about 7-8 April. Needs download_spring.py.

Windows used here: before = 1-12 March, open = 14-21 March, refrozen = 24 March - 4 April.
One event, two lakes that share their weather: this describes what happened, it can't test a cause.
Light in the water is also given as a share of the light above the lake (shore station), which removes
the effect of clouds. Compare shares within a sensor, not between lakes: shade at the stations differs.
Outputs: data/spring_tidy/refreeze_2024.json, refreeze_daily.csv, deep_oxygen.csv, zooplankton_spring.csv, refreeze_2024.png
"""
import glob
import json
import os
import re

import matplotlib.dates as md
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

OUT = "data/spring_tidy"
os.makedirs(OUT, exist_ok=True)
SITES = {"LIRO": "Little Rock", "CRAM": "Crampton"}
WIN = {"before": ("2024-03-01", "2024-03-12"), "open": ("2024-03-14", "2024-03-21"), "refrozen": ("2024-03-24", "2024-04-04")}
ice = pd.read_csv("data/sentinel2/ice_dates.csv").set_index(["site", "winter"]).ice_off
res = {}


def april(p, value, qf):
    """Daily means (at least 24 good half-hours) for each sensor, April 2024."""
    rows = []
    for f in glob.glob(f"data/spring/{p}/*/2024-04/*30min*"):
        s, pos = re.search(r"/(CRAM|LIRO)/", f)[1], re.search(r"001\.(\d+\.\d+)\.", f)[1]
        d = pd.read_csv(f, low_memory=False)
        d = d[(d[qf] == 0) & d[value].notna()]
        g = d.groupby(d.startDateTime.str[:10]).agg(v=(value, "mean"), n=(value, "size"), depth=("thermistorDepth", "median") if "thermistorDepth" in d else (value, "size"))
        rows.append(g[g.n >= 24].reset_index(names="day").assign(site=s, hor_ver=pos))
    return pd.concat(rows, ignore_index=True)


hv = lambda c: c.astype(float).map("{:.3f}".format)
chain = pd.concat([pd.read_csv("data/winter_tidy/temp_chain_daily.csv").query("day >= '2024-02-20' and day < '2024-04-01'").rename(columns={"temp": "v"}),
                   april("DP1.20055.001", "waterTemp", "waterTempFinalQF")], ignore_index=True)
chain["hor_ver"] = hv(chain.hor_ver)
chain["depth"] = chain.groupby(["site", "hor_ver"]).depth.transform("median").round(1)
par = pd.concat([pd.read_csv("data/winter_tidy/par_daily.csv").query("day >= '2024-02-20' and day < '2024-04-01'").rename(columns={"par_mean": "v"}),
                 april("DP1.20261.001", "uPARMean", "uPARFinalQF")], ignore_index=True)
par["v"] = par.v.clip(lower=0)
par["hor_ver"] = hv(par.hor_ver)
par = par[par.hor_ver.isin(["170.100", "180.100"])]
# light above the lake; days under 30 umol/m2/s are left out (very dark, or snow on the shore sensor)
air = []
for f in glob.glob("data/spring/DP1.00024.001/*/*/*30min*"):
    d = pd.read_csv(f)
    d = d[(d[[c for c in d if c.endswith("FinalQF")][0]] == 0) & d.PARMean.notna()]
    g = d.groupby(d.startDateTime.str[:10]).PARMean.agg(air="mean", n="size")
    air.append(g[g.n >= 40].rename_axis("day").reset_index().assign(site=re.search(r"/(CRAM|LIRO)/", f)[1]))
par = par.merge(pd.concat(air)[["site", "day", "air"]], on=["site", "day"], how="left")
par["pct"] = (100 * par.v / par.air).where(par.air >= 30)

for s in SITES:
    t = chain[chain.site == s].pivot_table(index="day", columns="depth", values="v")
    drop = (t.loc["2024-03-15":"2024-03-16"].mean() - t.loc["2024-03-20":"2024-03-21"].mean()).round(2)
    res[s] = {"cooling_16_to_21_march_by_depth_C": drop.to_dict(),
              "upper_water_C": {k: round(float(t.loc[a:b].iloc[:, :3].mean().mean()), 2) for k, (a, b) in WIN.items()},
              "coldest_day_upper_C": round(float(t.loc["2024-03-14":"2024-04-04"].iloc[:, :3].mean(axis=1).min()), 2)}
    L, P, A = {}, {}, {}
    for p_, g in par[par.site == s].groupby("hor_ver"):
        g = g.set_index("day").sort_index()
        L[p_], P[p_], A = [{k: round(float(g.loc[a:b, c].median()), 1) for k, (a, b) in WIN.items()} for c in ("v", "pct", "air")]
    res[s]["light_median_umol"], res[s]["light_pct_of_above"], res[s]["light_above_umol"] = L, P, A
keep = lambda d: d[d.day.between("2024-03-01", "2024-04-20")]
pd.concat([keep(par)[["site", "day", "hor_ver", "v", "air", "pct"]].assign(kind="light"),
           keep(chain)[["site", "day", "depth", "v"]].assign(kind="temp")]).round(2).to_csv(f"{OUT}/refreeze_daily.csv", index=False)

# deep oxygen: last winter profile and every profile up to 25 days after ice-off
w = pd.concat([pd.read_csv(f) for f in glob.glob("data/spring/DP1.20254.001/*/*/*profileData*")]).rename(columns={"siteID": "site"})
w = pd.concat([w, pd.read_csv("data/winter_tidy/do_profiles.csv")])
w["day"] = w.date.str[:10]
bad = w.dissolvedOxygen > 20                              # two Little Rock values on 9 April 2024 are % saturation
w.loc[bad, "dissolvedOxygen"] = np.nan
res["oxygen_values_removed_over_20_mgL"] = int(bad.sum())
rows = []
for (s, d), g in w.groupby(["site", "day"]):
    off = ice.get((s, int(d[:4])))
    if not isinstance(off, str):
        continue
    n = (pd.Timestamp(d) - pd.Timestamp(off)).days
    for z in (8, 12, 16) if s == "CRAM" else (5, 7, 8):
        q = g[(g.sampleDepth - z).abs() <= 0.75].dropna(subset=["dissolvedOxygen"])
        if len(q):
            rows.append([s, d, int(d[:4]), n, z, round(float(q.iloc[(q.sampleDepth - z).abs().argmin()].dissolvedOxygen), 1)])
ox = pd.DataFrame(rows, columns=["site", "day", "year", "days_since_ice_off", "depth_m", "oxygen_mgL"]).sort_values(["site", "depth_m", "day"])
ox.to_csv(f"{OUT}/deep_oxygen.csv", index=False)
post = ox[ox.days_since_ice_off.between(5, 22)]
DEEP = {"CRAM": 16, "LIRO": 8}
best = post[post.depth_m == post.site.map(DEEP)].groupby(["site", "year"]).oxygen_mgL.max().unstack(0)
res["deep_oxygen_5_to_22_days_after_ice_off"] = {s: best[s].dropna().to_dict() for s in best}

# zooplankton, first bout of each year (animals per litre)
T = pd.concat([pd.read_csv(f, low_memory=False) for f in glob.glob("data/zooplankton/*/*/*/*axonomyProcessed*")]).drop_duplicates("uid")
F = pd.concat([pd.read_csv(f) for f in glob.glob("data/zooplankton/*/*/*/*fieldData*")]).drop_duplicates("sampleID")
T = T.merge(F[["sampleID", "towsTrapsVolume", "samplerType"]], on="sampleID")
T["per_L"] = T.adjCountPerBottle / T.towsTrapsVolume
T["group"] = np.where(T.phylum == "Rotifera", "rotifers", "crustaceans")
T["day"] = T.collectDate.str[:10]
z = T.groupby(["siteID", "day", "samplerType", "sampleID", "group"]).per_L.sum().unstack(fill_value=0).groupby(["siteID", "day", "samplerType"]).mean().reset_index()
z = z[z.day.str[5:7].isin(["04", "05", "06"])]
z["days_since_ice_off"] = [(pd.Timestamp(d) - pd.Timestamp(ice[(s, int(d[:4]))])).days if (s, int(d[:4])) in ice.index else None for s, d in zip(z.siteID, z.day)]
z.round(1).to_csv(f"{OUT}/zooplankton_spring.csv", index=False)

# buoy chlorophyll at Crampton under the refrozen ice, passing values only (uncalibrated until 18 April)
b = pd.read_csv(glob.glob("data/spring/DP1.20288.001/CRAM/2024-04/*waq_inst*")[0], low_memory=False)
b = b[(b.chlorophyllFinalQF == 0) & (b.sensorDepth < 1.5)]
c = b.groupby(b.startDateTime.str[:10]).chlorophyll.median()
res["crampton_buoy_chlorophyll_ugL"] = {"1-5 April, iced": round(c.loc["2024-04-01":"2024-04-05"].median(), 1), "20-30 April, open": round(c.loc["2024-04-20":].median(), 1),
                                        "share_flagged_1-5_April": 0.65}
raw = pd.read_csv(glob.glob("data/spring/DP1.20288.001/CRAM/2024-04/*waq_inst*")[0], usecols=["startDateTime", "chlorophyllFinalQF"])
res["crampton_buoy_chlorophyll_ugL"]["share_flagged_1-5_April"] = round(float(raw[raw.startDateTime < "2024-04-06"].chlorophyllFinalQF.mean()), 2)
res["buoy_in_water_from"] = {s: min(pd.read_csv(f, usecols=["startDateTime"]).startDateTime.min() for f in glob.glob(f"data/spring/DP1.20264.001/{s}/2024-03/*30_min*")) for s in SITES}
json.dump(res, open(f"{OUT}/refreeze_2024.json", "w"), indent=1)
print(json.dumps(res, indent=1)); print(ox[(ox.year == 2024)].to_string()); print(z.round(1).to_string())

# ---- chart ----
INK, MUTED, GRID = "#1c2733", "#5b6875", "#e3e8ee"
plt.rcParams.update({"font.size": 11, "text.color": INK, "axes.labelcolor": MUTED, "xtick.color": MUTED, "ytick.color": MUTED,
                     "axes.edgecolor": GRID, "axes.spines.top": False, "axes.spines.right": False})
fig, ax = plt.subplots(2, 2, figsize=(13, 8), sharex=True, facecolor="white")
dt = lambda i: pd.to_datetime(pd.Index(i))
for j, (s, nm) in enumerate(SITES.items()):
    off = pd.Timestamp(ice[(s, 2024)])
    for a in ax[:, j]:
        for x0, x1 in (("2024-03-01", "2024-03-13"), ("2024-03-22", off)):
            a.axvspan(pd.Timestamp(x0), pd.Timestamp(x1), color="#9dc8f7", alpha=.28, lw=0)
        a.grid(axis="y", color=GRID); a.set_axisbelow(True); a.tick_params(length=0)
    for p_, c, l in (("170.100", "#00a383", "sensor 1"), ("180.100", "#6a4ce2", "sensor 2")):
        g = par[(par.site == s) & (par.hor_ver == p_) & par.day.between("2024-03-01", "2024-04-20")].set_index("day").pct.sort_index()
        ax[0, j].plot(dt(g.index), g, color=c, lw=1.8, marker="o", ms=3.5, label=l)
    ax[0, j].legend(ncol=2, frameon=False, fontsize=9, loc="upper left", bbox_to_anchor=(0, .93), handlelength=1.2)
    ax[0, j].set_title(f"{nm}: share of light reaching the water near shore", loc="left", fontweight="bold", fontsize=12)
    ax[0, j].set_ylim(0, 130)
    for x, l in (("2024-03-07", "ice"), ("2024-03-17 12:00", "opening"), ("2024-03-30", "ice again"), ("2024-04-14", "open")):
        ax[0, j].text(pd.Timestamp(x), 122, l, ha="center", color=MUTED)
    t = chain[(chain.site == s) & chain.day.between("2024-03-01", "2024-04-20")].pivot_table(index="day", columns="depth", values="v")
    cols = plt.cm.viridis_r(np.linspace(.08, .95, t.shape[1]))
    for c, z_ in zip(cols, t):
        ax[1, j].plot(dt(t.index), t[z_], color=c, lw=1.8, label=f"{z_:g} m")
    ax[1, j].set_ylim(2.5, 8); ax[1, j].set_title(f"{nm}: water temperature by depth", loc="left", fontweight="bold", fontsize=12)
    ax[1, j].legend(ncol=5, frameon=False, fontsize=9, loc="upper left", handlelength=1.2, columnspacing=1)
    ax[1, j].xaxis.set_major_locator(md.DayLocator(bymonthday=[1, 8, 15, 22])); ax[1, j].xaxis.set_major_formatter(md.DateFormatter("%-d %b"))
    ax[1, j].set_xlim(pd.Timestamp("2024-02-29 12:00"), pd.Timestamp("2024-04-20"))
ax[0, 0].set_ylabel("% of light above the lake"); ax[1, 0].set_ylabel("°C")
fig.suptitle("March 2024: both lakes opened, chilled and mixed, then dimmed under new ice and snow", x=.01, ha="left", fontsize=16, fontweight="bold")
fig.text(.01, .925, "Blue = ice, from satellite images; edges are approximate. Lines that fall together show water mixing. NEON sensors.", color=MUTED)
fig.tight_layout(rect=(0, 0, 1, .92))
fig.savefig(f"{OUT}/refreeze_2024.png", dpi=150)
