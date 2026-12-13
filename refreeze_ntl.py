"""Did the March 2024 opening and refreeze leave a mark on the NTL-LTER lakes?

Four lakes opened in mid-March 2024 and refroze; three stayed shut (observer comments, knb-lter-ntl.32).
Each lake's first visit 0-14 days after final ice-off is compared with the same visit in its other years
since 1982 (z = distance from the lake's usual value, in standard deviations). Then the average of the
opened lakes is compared with Trout Lake, the only shut lake that is not a small bog.
p = share of all years whose value is at least as extreme as 2024's, so it can't go below about 0.02.

Limits: last winter visit 5-12 February, next visit 5-15 April, so nothing was sampled during the event.
Nine measures are tested; a few low p-values are expected by chance.
Needs (EDI, sign-in): knb-lter-ntl.29, .1, .35, .37 in data/, and data/ntl/ntl32_v10.csv
Outputs: data/ntl/refreeze_ntl.csv, refreeze_ntl_tests.json, refreeze_ntl.png
"""
import glob
import json

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

OPENED, SHUT = ["AL", "BM", "CR", "SP"], ["TR", "TB", "CB"]
NAME = dict(AL="Allequash", BM="Big Muskellunge", CR="Crystal", SP="Sparkling", TR="Trout Lake", TB="Trout Bog", CB="Crystal Bog")
DEEP = dict(AL=6, BM=18, CR=18, SP=18, TR=32, TB=7, CB=2)      # near-bottom depth, m
MEAS = ["deep_temp", "mean_temp", "deep_o2", "ln_din", "ln_tp", "ln_chl", "ln_daphnia", "ln_crustaceans", "ln_rotifers"]
ice = pd.read_csv("data/ntl/ntl32_v10.csv", parse_dates=["ice_on", "ice_off"]).set_index(["lakeid", "year"])


def read(n, date="sampledate"):
    d = pd.read_csv(glob.glob(f"data/knb-lter-ntl.{n}.*/ntl{n}_*.csv")[0], low_memory=False, parse_dates=[date]).rename(columns={date: "date"})
    d = d[d.lakeid.isin(NAME)].copy()
    d["year"] = d.date.dt.year
    d["lag"] = (d.date - d.set_index(["lakeid", "year"]).index.map(ice.ice_off)).dt.days
    return d


def flagged(s, codes):
    return s.fillna("").astype(str).str.contains(f"[{codes}]")


phys, chem, chl, zoo = read(29), read(1), read(35), read(37, "sample_date")
phys.loc[flagged(phys.flago2, "AK"), "o2"] = np.nan
phys.loc[flagged(phys.flagwtemp, "AK"), "wtemp"] = np.nan
for v in ("no3no2", "nh4", "totpuf"):
    chem.loc[flagged(chem["flag" + v], "AKL") & (chem[v] > 5), v] = np.nan      # L on tiny values is a rounding matter
chl = chl[(chl.chlor > 0) & ~flagged(chl.flagchlor, "ABKOT")]


def after(d, lo=0, hi=14):
    q = d[d.lag.between(lo, hi)]
    return q[q.lag == q.groupby(["lakeid", "year"]).lag.transform("min")]


def before(d):                                                  # last visit 1 January - 10 March, under ice
    q = d[(d.date.dt.strftime("%m%d") <= "0310") & (d.lag < 0)]
    return q[q.date == q.groupby(["lakeid", "year"]).date.transform("max")]


def measure(pick):
    by, M = ["lakeid", "year"], {}
    p, c, h, z = pick(phys), pick(chem), pick(chl), pick(zoo)
    g = p[(p.depth - p.lakeid.map(DEEP)).abs() <= 1]
    M["deep_temp"], M["mean_temp"], M["deep_o2"] = g.groupby(by).wtemp.mean(), p.groupby(by).wtemp.mean(), g.groupby(by).o2.mean()
    M["lag"] = p.groupby(by).lag.first()
    M["ln_din"] = np.log((c.no3no2.clip(lower=0) + c.nh4.clip(lower=0)).groupby([c.lakeid, c.year]).mean() + 3)
    M["ln_tp"] = np.log(c.groupby(by).totpuf.mean().clip(lower=1))
    M["ln_chl"] = np.log(h.groupby(by).chlor.mean())
    s, k, visits = z.species_name.fillna("").str.upper(), z.species_code, z.groupby(by).size().index
    for n, m in (("daphnia", s.str.startswith("DAPHNIA")), ("crustaceans", k.between(10001, 59999)), ("rotifers", k.between(60000, 69999) | (k == 92001))):
        M["ln_" + n] = np.log(z[m].groupby(by).density.sum().reindex(visits, fill_value=0) + .1)
    return pd.DataFrame(M)


def zscore(M, v, cov=None):
    """Distance from the lake's other years, after a straight-line adjustment for cov if given."""
    Z = {}
    for lake, g in M[v].dropna().groupby("lakeid"):
        g = g.droplevel(0)
        X = np.column_stack([np.ones(len(g))] + ([cov.loc[lake].reindex(g.index).astype(float)] if cov is not None else []))
        ok = np.isfinite(X).all(1)
        fit = ok & (g.index != 2024)
        r = pd.Series((g - X @ np.linalg.lstsq(X[fit], g[fit], rcond=None)[0])[ok], g.index[ok])
        Z[lake] = r / r.drop(2024, errors="ignore").std()
    return pd.DataFrame(Z)


def rank(s):
    s = s.dropna()
    return {"z_2024": round(float(s[2024]), 2), "p": round(float((s.abs() >= abs(s[2024])).mean()), 3), "years": len(s)}


post, pre = measure(after), measure(before)
VIEWS = {"after ice-off": (post, None), "after ice-off, adjusted for days since ice-off": (post, post.lag),
         "after ice-off, adjusted for length of ice season": (post, ice.duration), "February, before the opening": (pre, None),
         "change, February to after ice-off": (post[MEAS] - pre[MEAS], None)}
out = {"visits_2024": {n: {NAME[l]: f"{g.date.min():%Y-%m-%d}" for l, g in f(phys[phys.year == 2024]).groupby("lakeid")} for n, f in (("winter", before), ("after ice-off", after))}}
for name, (M, cov) in VIEWS.items():
    out[name] = {}
    for v in MEAS:
        Z = zscore(M, v, cov)
        o = Z[Z[OPENED].notna().sum(axis=1) >= 3][OPENED].mean(axis=1)
        out[name][v] = {"lakes": {l: round(float(x), 1) for l, x in Z.loc[2024].items() if np.isfinite(x)}, "opened": rank(o),
                        "opened_minus_trout_lake": rank(o - Z.TR)}
out["rank_of_2024_deep_temp"] = {l: f"{int((g < g[l, 2024]).sum()) + 1} coldest of {len(g)}" for l, g in post.deep_temp.dropna().groupby("lakeid")}
post.round(3).reset_index().to_csv("data/ntl/refreeze_ntl.csv", index=False)
json.dump(out, open("data/ntl/refreeze_ntl_tests.json", "w"), indent=1)
print(json.dumps({k: out[k] for k in ("visits_2024", "rank_of_2024_deep_temp")}, indent=1))
for n in VIEWS:
    print("\n" + n)
    for v, r in out[n].items():
        print(f"  {v:15s}", r["lakes"], "opened", *r["opened"].values(), "| minus Trout", *r["opened_minus_trout_lake"].values())

# ---- chart ----
INK, MUTED, GRID, GREY, OP, SH = "#1c2733", "#5b6875", "#e3e8ee", "#b4bec9", "#d9601a", "#1f6fb2"
plt.rcParams.update({"font.size": 11, "text.color": INK, "axes.labelcolor": MUTED, "xtick.color": MUTED, "ytick.color": INK,
                     "axes.edgecolor": GRID, "axes.spines.top": False, "axes.spines.right": False})
fig, ax = plt.subplots(1, 4, figsize=(16, 5.6), sharey=True, facecolor="white")
order = OPENED + SHUT
for a, (v, t, sub) in zip(ax, (("deep_temp", "Deep-water temperature", "Opened lakes colder; Trout Lake normal"), ("ln_din", "Ammonium + nitrate", "Low, but Trout Lake too"),
                               ("ln_chl", "Algae (chlorophyll)", "No boost in the opened lakes"), ("ln_daphnia", "Daphnia", "High, but Trout Lake too"))):
    Z = zscore(post, v)
    for i, l in enumerate(order):
        y = i + (.5 if l in SHUT else 0)
        q = Z[l].dropna()
        a.scatter(q.drop(2024), y + np.random.default_rng(i).uniform(-.2, .2, len(q) - 1), s=18, color=GREY, alpha=.7, lw=0)
        a.scatter(q[2024], y, s=110, color=OP if l in OPENED else SH, edgecolor="white", lw=1.5, zorder=3)
    a.axvline(0, color=MUTED, lw=1); a.grid(axis="x", color=GRID); a.set_axisbelow(True); a.tick_params(length=0); a.set_xlim(-4.6, 4.6)
    a.set_title(f"{t}\n", loc="left", fontsize=12, fontweight="bold"); a.text(0, 1.025, sub, transform=a.transAxes, color=MUTED, fontsize=10.5)
    a.set_xlabel("← lower than usual    higher →")
ax[0].set_yticks([i + (.5 if l in SHUT else 0) for i, l in enumerate(order)], [NAME[l] for l in order]); ax[0].invert_yaxis()
fig.suptitle("After the March 2024 refreeze, the opened lakes were colder, but not clearly different in life", x=.01, ha="left", fontsize=16, fontweight="bold")
fig.text(.01, .885, "First visit within 14 days of final ice-off. Large dots: 2024 (orange = opened and refroze, blue = stayed shut). Grey: the lake's other years, 1982–2025. Scale: standard deviations.", color=MUTED)
fig.tight_layout(rect=(0, 0, 1, .89))
fig.savefig("data/ntl/refreeze_ntl.png", dpi=150)
