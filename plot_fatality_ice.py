#!/usr/bin/env python3
"""Histograms of ice deaths by modelled ice thickness and by white ice fraction -> data/ice_fatalities/deaths_by_*.png

Run: .venv/bin/python plot_fatality_ice.py   (after fatality_ice.py and build_ice_fatalities.py)"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker
import numpy as np
import pandas as pd

d = pd.read_csv("data/ice_fatalities/ice_fatalities_2015_2026.csv")
u = d[d.white_ice_flag != "not possible"]
plt.rcParams.update({"font.family": ["Helvetica Neue", "Arial", "DejaVu Sans"], "font.size": 11})
fig, axes = plt.subplots(1, 2, figsize=(12, 5.2), gridspec_kw={"width_ratios": [13, 7]})
for ax, col, top, title in ((axes[0], "total_ice_cm", 65, "Total ice"), (axes[1], "white_ice_cm", 35, "White ice only")):
    e = np.arange(0, top + 1, 5)
    h = {f: np.histogram(u[u.white_ice_flag == f][col], e, weights=u[u.white_ice_flag == f].deaths)[0] for f in ("usable", "approximate")}
    ax.bar(e[:-1], h["usable"], 5, align="edge", color="#2a78d6", edgecolor="white", lw=1.5, label="Usable estimate")
    ax.bar(e[:-1], h["approximate"], 5, align="edge", bottom=h["usable"], color="#a9cbf2", edgecolor="white", lw=1.5, label="Approximate estimate")
    for x, n in zip(e[:-1], h["usable"] + h["approximate"]):
        if n:
            ax.text(x + 2.5, n + .012 * ax.get_ylim()[1], int(n), ha="center", va="bottom", color="#333")
    ax.set(xticks=e if top < 40 else e[::2], xlim=(0, top), xlabel="Modelled thickness on the day (cm, 5 cm bins)", ylabel="Deaths")
    ax.set_title(title, loc="left", fontweight="bold")
    ax.margins(y=.1)
    ax.yaxis.set_major_locator(matplotlib.ticker.MaxNLocator(integer=True, steps=[1, 2, 5, 10]))
    ax.spines[["top", "right"]].set_visible(False)
    ax.yaxis.grid(True, color="#e6e6e6"); ax.set_axisbelow(True)
axes[0].legend(frameon=False, loc="upper right")
left = int(d.deaths.sum() - u.deaths.sum())
fig.suptitle("Ice deaths by how thick the lake's ice was, MN, WI, MI and ND, 2015–2026", x=.01, ha="left", fontsize=14, fontweight="bold")
fig.text(.01, .012, f"{u.deaths.sum()} deaths in {len(u)} incidents; {left} more could not be modelled. Thickness is the lake's typical modelled ice, not the ice that broke, which was often thinner. Vertical scales differ.",
         fontsize=9, color="#555")
fig.tight_layout(rect=(0, .04, 1, .97))
fig.savefig("data/ice_fatalities/deaths_by_ice_thickness.png", dpi=170)

# ---- second figure: white ice as a share of total ice ----
share = 100 * u.white_ice_cm / u.total_ice_cm
e = np.arange(0, 101, 10)
h = {f: np.histogram(share[u.white_ice_flag == f], e, weights=u[u.white_ice_flag == f].deaths)[0] for f in ("usable", "approximate")}
fig, ax = plt.subplots(figsize=(9, 5.2))
ax.bar(e[:-1], h["usable"], 10, align="edge", color="#2a78d6", edgecolor="white", lw=1.5, label="Usable estimate")
ax.bar(e[:-1], h["approximate"], 10, align="edge", bottom=h["usable"], color="#a9cbf2", edgecolor="white", lw=1.5, label="Approximate estimate")
for x, n in zip(e[:-1], h["usable"] + h["approximate"]):
    ax.text(x + 5, n + .5, int(n), ha="center", va="bottom", color="#333")
ax.set(xticks=e, xlim=(0, 100), xlabel="White ice as a share of total ice on the day (%, modelled, 10-point bins)", ylabel="Deaths")
ax.margins(y=.1)
ax.yaxis.set_major_locator(matplotlib.ticker.MaxNLocator(integer=True, steps=[1, 2, 5, 10]))
ax.spines[["top", "right"]].set_visible(False)
ax.yaxis.grid(True, color="#e6e6e6"); ax.set_axisbelow(True)
ax.legend(frameon=False, loc="upper right")
fig.suptitle("Ice deaths by white ice fraction, MN, WI, MI and ND, 2015–2026", x=.01, ha="left", fontsize=14)
fig.text(.01, .012, f"{int(sum(h['usable'] + h['approximate']))} deaths in {share.notna().sum()} incidents; {int(d.deaths.sum() - sum(h['usable'] + h['approximate']))} more could not be modelled. The lake's typical modelled ice, not the ice that broke.", fontsize=9, color="#555")
fig.tight_layout(rect=(0, .04, 1, .99))
fig.savefig("data/ice_fatalities/deaths_by_white_ice_fraction.png", dpi=170)

# ---- third figure: white ice share on the day vs normal for the same lake and date (fatality_normals.py) ----
R = pd.read_csv("data/ice_fatalities/ice_same_date_all_winters.csv").dropna(subset=["white_share"])
R["deaths"] = R.incident_id.map(d.set_index("incident_id").deaths)
e = np.arange(0, 101, 10)
inc, oth = R[R.is_incident], R[~R.is_incident]
obs = np.histogram(100 * inc.white_share, e, weights=inc.deaths)[0]
normal = np.histogram(100 * oth.white_share, e, weights=oth.deaths / oth.groupby("incident_id").white_share.transform("size"))[0]
# chance range: move each winter's deaths together into a random other winter (a lake with no ice then gets its own random winter)
rng, ws = np.random.default_rng(5), np.arange(2006, 2027)
tab = oth.pivot(index="incident_id", columns="winter", values="white_share").reindex(index=inc.incident_id, columns=ws).to_numpy()
pools = [r[~np.isnan(r)] for r in tab]
own, deaths = inc.winter.to_numpy(), inc.deaths.to_numpy()
sim = []
for _ in range(10000):
    swap = {w: rng.choice(ws[ws != w]) for w in np.unique(own)}
    x = tab[np.arange(len(own)), [swap[w] - 2006 for w in own]]
    x = np.array([v if v == v else rng.choice(p) for v, p in zip(x, pools)])
    sim.append(np.histogram(100 * x, e, weights=deaths)[0])
lo, hi = np.percentile(sim, [2.5, 97.5], axis=0)
pd.DataFrame({"white_share_from": e[:-1], "white_share_to": e[1:], "deaths": obs, "normal": normal.round(1), "chance_lo": lo, "chance_hi": hi}).to_csv(
    "data/ice_fatalities/deaths_by_white_ice_fraction_vs_normal.csv", index=False)
print("under 10% white:", obs[0], "vs normal", round(normal[0], 1), "p =", round(min(1, 2 * np.mean(np.array(sim)[:, 0] >= obs[0])), 3))
fig, ax = plt.subplots(figsize=(9.5, 5.4))
ax.bar(e[:-1] + .6, obs, 8.8, align="edge", color="#2a78d6", label="Deaths")
ax.errorbar(e[:-1] + 5, normal, yerr=[normal - np.minimum(lo, normal), np.maximum(hi, normal) - normal], fmt="o", ms=7, color="#1a1a1a", mfc="white", mew=1.6, lw=1.4, capsize=4,
            label="Expected in normal winters, with 95% chance range")
ax.set(xticks=e, xlim=(0, 100), ylim=(0, max(hi.max(), obs.max()) * 1.12), xlabel="White ice as a share of total ice (%, modelled, 10-point bins)", ylabel="Deaths")
for x, n, h_ in zip(e[:-1], obs, hi):
    ax.text(x + 1.2, n + .6, int(n), ha="left", va="bottom", color="#2a78d6", fontweight="bold")
ax.spines[["top", "right"]].set_visible(False)
ax.yaxis.grid(True, color="#e6e6e6"); ax.set_axisbelow(True)
ax.legend(frameon=False, loc="upper right")
fig.suptitle("Ice deaths by white ice fraction, compared with normal for the same lake and date", x=.01, ha="left", fontsize=14)
fig.text(.01, .012, f"{int(obs.sum())} deaths in {len(inc)} incidents, MN, WI, MI and ND, 2015–2026. Normal: the same model on the same date in the other winters from 2005–06 to 2025–26, when the lake had ice.",
         fontsize=8.5, color="#555")
fig.tight_layout(rect=(0, .04, 1, .99))
fig.savefig("data/ice_fatalities/deaths_by_white_ice_fraction_vs_normal.png", dpi=170)
