"""Microbes in NTL-LTER lakes: through winter, across lakes, and in the nitrogen cycle.

Inputs
  data/knb-lter-ntl.46.5  bacterial growth, 4 lakes, 2000-2002 (EDI, sign-in needed)
  data/knb-lter-ntl.76.4  bacterial fingerprints (ARISA matched to clones), 2000-2007
  data/knb-lter-ntl.81.4  water chemistry for the same 30-lake survey, 2002
  data/ntl_microbes/limony.rda, key.rda  Lake Mendota 16S series, 2000-2019
      (downloaded here if missing; Rohwer & McMahon, "limony", GPL-3)

Cautions
  - 16S values are % of reads: presence, not activity.
  - ARISA separates bacteria by DNA fragment length. One length can be shared by
    unrelated bacteria, so it describes whole communities, not named species. The
    file only lists fragments that match a known clone.
  - Season labels come with the Mendota data set, checked against the Wisconsin State Climatology
    Office ice record (data/ntl/madison_ice_periods.csv). One "ice-on" day, 28 Feb 2002, was open water:
    the lake froze 2-12 January, opened, and refroze 4-15 March. It is labelled "midwinter open" here
    and left out of both groups.

Outputs: data/ntl_microbes/mendota_nitrifiers.csv, ntl_microbes_tests.json, ntl_microbes.png
"""
import json
import urllib.request
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import pyreadr
import rdata
from scipy.spatial.distance import pdist, squareform
from scipy.stats import mannwhitneyu, spearmanr, wilcoxon

D = Path("data/ntl_microbes")
SEASONS = ["ice-on", "spring", "clearwater", "early summer", "late summer", "fall"]
out = {}

# ---- 1. Lake Mendota: nitrifiers by season ----
for f in ("limony", "key"):
    if not (D / f"{f}.rda").exists():
        urllib.request.urlretrieve(f"https://raw.githubusercontent.com/rrohwer/limony/main/data/{f}.rda", D / f"{f}.rda")
key = pyreadr.read_r(D / "key.rda")["key"]
lim = rdata.read_rda(D / "limony.rda")["limony"]
av = lim["av"]["seqID"]                                  # sequences x samples, % of reads
assert list(av.coords[av.dims[1]].values) == list(key["in.R.colnames"])
genus = np.asarray(lim["names"]["seqID"]).reshape(av.shape[0], 8, order="F")[:, 5].astype(str)
X = np.asarray(av)
m = pd.DataFrame({
    "date": pd.to_datetime(dict(year=key.Year, month=key.Month, day=key.Day)), "year": key.Year.astype(int),
    "season": key.Season.astype(str), "days_since_ice_on": key["Days.Since.Ice.On"],
    "nitrosospira_pct": X[genus == "Nitrosospira"].sum(0), "nitrotoga_pct": X[genus == "Candidatus_Nitrotoga"].sum(0)})
m = m.groupby("date", as_index=False).agg({"year": "first", "season": "first", "days_since_ice_on": "first",
                                           "nitrosospira_pct": "mean", "nitrotoga_pct": "mean"})
per = pd.read_csv("data/ntl/madison_ice_periods.csv", parse_dates=["ice_on", "ice_off"]).query("lake == 'mendota'").dropna()
iced = lambda d: ((per.ice_on <= d) & (per.ice_off >= d)).any()
m.loc[(m.season == "ice-on") & ~m.date.map(iced), "season"] = "midwinter open"
out["midwinter_open"] = m[m.season == "midwinter open"].assign(date=lambda d: d.date.dt.strftime("%Y-%m-%d")).to_dict("records")
m.round(5).to_csv(D / "mendota_nitrifiers.csv", index=False)
allm, m = m, m[m.season != "midwinter open"]
ice = m.season == "ice-on"
for c in ("nitrosospira_pct", "nitrotoga_pct"):
    w, o = m[ice].groupby("year")[c].mean(), m[~ice].groupby("year")[c].mean()
    o = o.loc[w.index]
    r = spearmanr(m[ice][c], m[ice].days_since_ice_on)
    out[c] = {"days_ice": int(ice.sum()), "days_open": int((~ice).sum()),
              "mean_ice": m[ice][c].mean(), "mean_open": m[~ice][c].mean(),
              "median_ice": m[ice][c].median(), "median_open": m[~ice][c].median(),
              "share_days_found_ice": (m[ice][c] > 0).mean(), "share_days_found_open": (m[~ice][c] > 0).mean(),
              "p_days": mannwhitneyu(m[ice][c], m[~ice][c]).pvalue,
              "winters": len(w), "winters_higher_under_ice": int((w > o).sum()), "p_paired_years": wilcoxon(w, o).pvalue,
              "rho_days_since_ice_on": r[0], "p_days_since_ice_on": r[1]}

# ---- 2. Bacterial growth under ice and in summer ----
a = pd.read_csv("data/knb-lter-ntl.46.5/microbialactivitysummaryq1.csv", parse_dates=["sampledate"])
a = a[(a.treatment == 70) & a.bp_c.notna()]              # 70 = whole community; 1 = free-living only
a = a[~((a.lakeid == "ME") & (a.sampledate == "2002-02-28"))]   # open water that day, see above
mo = a.sampledate.dt.month
a["when"] = np.select([mo.isin([1, 2]) | ((mo == 3) & (a.epi_wtemp < 3)), mo.isin([6, 7, 8])], ["ice", "summer"], "other")
g = a.groupby(["lakeid", "when"]).bp_c.agg(["count", "median"]).round(2)
out["growth"] = {f"{l} {w}": r.to_dict() for (l, w), r in g.iterrows()}
t = a[(a.lakeid == "ME") & a.epi_wtemp.notna()]
r = spearmanr(t.bp_c, t.epi_wtemp)
out["growth"]["Mendota rho with temperature"] = [len(t), r[0], r[1]]

# ---- 3. Which lake traits go with which bacteria? ----
b = pd.read_csv("data/knb-lter-ntl.76.4/mosnap.csv", low_memory=False,
                usecols=["sample_id", "bin_assign", "project_id", "lake_id"]).query("project_id == '30LAKE'")
P = (pd.crosstab(b.sample_id, b.bin_assign) > 0).astype(float)
lake = b.drop_duplicates("sample_id").set_index("sample_id").lake_id.loc[P.index]
Q = P.groupby(lake).mean()                               # how often each fragment occurs, per lake
e = pd.read_csv("data/knb-lter-ntl.81.4/moenvview.csv").drop_duplicates(["lakeid", "sampledate"])
LOG = {"secchi": "Water clarity", "depth": "Depth", "doc": "Dissolved carbon", "tp": "Total phosphorus",
       "tn": "Total nitrogen", "nh4": "Ammonium", "no2no3": "Nitrate"}
E = e.groupby("lakeid").agg({**{n: "mean" for n in [*LOG, "ph", "wtemp_c"]},
                             "region": "first", "lake_type": "first", "lsize": "first"}).reindex(Q.index)
assert E.notna().all().all()
rng = np.random.default_rng(1)


def permanova(q, x, n=9999):
    """Share of community difference explained by x, and its permutation p-value."""
    d = squareform(pdist(q, "braycurtis")) ** 2
    k = len(d)
    J = np.eye(k) - 1 / k
    M = -.5 * J @ d @ J
    x = np.column_stack([np.ones(k), x]).astype(float)
    H = x @ np.linalg.pinv(x)
    f = lambda A: np.sum(H * A) / np.trace(M)
    obs = f(M)
    hits = sum(f(M[np.ix_(p, p)]) >= obs - 1e-12 for p in (rng.permutation(k) for _ in range(n)))
    return obs, (hits + 1) / (n + 1), (np.linalg.matrix_rank(x) - 1) / (k - 1)   # last = expected by chance


def traits(E):
    T = {v: np.log10(E[k]) for k, v in LOG.items()}
    T |= {"pH": E.ph, "Water temperature": E.wtemp_c, "North or south": E.region == "NORTH", "Lake area": E.lsize == "LARGE",
          "Lake type": pd.get_dummies(E.lake_type).iloc[:, 1:]}
    return T


out["lakes"] = {}
for nm, k in (("all", E.region.notna()), ("north", E.region == "NORTH"), ("south", E.region == "SOUTH")):
    T = traits(E[k])
    res = {v: permanova(Q[k], np.asarray(x)) for v, x in T.items() if nm == "all" or v != "North or south"}
    r = pd.DataFrame(res, index=["r2", "p", "chance"]).T.sort_values("p")
    r["passes_fdr"] = r.p <= max([p for i, p in enumerate(r.p) if p <= .05 * (i + 1) / len(r)], default=-1)
    out["lakes"][nm] = {"n": int(k.sum()), "traits": r.round(4).to_dict("index")}

json.dump(out, open(D / "ntl_microbes_tests.json", "w"), indent=1, default=float)
print(json.dumps(out, indent=1, default=float))

# ---- chart ----
INK, MUTED, GRID, BLUE, GREY = "#1c2733", "#5b6875", "#e3e8ee", "#1f6fb2", "#b4bec9"
plt.rcParams.update({"font.size": 11, "text.color": INK, "axes.labelcolor": MUTED, "xtick.color": MUTED, "ytick.color": INK,
                     "axes.edgecolor": GRID, "axes.spines.top": False, "axes.spines.right": False})
fig, ax = plt.subplots(1, 3, figsize=(16, 6.2), gridspec_kw={"width_ratios": [1, 1, 1.15]}, facecolor="white")
for i, (c, ttl) in enumerate((("nitrosospira_pct", "Nitrosospira: ammonium → nitrite"), ("nitrotoga_pct", "Nitrotoga: nitrite → nitrate"))):
    for j, s in enumerate(SEASONS):
        v = m[m.season == s][c].values
        col = BLUE if s == "ice-on" else GREY
        ax[i].scatter(v, j + np.random.default_rng(j).uniform(-.22, .22, len(v)), s=22, color=col, alpha=.75, lw=0)
        ax[i].plot([v.mean()] * 2, [j - .34, j + .34], color=INK, lw=2.2)
        ax[i].text(m[c].max() * 1.04, j, f"mean {v.mean():.2f}%" if v.mean() >= .01 else "mean <0.01%", va="center", fontsize=10, color=INK if s == "ice-on" else MUTED)
    ax[i].set_yticks(range(6), [f"{'Under ice' if s == 'ice-on' else s.capitalize()} ({(m.season == s).sum()})" for s in SEASONS])
    ax[i].invert_yaxis(); ax[i].set_xlim(-.05, m[c].max() * 1.42)
    ax[i].set_title(ttl, loc="left", fontsize=12, fontweight="bold"); ax[i].set_xlabel("% of bacterial DNA reads, one dot per day")
ax[1].set_yticklabels([])
r = pd.DataFrame(out["lakes"]["all"]["traits"]).T.assign(x=lambda d: (d.r2 - d.chance).astype(float)).sort_values("x")
ax[2].barh(r.index, 100 * r.x, color=[BLUE if f else GREY for f in r.passes_fdr], height=.62)
for y, v in enumerate(r.x): ax[2].text(100 * v + .2, y, f"{100 * v:.0f}", va="center", fontsize=10)
ax[2].set_title("Lake traits vs bacteria (29 lakes)", loc="left", fontsize=12, fontweight="bold")
ax[2].set_xlabel("% of lake differences explained, beyond chance\n(one trait at a time; they overlap. Grey = not clear)")
for x in ax: x.grid(axis="x", color=GRID); x.set_axisbelow(True); x.tick_params(length=0)
fig.suptitle("Nitrate-making bacteria peak under the ice in Lake Mendota", x=.01, ha="left", fontsize=16, fontweight="bold")
fig.text(.01, .905, "Left and middle: Lake Mendota, 2000–2019. Right: Wisconsin lake survey, 2002.", color=MUTED)
ax[2].set_xlim(0, 13.5)
fig.tight_layout(rect=(0, 0, .99, .9))
fig.savefig(D / "ntl_microbes.png", dpi=150)
