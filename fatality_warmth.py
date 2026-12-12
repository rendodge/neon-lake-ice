#!/usr/bin/env python3
"""Do ice deaths follow unusually warm spells?

Main test (chosen in advance): mean air temperature over the 7 days to the incident, ranked against the same lake and
calendar date in the other winters 2005-06 to 2025-26 when the lake had ice (ice_same_date_all_winters.csv).
Secondary: 3, 14 and 30 days; thaw (sum of daily means above 0 C) and rain over 14 days; subgroups; and a same-winter
check: the 7-day anomaly at the incident vs the same lake's anomaly 14, 21 and 28 days earlier and later, on days with ice.
Thaw follow-up (chosen after seeing the secondary results, so treat as a lead to confirm): share of incidents with any day
averaging above 0 C in the 14 days before, at least 5 C-days of thaw, or rain (>1 mm), using only ice at least 15 days old
so that the window cannot reach back to before freeze-up.
Deaths in one winter share their weather, so p-values move whole winters together and intervals resample whole winters.

PRISM days end at about 7 am, so the incident day's value covers the 24 hours up to that morning.
Run: .venv/bin/python fatality_warmth.py
Outputs: data/ice_fatalities/warmth_before_deaths.csv, warmth_tests.json, warmth_before_deaths.png
"""
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker
import numpy as np
import pandas as pd

from fatality_normals import D, WINTERS, weather

VARS = ["t3", "t7", "t14", "t30", "thaw14", "rain14"]


def features(wx):
    f = pd.DataFrame({f"t{n}": wx.t.rolling(n, min_periods=int(n * .8)).mean() for n in (3, 7, 14, 30)})
    f["thaw14"] = wx.t.clip(lower=0).rolling(14, min_periods=11).sum()
    snow = (wx.snowfall_cm > 0) | (wx.t < 0)
    f["rain14"] = wx.precip_mm.where(~snow, 0).rolling(14, min_periods=11).sum()
    return f


def same_day(d0, w):
    return pd.Timestamp(w - (d0.month >= 9), d0.month, min(d0.day, 28) if d0.month == 2 else d0.day)


def rank(x, b):
    return ((b < x).sum() + .5 * (b == x).sum()) / len(b)


def boot(v, win, rng, n=10000):
    g = [v[win == w] for w in np.unique(win)]
    m = [np.concatenate([g[k] for k in rng.integers(0, len(g), len(g))]).mean() for _ in range(n)]
    return np.percentile(m, [2.5, 97.5]).tolist()


def compare(A, var, rng, n=5000):
    """Mean percentile and anomaly of incident winters; p from giving every real winter's incidents a random other winter."""
    T = A.pivot(index="incident_id", columns="winter", values=var)
    own = A[A.is_incident].set_index("incident_id").winter.reindex(T.index).to_numpy()
    V, ws = T.to_numpy(), T.columns.to_numpy()
    j = np.searchsorted(ws, own)
    x = V[np.arange(len(V)), j]
    B = V.copy()
    B[np.arange(len(V)), j] = np.nan
    P = np.array([[rank(a, r[~np.isnan(r)]) if a == a else np.nan for a in r] for r in V])      # every winter's rank at its site
    pct = np.array([rank(a, b[~np.isnan(b)]) for a, b in zip(x, B)])
    an = x - np.nanmean(B, axis=1)
    null = []
    for _ in range(n):
        s = {w: rng.choice(ws[ws != w]) for w in np.unique(own)}
        q = P[np.arange(len(V)), np.searchsorted(ws, [s[w] for w in own])]
        null.append(np.nanmean(q))
    null = np.array(null) - np.mean(null) + .5
    p = (np.sum(np.abs(null - .5) >= abs(pct.mean() - .5)) + 1) / (n + 1)
    return {"incidents": len(x), "mean_percentile": round(pct.mean(), 3), "pct_ci95": [round(v, 3) for v in boot(pct, own, rng)], "p": round(float(p), 4),
            "mean_difference": round(an.mean(), 2), "diff_ci95": [round(v, 2) for v in boot(an, own, rng)], "warmer_than_median": int((pct > .5).sum())}, pct, an


def share_test(A, v, rng, n=10000):
    """Share of incidents with a yes/no condition vs the same lakes and dates in other winters; p moves whole winters together."""
    T = A.pivot(index="incident_id", columns="winter", values=v)
    V, ws, r = T.to_numpy(), T.columns.to_numpy(), np.arange(len(T))
    own = A[A.is_incident].set_index("incident_id").winter.reindex(T.index).to_numpy()
    c = np.isfinite(V).sum(1)
    Z = V - (np.nansum(V, 1)[:, None] - V) / (c[:, None] - 1)               # each winter minus the mean of the others
    j = np.searchsorted(ws, own)
    obs, null = Z[r, j].mean(), []
    for _ in range(n):
        m = {w: rng.choice(ws[ws != w]) for w in np.unique(own)}
        null.append(np.nanmean(Z[r, np.searchsorted(ws, [m[w] for w in own])]))
    null = np.array(null) - np.mean(null)
    x = V[r, j]
    return {"incidents": len(x), "share_deaths": round(x.mean(), 3), "ci95": [round(q, 3) for q in boot(x, own, rng)], "share_normal": round(float((x - Z[r, j]).mean()), 3),
            "p": round(float((np.sum(np.abs(null) >= abs(obs)) + 1) / (n + 1)), 4)}


def main():
    S = pd.read_csv(os.path.join(D, "sites.csv")).set_index("incident_id")
    N = pd.read_csv(os.path.join(D, "ice_same_date_all_winters.csv"))
    M = pd.read_csv(os.path.join(D, "ice_fatalities_2015_2026.csv")).set_index("incident_id")
    rows, weeks = [], []
    for i, g in N.groupby("incident_id"):
        s = S.loc[i]
        f, d0 = features(weather(s.lat, s.lon)), pd.Timestamp(s.date)
        ice = g.set_index("winter").total.notna()
        for w in WINTERS:
            d = same_day(d0, w) if w != g[g.is_incident].winter.iloc[0] else d0
            if ice[w]:
                rows.append({"incident_id": i, "winter": w, "is_incident": w == g[g.is_incident].winter.iloc[0]} | f.loc[d, VARS].to_dict())
        # same winter, other weeks: anomaly from the site's 21-winter mean for that date
        own = g[g.is_incident].iloc[0]
        on = d0 - pd.Timedelta(days=int(own.days_since_ice_on))
        an = lambda d: f.t7.get(d, np.nan) - np.nanmean([f.t7.get(d + pd.DateOffset(years=k), np.nan) for k in range(2005 - d.year, 2027 - d.year) if k])
        ctl = [an(d0 + pd.Timedelta(days=k)) for k in (-28, -21, -14, 14, 21, 28) if d0 + pd.Timedelta(days=k) > on and (d0 + pd.Timedelta(days=k)).month not in (5, 10, 11)]
        ctl = [c for c in ctl if c == c]
        if ctl:
            weeks.append((i, own.winter, an(d0) - np.mean(ctl)))
    A = pd.DataFrame(rows)
    rng = np.random.default_rng(11)
    res = {"by_window": {}, "subgroups_t7": {}}
    for v in VARS:
        res["by_window"][v], pct, an = compare(A, v, rng)
        if v == "t7":
            ids = A.pivot(index="incident_id", columns="winter", values=v).index
            out = pd.DataFrame({"incident_id": ids, "t7_percentile": pct.round(3), "t7_anomaly_C": an.round(2)})
    age = N[N.is_incident].set_index("incident_id").days_since_ice_on
    sub = {"first 30 days of ice": age < 30, "30-74 days": (age >= 30) & (age < 75), "75+ days": age >= 75,
           "vehicle": M.vehicle.reindex(age.index) == "yes", "on foot": M.vehicle.reindex(age.index) == "no",
           "known weak spot": M.local_hazard.reindex(age.index).notna(), "no known weak spot": M.local_hazard.reindex(age.index).isna()}
    for k, q in sub.items():
        res["subgroups_t7"][k] = compare(A[A.incident_id.isin(q.index[q])], "t7", rng, 2000)[0]
    W_ = pd.DataFrame(weeks, columns=["id", "winter", "diff"])
    res["same_winter_other_weeks"] = {"incidents": len(W_), "mean_difference_C": round(W_["diff"].mean(), 2), "ci95": [round(v, 2) for v in boot(W_["diff"].to_numpy(), W_.winter.to_numpy(), rng)],
                                      "warmer": int((W_["diff"] > 0).sum())}
    B = A.merge(N[["incident_id", "winter", "days_since_ice_on"]], on=["incident_id", "winter"])
    B["any thaw"], B["5+ C-days of thaw"], B["rain"] = (B.thaw14 > 0) * 1., (B.thaw14 >= 5) * 1., (B.rain14 > 1) * 1.
    B = B[B.days_since_ice_on >= 15]
    B = B[B.incident_id.isin(B[B.is_incident].incident_id)]
    B = B[B.groupby("incident_id").winter.transform("size") >= 6]
    for name, C in (("ice_15plus_days", B), ("ice_15plus_days_baseline_2015on", B[B.winter >= 2015])):
        res[name] = {"t7": compare(C, "t7", rng)[0]} | {v: share_test(C, v, rng) for v in ("any thaw", "5+ C-days of thaw", "rain")}
    x = A[A.is_incident]
    res["absolute"] = {"mean_t7_C": round(x.t7.mean(), 2), "share_t7_above_0C": round(float((x.t7 > 0).mean()), 3), "share_normal_t7_above_0C": round(float((A[~A.is_incident].t7 > 0).mean()), 3)}
    out["winter"] = out.incident_id.map(x.set_index("incident_id").winter)
    res["by_winter_mean_anomaly_C"] = out.groupby("winter").t7_anomaly_C.agg(["mean", "size"]).round(1).T.to_dict()
    out.to_csv(os.path.join(D, "warmth_before_deaths.csv"), index=False)
    json.dump(res, open(os.path.join(D, "warmth_tests.json"), "w"), indent=1)
    return res, out, age


if __name__ == "__main__":
    res, out, age = main()
    for k in ("by_window", "subgroups_t7"):
        for n, r in res[k].items():
            print(f"{n:22s} n{r['incidents']:4d} pct {r['mean_percentile']:.2f} {r['pct_ci95']} p={r['p']} diff {r['mean_difference']:+.2f} {r['diff_ci95']} warm {r['warmer_than_median']}")
    print(res["same_winter_other_weeks"], res["absolute"])
    print({int(k): v for k, v in res["by_winter_mean_anomaly_C"].items()})
    for k in ("ice_15plus_days", "ice_15plus_days_baseline_2015on"):
        print(k, json.dumps(res[k]))
    plt.rcParams.update({"font.family": ["Helvetica Neue", "Arial", "DejaVu Sans"], "font.size": 11})
    fig, (a, b) = plt.subplots(1, 2, figsize=(12.5, 5.3), gridspec_kw={"width_ratios": [1.15, 1]})
    e = np.arange(-14, 15, 2)
    h = np.histogram(out.t7_anomaly_C, e)[0]
    a.bar(e[:-1], h, 2, align="edge", color=["#2a78d6" if x < 0 else "#d9622b" for x in e[:-1]], edgecolor="white", lw=1.5)
    a.axvline(0, color="#1a1a1a", lw=1.2)
    a.set(xticks=np.arange(-12, 13, 4), xlabel="Week before the death vs normal for the place and date (°C)", ylabel="Incidents")
    top = h.max()
    a.text(-.5, top * 1.1, f"colder: {h[e[:-1] < 0].sum()}", ha="right", color="#2a78d6", fontweight="bold")
    a.text(.5, top * 1.1, f"warmer: {h[e[:-1] >= 0].sum()}", ha="left", color="#d9622b", fontweight="bold")
    a.set_ylim(0, top * 1.2)
    a.set_title("Temperature in the 7 days before", loc="left")
    T, lab = res["ice_15plus_days"], {"any thaw": "A day averaging\nabove freezing", "5+ C-days of thaw": "Sustained thaw\n(5+ °C-days)", "rain": "Rain\n(over 1 mm)"}
    for k, v in enumerate(lab):
        r = T[v]
        d_, n_ = 100 * r["share_deaths"], 100 * r["share_normal"]
        b.bar(k - .2, d_, .38, color="#d9622b", label="Before a death" if k == 0 else None)
        b.bar(k + .2, n_, .38, color="#bdbdbd", label="Normal for the place and date" if k == 0 else None)
        b.errorbar(k - .2, d_, yerr=[[d_ - 100 * r["ci95"][0]], [100 * r["ci95"][1] - d_]], color="#1a1a1a", capsize=4, lw=1.2)
        b.text(k - .2, 3, f"{d_:.0f}%", ha="center", color="white", fontweight="bold")
        b.text(k + .2, 3, f"{n_:.0f}%", ha="center", color="#222", fontweight="bold")
    b.set(xticks=range(3), xticklabels=lab.values(), ylabel="Share of incidents (%)", ylim=(0, 118), yticks=range(0, 101, 20))
    b.legend(frameon=False, loc="upper right")
    b.set_title("What happened in the 14 days before", loc="left")
    for ax in (a, b):
        ax.spines[["top", "right"]].set_visible(False)
        ax.yaxis.grid(True, color="#e6e6e6"); ax.set_axisbelow(True)
    a.yaxis.set_major_locator(matplotlib.ticker.MaxNLocator(integer=True))
    fig.suptitle("Ice deaths tend to follow a thaw, MN, WI, MI and ND, 2015–2026", x=.01, ha="left", fontsize=14)
    fig.text(.01, .012, f"Left: {len(out)} incidents. Right: {T['rain']['incidents']} incidents on ice at least 15 days old; lines show 95% ranges. Normal: same lake and date in the other winters, 2005–06 to 2025–26, when it had ice.", fontsize=8.8, color="#555")
    fig.tight_layout(rect=(0, .04, 1, .99))
    fig.savefig(os.path.join(D, "warmth_before_deaths.png"), dpi=170)
