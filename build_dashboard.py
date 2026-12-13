#!/usr/bin/env python3
"""Build winter_under_ice_dashboard.html from data/winter_tidy/*.csv (see tidy_winter.py)."""
import json
import os

import numpy as np
import pandas as pd

D = os.path.join("data", "winter_tidy")


def day_idx(dates, winters):
    d = pd.to_datetime(dates, utc=True).dt.tz_localize(None).dt.normalize()
    start = pd.to_datetime((winters - 1).astype(str) + "-12-01")
    return (d - start).dt.days


ice = pd.read_csv(os.path.join(D, "ice_snow.csv"))
ice["d"] = pd.to_datetime(ice["date"], utc=True).dt.strftime("%Y-%m-%d")
ice_rows = [[r.site, int(r.winter), r.d, r.iceThickness,
             None if pd.isna(r.snowThickness) else r.snowThickness] for r in ice.itertuples()]

ch = pd.read_csv(os.path.join(D, "temp_chain_daily.csv"))
ch["i"] = day_idx(ch["day"], ch["winter"])
# compact: one record per sensor-winter -> [site, winter, hor_ver, firstDay, meanDepth, [temp per day or None]]
chain_rows = []
for (site, w, hv), grp in ch.groupby(["site", "winter", "hor_ver"]):
    grp = grp.sort_values("i")
    i0 = int(grp["i"].min())
    series = [None] * (int(grp["i"].max()) - i0 + 1)
    for r in grp.itertuples():
        series[int(r.i) - i0] = round(r.temp, 2)
    chain_rows.append([site, int(w), hv, i0, round(float(grp["depth"].mean()), 2), series])

par = pd.read_csv(os.path.join(D, "par_daily.csv"))
par["i"] = day_idx(par["day"], par["winter"])
par["par_mean"] = par["par_mean"].round(1)
par["par_max"] = par["par_max"].round(0)
par_rows = par[["site", "winter", "i", "hor_ver", "par_mean", "par_max"]].values.tolist()

pr = pd.read_csv(os.path.join(D, "do_profiles.csv"))
pr["d"] = pd.to_datetime(pr["date"], utc=True).dt.strftime("%Y-%m-%d")
pr = pr.dropna(subset=["dissolvedOxygen", "sampleDepth"])
prof_rows = pr[["site", "winter", "d", "sampleDepth", "waterTemp", "dissolvedOxygen"]].astype(object).where(
    pr[["site", "winter", "d", "sampleDepth", "waterTemp", "dissolvedOxygen"]].notna(), None).values.tolist()

g = pd.read_csv(os.path.join(D, "gases.csv"))
g = g[g["kind"] == "water"]
gas_rows = g[["site", "winter", "day", "concentrationCH4", "concentrationCO2"]].astype(object).where(
    g[["site", "winter", "day", "concentrationCH4", "concentrationCO2"]].notna(), None).values.tolist()

air_all = pd.read_csv(os.path.join(D, "air_temp_daily.csv"))   # Oct-May
air_all["m"] = air_all["day"].str[5:7].astype(int)
air = air_all[air_all["m"].isin([12, 1, 2, 3])].copy()           # Dec-Mar charts
air["i"] = day_idx(air["day"], air["winter"])
air_rows = air[["winter", "i", "mean", "min", "max"]].values.tolist()

# seasonal air-temperature means per winter, for the ice-timing vs temperature chart
def season_mean(months):
    return air_all[air_all["m"].isin(months)].groupby("winter")["mean"].agg(["mean", "size"])
seas = pd.DataFrame({"t_novapr": season_mean([11, 12, 1, 2, 3, 4])["mean"], "n_novapr": season_mean([11, 12, 1, 2, 3, 4])["size"],
                     "t_nov": season_mean([11])["mean"], "n_nov": season_mean([11])["size"],
                     "t_marapr": season_mean([3, 4])["mean"], "n_marapr": season_mean([3, 4])["size"]}).round(2)
air_season = [[int(w), *[None if pd.isna(v) else float(v) for v in r]] for w, r in seas.iterrows()]

sn = pd.read_csv(os.path.join(D, "snow_daily.csv")).dropna(subset=["snow_depth_cm"])
sn = sn[sn["day"].str[5:7].isin(["12", "01", "02", "03"])].copy()   # daily snow chart: Dec-Mar like the other winter charts
sn["i"] = day_idx(sn["day"], sn["winter"])
snow_rows = sn[["lake", "winter", "i", "snow_depth_cm"]].astype(object).values.tolist()

# Sentinel-2 ice (from s2_ice.py)
S2 = os.path.join("data", "sentinel2")
s2_dates, s2_scenes = [], []
if os.path.exists(os.path.join(S2, "ice_dates.csv")):
    idf = pd.read_csv(os.path.join(S2, "ice_dates.csv"))
    for r in idf.itertuples():
        g = lambda k: None if pd.isna(getattr(r, k, float("nan"))) else getattr(r, k)
        s2_dates.append([r.site, int(r.winter), g("ice_on"), g("ice_on_pm_days"), g("ice_off"), g("ice_off_pm_days"),
                         g("ice_duration_days"), int(r.n_clear_scenes), g("open_scenes_in_season")])
    import s2_ice  # same per-scene classification the dates were derived from
    for site in ("CRAM", "LIRO"):
        f = os.path.join(S2, f"scenes_{site}.csv")
        if os.path.exists(f):
            sc = s2_ice.classify(pd.read_csv(f))
            for r in sc.itertuples():
                s2_scenes.append([site, r.date.strftime("%Y-%m-%d"), int(r.ice_state), round(float(r.green_median), 3)])
s1_rows = []
for site in ("CRAM", "LIRO"):
    f = os.path.join("data", "sentinel1", f"s1_{site}.csv")
    if os.path.exists(f):
        for r in pd.read_csv(f).dropna(subset=["vv_db"]).itertuples():
            s1_rows.append([site, r.date, r.vv_db, r.vh_db])

# winter (Dec-Mar) snow depth on land at each lake's NOAA station
_sn_all = pd.read_csv(os.path.join(D, "snow_daily.csv"))          # Nov-May
_sn = _sn_all[_sn_all["day"].str[5:7].isin(["12", "01", "02", "03"])]   # Dec-Mar, for the duration panel
snow_season_df = (_sn.groupby(["lake", "winter"])["snow_depth_cm"].agg(["mean", "max", "count"]).reset_index())
# March-April mean, for the ice-off panel (ice-off falls in April-early May)
_mar = (_sn_all[_sn_all["day"].str[5:7].isin(["03", "04"])].groupby(["lake", "winter"])["snow_depth_cm"].mean()
        .rename("mar_mean").reset_index())
snow_season_df = snow_season_df.merge(_mar, on=["lake", "winter"], how="left")


def _meltout(g):
    """First day from 1 March with zero snow depth on 3 consecutive reported days."""
    g = g.dropna(subset=["snow_depth_cm"]).sort_values("day")
    z = (g["snow_depth_cm"] <= 0).to_numpy()
    for i in range(len(z) - 2):
        if z[i] and z[i + 1] and z[i + 2]:
            return g["day"].iloc[i]
    return None


_mo = (_sn_all[_sn_all["day"].str[5:7].isin(["03", "04"])].groupby(["lake", "winter"])
       .apply(_meltout).rename("meltout").reset_index())
snow_season_df = snow_season_df.merge(_mo, on=["lake", "winter"], how="left")
snow_season = [[r.lake, int(r.winter), round(float(r["mean"]), 1), round(float(r["max"]), 1), int(r["count"]),
                None if pd.isna(r["mar_mean"]) else round(float(r["mar_mean"]), 1),
                None if pd.isna(r["meltout"]) else r["meltout"]]
               for _, r in snow_season_df.iterrows()]

# least-squares fits for the ice-timing vs temperature panels (scipy, so p-values are exact)
from scipy import stats as _st
ice_fits = {}
if s2_dates:
    _d = pd.DataFrame(s2_dates, columns=["site", "winter", "on", "on_pm", "off", "off_pm", "dur", "n", "open"])
    _d = _d.merge(seas, left_on="winter", right_index=True)
    _d["on_x"] = (pd.to_datetime(_d["on"]) - pd.to_datetime((_d["winter"] - 1).astype(str) + "-10-01")).dt.days
    _d["off_x"] = (pd.to_datetime(_d["off"]) - pd.to_datetime(_d["winter"].astype(str) + "-01-01")).dt.days
    for key, xc, yc in [("dur", "t_novapr", "dur"), ("on", "t_nov", "on_x"), ("off", "t_marapr", "off_x")]:
        for site, g in _d.dropna(subset=[xc, yc]).groupby("site"):
            r = _st.linregress(g[xc].astype(float), g[yc].astype(float))
            ice_fits[f"{key}|{site}"] = {"b": r.slope, "a0": r.intercept, "r": r.rvalue, "p": r.pvalue, "n": len(g)}
    _s = _d.merge(snow_season_df, left_on=["site", "winter"], right_on=["lake", "winter"]).dropna(subset=["dur"])
    for site, g in _s.groupby("site"):
        r = _st.linregress(g["mean"].astype(float), g["dur"].astype(float))
        fit = {"b": r.slope, "a0": r.intercept, "r": r.rvalue, "p": r.pvalue, "n": len(g)}
        # partial correlation of snow with duration, holding Nov-Apr air temperature fixed
        import numpy as _np
        t = g["t_novapr"].astype(float)
        rx = g["mean"] - _np.polyval(_np.polyfit(t, g["mean"].astype(float), 1), t)
        ry = g["dur"] - _np.polyval(_np.polyfit(t, g["dur"].astype(float), 1), t)
        fit["partial_r"] = float(_np.corrcoef(rx, ry)[0, 1])
        ice_fits[f"snowdur|{site}"] = fit
    # ice-off date vs March snow depth (partial r holds March-April air temperature fixed)
    _o = _d.merge(snow_season_df, left_on=["site", "winter"], right_on=["lake", "winter"]).dropna(subset=["off_x", "mar_mean", "t_marapr"])
    for site, g in _o.groupby("site"):
        r = _st.linregress(g["mar_mean"].astype(float), g["off_x"].astype(float))
        fit = {"b": r.slope, "a0": r.intercept, "r": r.rvalue, "p": r.pvalue, "n": len(g)}
        t = g["t_marapr"].astype(float)
        rx = g["mar_mean"] - _np.polyval(_np.polyfit(t, g["mar_mean"].astype(float), 1), t)
        ry = g["off_x"] - _np.polyval(_np.polyfit(t, g["off_x"].astype(float), 1), t)
        fit["partial_r"] = float(_np.corrcoef(rx, ry)[0, 1])
        ice_fits[f"snowoff|{site}"] = fit
    # ice-off vs snow melt-out date (both as days after 1 Jan)
    _m = _d.merge(snow_season_df, left_on=["site", "winter"], right_on=["lake", "winter"]).dropna(subset=["off_x", "meltout"])
    _m["mo_x"] = (pd.to_datetime(_m["meltout"]) - pd.to_datetime(_m["winter"].astype(str) + "-01-01")).dt.days
    for site, g in _m.groupby("site"):
        r = _st.linregress(g["mo_x"].astype(float), g["off_x"].astype(float))
        ice_fits[f"meltoff|{site}"] = {"b": r.slope, "a0": r.intercept, "r": r.rvalue, "p": r.pvalue, "n": len(g),
                                       "lag": float((g["off_x"] - g["mo_x"]).median())}

# ---- ice thickness (NEON visits) vs cold and snow since ice-on ----
# Freezing degree-days (FDD): sum of daily mean air temperature below 0 °C at UNDE from the
# Sentinel-2 ice-on date to the visit (scaled up for missing days; skipped if < 70% coverage).
# Stefan's law: ice thickness ~ k * sqrt(FDD). Snow effect = residual vs mean land snow depth.
import numpy as _np
_air_s = air_all.assign(d=pd.to_datetime(air_all["day"])).set_index("d")["mean"]
_snd = _sn_all.assign(d=pd.to_datetime(_sn_all["day"]))
_on = {(r[0], r[1]): r[2] for r in s2_dates}
thick = []
for r in ice.itertuples():
    vd = pd.to_datetime(r.date, utc=True).tz_localize(None).normalize()
    on = _on.get((r.site, int(r.winter)))
    start = pd.Timestamp(on) if on else pd.Timestamp(int(r.winter) - 1, 12, 1)
    a = _air_s[(_air_s.index >= start) & (_air_s.index < vd)]
    nd = (vd - start).days
    if nd <= 0 or len(a) < 0.7 * nd:
        continue
    fdd = float((-a.clip(upper=0)).sum() * nd / len(a))
    ls = _snd[(_snd["lake"] == r.site) & (_snd["d"] >= start) & (_snd["d"] < vd)]["snow_depth_cm"].mean()
    if pd.isna(ls):
        continue
    thick.append({"site": r.site, "winter": int(r.winter), "date": vd.strftime("%Y-%m-%d"), "ice": r.iceThickness * 100,
                  "snow_ice": None if pd.isna(r.snowThickness) else r.snowThickness * 100, "land_snow": float(ls), "fdd": fdd})
_t = pd.DataFrame(thick)
_t["sq"] = _np.sqrt(_t["fdd"])
stefan_k = float((_t["sq"] * _t["ice"]).sum() / (_t["sq"] ** 2).sum())
_t["resid"] = _t["ice"] - stefan_k * _t["sq"]
for site, g in _t.groupby("site"):
    rr = _st.linregress(g["land_snow"], g["resid"])
    ice_fits[f"thick|{site}"] = {"b": rr.slope, "a0": rr.intercept, "r": rr.rvalue, "p": rr.pvalue, "n": len(g)}
# pooled model ice ~ sqrt(FDD) + land snow + lake, with a bootstrap over lake-winters
def _coef(q):
    X = _np.column_stack([_np.ones(len(q)), q["sq"], q["land_snow"], (q["site"] == "LIRO").astype(float)])
    return _np.linalg.lstsq(X, q["ice"].to_numpy(), rcond=None)[0][2]
_keys = _t[["site", "winter"]].drop_duplicates().to_numpy()
_rng = _np.random.default_rng(1)
_bs = [_coef(pd.concat([_t[(_t["site"] == a) & (_t["winter"] == b)] for a, b in _keys[_rng.integers(0, len(_keys), len(_keys))]]))
       for _ in range(1000)]
thick_model = {"k": stefan_k, "snow_coef": float(_coef(_t)), "ci": [float(x) for x in _np.percentile(_bs, [2.5, 97.5])],
               "n": len(_t), "n_winters": int(len(_keys))}
thick_rows = [[r.site, r.winter, r.date, round(r.ice, 1), None if r.snow_ice is None or pd.isna(r.snow_ice) else round(r.snow_ice, 1),
               round(r.land_snow, 1), round(r.fdd, 0), round(r.resid, 1)] for r in _t.itertuples()]

# ---- modelled black / white ice (ice_model.py) ----
import json as _json
MD = os.path.join("data", "model")
white_rows, white_cal = [], None
if os.path.exists(os.path.join(MD, "ice_model_summary.csv")):
    _ws = pd.read_csv(os.path.join(MD, "ice_model_summary.csv"))
    _wv = pd.read_csv(os.path.join(MD, "ice_model_validation.csv"))
    _nmax = _wv.groupby(["site", "winter"])["neon_cm"].max()
    for r in _ws.itertuples():
        nm = _nmax.get((r.site, r.winter))
        white_rows.append([r.site, int(r.winter), r.max_day, r.max_black_cm, r.max_white_cm, r.white_frac_at_max,
                           r.white_frac_lo, r.white_frac_hi, None if nm is None or pd.isna(nm) else float(nm),
                           r.max_white_flood_cm, r.max_white_slush_cm, r.rain_on_ice_mm])
    # freeze-thaw days (min < 0 < max at UNDE) from Sentinel-2 ice-on to the day of thickest modelled ice
    _ad = air_all.assign(d=pd.to_datetime(air_all["day"]))
    ft_season = []
    for r in _ws.itertuples():
        on = _on.get((r.site, int(r.winter))) if "_on" in globals() else None
        if not on:
            continue
        q = _ad[(_ad["d"] >= pd.Timestamp(on)) & (_ad["d"] <= pd.Timestamp(r.max_day))]
        ft = int(((q["min"] < 0) & (q["max"] > 0)).sum())
        ft_season.append([r.site, int(r.winter), ft, len(q), round(ft / len(q), 3) if len(q) else None])
    _f = pd.DataFrame(ft_season, columns=["site", "winter", "ft", "n", "share"]).merge(
        _ws[["site", "winter", "white_frac_at_max"]], on=["site", "winter"])
    _f["share_pct"] = 100 * _f["share"]          # plotted as % of days
    for key, xc in (("wft", "ft"), ("wfts", "share_pct")):
        for site, g in _f.groupby("site"):
            rr = _st.linregress(g[xc].astype(float), 100 * g["white_frac_at_max"].astype(float))
            ice_fits[f"{key}|{site}"] = {"b": rr.slope, "a0": rr.intercept, "r": rr.rvalue, "p": rr.pvalue, "n": len(g)}
    white_cal = _json.load(open(os.path.join(MD, "ice_model_calibration.json")))
    white_cal = {k: white_cal.get(k) for k in ("rho_s", "h_air", "f_w", "drain", "f_keep", "refreeze", "ddf_snow", "rmse", "bias", "r",
                                              "n_ensemble", "snow_ratio", "ntl_total_rmse", "ntl_white_rmse")}
    _nv = os.path.join(MD, "ntl_ice_validation_stats.json")
    if os.path.exists(_nv):   # held-out NTL-LTER winters (validate_ice_ntl.py)
        _h = _json.load(open(_nv))["runs"].get("minocqua+offset [held-out]")
        if _h:
            white_cal["ntl"] = {k: {kk: round(_h[k][kk], 3) for kk in ("n", "bias", "rmse", "r", "obs_mean", "mod_mean")}
                                for k in ("total", "white", "black", "snow", "wf")} | {"winters": _h["winters"]}

# ---- long-term freeze-thaw days at Minocqua (NOAA COOP, since 1903) ----
ft_long, ft_long_stats = [], None
_tf = os.path.join("data", "noaa", "USC00475516_temp.csv")
if os.path.exists(_tf):
    from scipy import stats as _st2
    _m = pd.read_csv(_tf, parse_dates=["DATE"]).dropna(subset=["TMAX", "TMIN"])
    _m = _m[_m["DATE"].dt.month.isin([12, 1, 2, 3])].copy()
    _m["winter"] = _m["DATE"].dt.year + (_m["DATE"].dt.month == 12).astype(int)
    _g = _m.groupby("winter").agg(n=("TMAX", "size"),
                                  ft=("TMAX", lambda s_: int(((_m.loc[s_.index, "TMIN"] < 0) & (s_ > 0)).sum())),
                                  tmean=("TMAX", lambda s_: float(((s_ + _m.loc[s_.index, "TMIN"]) / 2).mean())))
    _g = _g[_g["n"] >= 110]                                    # complete winters only
    _g["ft121"] = _g["ft"] / _g["n"] * 121                     # per 121-day Dec-Mar season
    _roll = _g["ft121"].reindex(range(_g.index.min(), _g.index.max() + 1)).rolling(11, center=True, min_periods=8).mean()
    ts = _st2.theilslopes(_g["ft121"], _g.index); kt = _st2.kendalltau(_g.index, _g["ft121"])
    tt = _st2.theilslopes(_g["tmean"], _g.index); ktt = _st2.kendalltau(_g.index, _g["tmean"])
    ft_long = [[int(w), int(r.ft), int(r.n), round(float(r.ft121), 1), round(float(r.tmean), 2),
                None if pd.isna(_roll.get(w)) else round(float(_roll.get(w)), 1)] for w, r in _g.iterrows()]
    ft_long_stats = {"slope": ts.slope, "lo": ts.low_slope, "hi": ts.high_slope, "intercept": ts.intercept,
                     "tau": kt.statistic, "p": kt.pvalue, "n": len(_g), "mean": float(_g["ft121"].mean()),
                     "t_slope": tt.slope, "t_p": ktt.pvalue}

# ---- winter warming: homogenized county series vs raw stations vs global ----
import glob as _glob
warm = None
_RD = os.path.join("data", "noaa", "regional", "results")
if os.path.exists(os.path.join(_RD, "county_WI-125_DecMar.json")):
    from scipy import stats as _st3

    def _trend(sr, a=1951):
        q = sr[sr.index >= a].dropna()
        t = _st3.theilslopes(q.values, q.index)
        return {"slope": t.slope * 100, "lo": t.low_slope * 100, "hi": t.high_slope * 100, "intercept": t.intercept,
                "p": _st3.kendalltau(q.index, q.values).pvalue, "n": len(q), "start": int(q.index.min()), "end": int(q.index.max())}

    def _county(code):
        j = _json.load(open(os.path.join(_RD, f"county_{code}_DecMar.json")))
        return j["description"]["title"].split(" December")[0], pd.Series(
            {int(k[:4]): (v["value"] - 32) * 5 / 9 for k, v in j["data"].items()}).sort_index()

    def _station(path, min_days=90):
        d = pd.read_csv(path, parse_dates=["DATE"]).dropna(subset=["TMAX", "TMIN"])
        d = d[d["DATE"].dt.month.isin([12, 1, 2, 3])].copy()
        d["w"] = d["DATE"].dt.year + (d["DATE"].dt.month == 12).astype(int)
        d["t"] = (d["TMAX"] + d["TMIN"]) / 2
        g = d.groupby("w").agg(n=("t", "size"), t=("t", "mean"))
        name = d["NAME"].iloc[0] if "NAME" in d else "MINOCQUA, WI US"
        return name.replace(", WI US", "").replace(", MI US", ", MI").title(), g[g["n"] >= min_days]["t"]

    vil_name, vilas = _county("WI-125")
    _, mino = _station(os.path.join("data", "noaa", "USC00475516_temp.csv"), 110)
    bars = []
    for code in ("WI-125", "WI-085", "WI-051", "MI-053"):
        nm, sr = _county(code)
        bars.append({"label": nm.replace(" County", " Co.") + " (homogenized)", "kind": "homog", **_trend(sr)})
    raw_tr = []
    for f in sorted(_glob.glob(os.path.join("data", "noaa", "regional", "US*.csv"))):
        nm, sr = _station(f)
        if len(sr[sr.index >= 1951]) >= 55:
            raw_tr.append((nm, _trend(sr)))
    for nm, t in sorted(raw_tr, key=lambda x: -x[1]["slope"]):
        bars.append({"label": nm + " (raw station)", "kind": "raw", **t})
    for fname, lab in (("nhem_land_DJF", "Northern Hemisphere land"), ("global_land_ocean_DJF", "Global land + ocean")):
        fp = os.path.join("data", "noaa", "other_sites", f"{fname}.json")
        if os.path.exists(fp):
            j = _json.load(open(fp))
            sr = pd.Series({int(k): v["departure"] for k, v in j["data"].items()}).sort_index()
            bars.append({"label": lab + " (Dec–Feb)", "kind": "global", **_trend(sr)})
    _diff = (mino - vilas).dropna()
    warm = {"vilas": [[int(w), round(float(v), 2)] for w, v in vilas.items()],
            "mino": [[int(w), round(float(v), 2)] for w, v in mino.items()],
            "vilasTrend51": _trend(vilas, 1951), "vilasTrend1896": _trend(vilas, 1896), "minoTrend51": _trend(mino, 1951),
            "diff": [[int(w), round(float(v), 2)] for w, v in _diff.items()],
            "diffDecade": {int(k): round(float(v), 2) for k, v in _diff.groupby((_diff.index // 10) * 10).mean().items()},
            "r": float(pd.concat([mino, vilas], axis=1).dropna().corr().iloc[0, 1]),
            "bars": bars}

# ---- homogenized freeze-thaw days (nClimGrid-Daily, scaled; Vilas County average) ----
ft_homog, ft_homog_stats = [], None
_nf = os.path.join("data", "noaa", "nclimgrid_daily_counties.csv")
if os.path.exists(_nf):
    from scipy import stats as _st4
    _c = pd.read_csv(_nf, dtype={"fips": str}, parse_dates=["date"])
    _c = _c[_c["fips"] == "55125"].copy()
    _c = _c[(_c["tmax"] > -999) & (_c["tmin"] > -999)]                 # drop NOAA missing-value codes
    _c["w"] = _c["date"].dt.year + (_c["date"].dt.month == 12).astype(int)
    _c["ft"] = (_c["tmin"] < 0) & (_c["tmax"] > 0)
    _h = _c.groupby("w").agg(n=("ft", "size"), ft=("ft", "sum"), tavg=("tavg", "mean"))
    _h = _h[_h["n"] >= 115]
    _h.index = _h.index.astype(int)
    _h["ft121"] = _h["ft"] / _h["n"] * 121
    _hr = _h["ft121"].reindex(range(_h.index.min(), _h.index.max() + 1)).rolling(11, center=True, min_periods=8).mean()
    t = _st4.theilslopes(_h["ft121"], _h.index); k = _st4.kendalltau(_h.index, _h["ft121"])
    ft_homog = [[int(w), int(r.ft), int(r.n), round(float(r.ft121), 1), round(float(r.tavg), 2),
                 None if pd.isna(_hr.get(w)) else round(float(_hr.get(w)), 1)] for w, r in _h.iterrows()]
    _dec = _h["ft121"].groupby((_h.index // 10) * 10).mean()
    ft_homog_stats = {"slope": t.slope, "lo": t.low_slope, "hi": t.high_slope, "intercept": t.intercept, "tau": k.statistic,
                      "p": k.pvalue, "n": len(_h), "start": int(_h.index.min()), "end": int(_h.index.max()),
                      "first_dec": [int(_dec.index[0]), round(float(_dec.iloc[0]), 1)],
                      "last_dec": [int(_dec.index[-1]), round(float(_dec.iloc[-1]), 1)]}

# ---- algae: spring phytoplankton C:N vs the preceding winter's white ice (algae_vs_ice.py) ----
algae = None
_af = os.path.join("data", "algae", "algae_season_summary.csv")
if os.path.exists(_af):
    from scipy import stats as _st5
    _a = pd.read_csv(_af)
    _ph = _a[(_a["type"] == "phytoplankton") & (_a["season"] == "spring")]
    _q = _ph.dropna(subset=["CN_molar", "white_frac"]).copy()
    fits = {}
    for site, g in _q.groupby("siteID"):
        sp = _st5.spearmanr(g["white_frac"], g["CN_molar"]); lr = _st5.linregress(g["white_frac"], g["CN_molar"])
        fits[site] = {"rho": sp.statistic, "p": sp.pvalue, "n": len(g), "b": lr.slope, "a0": lr.intercept}

    def _pooled(z):
        z = z.copy()
        for c in ("CN_molar", "white_frac"):
            z[c + "_c"] = z[c] - z.groupby("siteID")[c].transform("mean")
        r = _st5.spearmanr(z["white_frac_c"], z["CN_molar_c"])
        return {"rho": r.statistic, "p": r.pvalue, "n": len(z)}
    _R = pd.read_csv(os.path.join("data", "algae", "algae_ice_correlations.csv"))
    algae = {"pts": [[r.siteID, int(r.year), r.date[:10], round(float(r.CN_molar), 2), round(float(r.white_frac), 3),
                      None if pd.isna(r.snow_decmar_cm) else round(float(r.snow_decmar_cm), 1)] for r in _q.itertuples()],
             "fits": fits, "pooled": _pooled(_q), "pooled_pre2024": _pooled(_q[_q["year"] <= 2023]),
             "series": [[r.siteID, int(r.year), round(float(r.CN_molar), 2)] for r in _ph.dropna(subset=["CN_molar"]).itertuples()],
             "screen": {"n_tests": len(_R), "p05": int((_R["p"] < 0.05).sum()), "q10": int((_R["q_fdr"] < 0.10).sum())}}

# ---- water chemistry: under-ice vs open water (chem_vs_ice.py) ----
chem = None
_cf = os.path.join("data", "chemistry", "chem_tests.csv")
if os.path.exists(_cf):
    _ct = pd.read_csv(_cf)
    _u = _ct[_ct["test"] == "under-ice vs open water"]
    _lw = _ct[_ct["test"] == "late-winter vs ice"]
    _sp = _ct[_ct["test"].str.startswith("spring nutrients")]
    chem = {"ratios": [[r.site, r.var, float(r.under_ice_median), float(r.open_median), float(r.p), float(r.q_fdr), str(r.n)]
                       for r in _u.itertuples()],
            "lateWinter": {"n": len(_lw), "p05": int((_lw["p"] < 0.05).sum())},
            "springTP": {k: float(v) for k, v in _sp[_sp["var"] == "TP"][["rho", "p", "n"]].iloc[0].items()} if (_sp["var"] == "TP").any() else None}

# ---- lakeshore camera ice dates (camera_ice.py) ----
cam = None
_cv = os.path.join("data", "camera", "camera_vs_s2_dates.csv")
if os.path.exists(_cv):
    _c = pd.read_csv(_cv)
    _c = _c[_c["winter"] <= _c["winter"].max() - 1] if _c["cam_ice_off"].iloc[-1:].isna().all() else _c
    _c = _c.dropna(subset=["s2_ice_on", "s2_ice_off"], how="all")
    cam = {"dates": [[r.site, int(r.winter), r.cam_ice_on if isinstance(r.cam_ice_on, str) else None,
                      r.cam_ice_off if isinstance(r.cam_ice_off, str) else None] for r in _c.itertuples()],
           "on": {"n": int(_c["diff_on_days"].notna().sum()), "med": float(_c["diff_on_days"].abs().median()),
                  "w7": int((_c["diff_on_days"].abs() <= 7).sum())},
           "off": {"n": int(_c["diff_off_days"].notna().sum()), "med": float(_c["diff_off_days"].abs().median()),
                   "w7": int((_c["diff_off_days"].abs() <= 7).sum())}}
    _log = os.path.join("data", "camera", "run.log")
    import re as _re
    _acc = _re.findall(r"accuracy vs Sentinel-2 labels: ([0-9.]+) on (\d+) days", open(_log).read()) if os.path.exists(_log) else []
    cam["acc"] = [float(_acc[-1][0]), int(_acc[-1][1])] if _acc else None

# ---- land-water coupling: light budget + district lake inventory ----
landscape = None
_li = os.path.join("data", "landscape", "lake_inventory.csv")
if os.path.exists(_li):
    _L = pd.read_csv(_li).dropna(subset=["light_limitation_index"])
    landscape = {"lakes": [[round(r.lon, 3), round(r.lat, 3), round(r.area_ha), round(r.light_limitation_index, 2),
                            round(r.z_colour, 1), round(r.z_shelter, 1), round(r.z_smallfetch, 1), r.name if isinstance(r.name, str) else ""]
                           for r in _L.itertuples()]}
_lt = os.path.join("data", "model", "underice_light_index.csv")
if os.path.exists(_lt):
    _T = pd.read_csv(_lt)
    landscape = landscape or {}
    landscape["light"] = [[r.site, int(r.winter), round(r.T_ice * 100, 1), int(r.open_days)] for r in _T.itertuples()]
# NTL-LTER independent test of the Sentinel-2 method
ntl = None
_nv = os.path.join("data", "ntl", "ntl_validation.csv")
if os.path.exists(_nv):
    _V = pd.read_csv(_nv)
    from scipy.stats import wilcoxon as _wx
    ntl = {}
    for k in ("on", "off"):
        q = _V[[f"err_{k}", f"scl_err_{k}"]].dropna()
        ntl[k] = {"n": len(q), "mae": float(q[f"err_{k}"].abs().mean()), "scl_mae": float(q[f"scl_err_{k}"].abs().mean()),
                  "w7": int((q[f"err_{k}"].abs() <= 7).sum()), "scl_w7": int((q[f"scl_err_{k}"].abs() <= 7).sum()),
                  "bias": float(q[f"err_{k}"].mean()), "scl_bias": float(q[f"scl_err_{k}"].mean()),
                  "better": int((q[f"err_{k}"].abs() < q[f"scl_err_{k}"].abs()).sum()), "worse": int((q[f"err_{k}"].abs() > q[f"scl_err_{k}"].abs()).sum()),
                  "p": float(_wx(q[f"err_{k}"].abs(), q[f"scl_err_{k}"].abs()).pvalue)}
    ntl["lakes"] = int(_V["site"].nunique()); ntl["winters"] = f"{int(_V['winter'].min())}–{int(_V['winter'].max())}"

# ---- riparian forest, water isotopes, surface-water microbes (extra_products.py) ----
extra = None
_X = os.path.join("data", "extra_tidy")
if os.path.exists(os.path.join(_X, "riparian_summary.json")):
    extra = {"rip": json.load(open(os.path.join(_X, "riparian_summary.json")))}
    _iso = os.path.join(_X, "isotopes.csv")
    if os.path.exists(_iso):
        _I = pd.read_csv(_iso)
        extra["iso"] = [[r.siteID, 1 if r.type == "lake" else 0, r.loc, r.date, round(r.d18OWater, 2), round(r.d2HWater, 1),
                         1 if r.ice == "under-ice" else 0] for r in _I.itertuples()]
        extra["isoStats"] = json.load(open(os.path.join(_X, "isotope_stats.json")))
    _Q = pd.read_csv(os.path.join(_X, "microbe_qpcr.csv"))
    extra["qpcr"] = [[r.siteID, r.loc, str(r.date)[:10], r.targetGene, float(f"{r.meanCopyNumber:.3g}"), 1 if r.ice == "under-ice" else 0]
                     for r in _Q.itertuples()]
    extra["qpcrTests"] = pd.read_csv(os.path.join(_X, "microbe_qpcr_tests.csv")).round(4).to_dict("records")
    _tr = os.path.join(_X, "microbe_qpcr_trends.csv")
    extra["qpcrTrends"] = pd.read_csv(_tr).round(6).to_dict("records") if os.path.exists(_tr) else []
    _S = pd.read_csv(os.path.join(_X, "sequencing_inventory.csv"))
    _S = _S.groupby(["siteID", "date", "kind", "ice"], as_index=False).agg(n=("dnaSampleID", "size"), reads=("reads", "median"),
                                                                       ok=("qaqcStatus", lambda x: int((x == "Pass").sum())))
    extra["seq"] = [[r.siteID, str(r.date)[:10], r.kind, 1 if r.ice == "under-ice" else 0, int(r.n),
                     int(r.reads) if r.reads == r.reads else None, int(r.ok)] for r in _S.itertuples()]

# ---- deaths through the ice: modelled ice and weather on the day (fatality_ice.py, fatality_normals.py, fatality_warmth.py) ----
deaths = None
_F = os.path.join("data", "ice_fatalities")
if os.path.exists(os.path.join(_F, "warmth_tests.json")):
    _d = pd.read_csv(os.path.join(_F, "ice_fatalities_2015_2026.csv"))
    _u = _d[_d["white_ice_flag"] != "not possible"]
    _hist = lambda q: np.histogram(q["total_ice_cm"], np.arange(0, 66, 5), weights=q["deaths"])[0].astype(int).tolist()
    _an = pd.read_csv(os.path.join(_F, "warmth_before_deaths.csv"))["t7_anomaly_C"]
    deaths = {"incidents": len(_d), "deaths": int(_d["deaths"].sum()), "byState": _d.groupby("state")["deaths"].sum().astype(int).to_dict(),
              "modelled": len(_u), "modelledDeaths": int(_u["deaths"].sum()), "flags": _d["white_ice_flag"].value_counts().to_dict(),
              "vehicleDeaths": int(_d.loc[_d["vehicle"] == "yes", "deaths"].sum()), "footDeaths": int(_d.loc[_d["vehicle"] == "no", "deaths"].sum()),
              "hazard": int(_d["local_hazard"].notna().sum()),
              "medianTotal": float(_u["total_ice_cm"].repeat(_u["deaths"]).median()),
              "thick": {"usable": _hist(_u[_u["white_ice_flag"] == "usable"]), "approx": _hist(_u[_u["white_ice_flag"] == "approximate"])},
              "share": pd.read_csv(os.path.join(_F, "deaths_by_white_ice_fraction_vs_normal.csv")).values.tolist(),
              "anom": np.histogram(_an, np.arange(-14, 15, 2))[0].astype(int).tolist(), "warmer": int((_an >= 0).sum()),
              "warm": json.load(open(os.path.join(_F, "warmth_tests.json"))), "normal": json.load(open(os.path.join(_F, "ice_vs_normal.json"))),
              "test": json.load(open(os.path.join(_F, "white_ice_method_test.json")))}

# ---- ice-on / ice-off dates by year: NTL-LTER observers since 1982, Sentinel-2 at CRAM and LIRO ----
phen = None
if os.path.exists(os.path.join("data", "ntl32_v10.csv")):
    from scipy import stats as _st9
    _p = pd.read_csv(os.path.join("data", "ntl32_v10.csv"))[["lakeid", "year", "ice_on", "ice_off"]]
    _q = pd.read_csv(os.path.join("data", "sentinel2", "ice_dates.csv"))[["site", "winter", "ice_on", "ice_off"]]
    _q.columns = _p.columns
    def _days(d, c):     # days since 1 October of the winter's first year
        return (pd.to_datetime(d[c]) - pd.to_datetime((d["year"] - 1).astype(str) + "-10-01")).dt.days
    phen = {"lakes": {}, "stats": {}, "mean": {}}
    for _d in (_p, _q):
        for c in ("ice_on", "ice_off"):
            _d[c + "_d"] = _days(_d, c)
        for k, g in _d.groupby("lakeid"):
            phen["lakes"][k] = [[int(r.year), None if pd.isna(r.ice_on_d) else int(r.ice_on_d), None if pd.isna(r.ice_off_d) else int(r.ice_off_d)] for r in g.sort_values("year").itertuples()]
    _m = _p.groupby("year")[["ice_on_d", "ice_off_d"]].mean()
    _m["dur_d"] = _m["ice_off_d"] - _m["ice_on_d"]
    for c, k in (("ice_on_d", "on"), ("ice_off_d", "off"), ("dur_d", "dur")):
        t = _st9.theilslopes(_m[c], _m.index)
        phen["stats"][k] = {"slope": t[0], "a0": t[1], "lo": t[2], "hi": t[3], "p": _st9.kendalltau(_m.index, _m[c]).pvalue}
        phen["mean"][k] = [[int(y), round(float(v), 1)] for y, v in _m[c].items()]

# ---- ice model vs Little Rock Lake cores (validate_ice_lrl.py) and under-ice algae (underice_algae.py) ----
lrl = uia = None
if os.path.exists(os.path.join("data", "model", "lrl_ice_validation.csv")):
    _l = pd.read_csv(os.path.join("data", "model", "lrl_ice_validation.csv"))
    _l = _l[(_l["shift"] == 0)].dropna(subset=["mod_total"])
    _late = _l[_l["sampledate"].str[5:7].isin(["02", "03"])].groupby("winter")[["obs_white", "mod_white"]].mean()
    lrl = {"rows": _l[["sampledate", "obs_total", "mod_total", "obs_white", "mod_white"]].round(1).values.tolist(),
           "late": [[int(w), round(float(r.obs_white), 1), round(float(r.mod_white), 1)] for w, r in _late.iterrows()],
           "stats": json.load(open(os.path.join("data", "model", "lrl_ice_validation_stats.json")))}
if os.path.exists(os.path.join("data", "model", "underice_algae_pairs.csv")):
    _u = pd.read_csv(os.path.join("data", "model", "underice_algae_pairs.csv"))
    uia = {"rows": _u[["sample_date" if "sample_date" in _u else _u.columns[0], "winter", "whiteice", "avsnow", "blackice", "light_pct", "Green algae", "Cyanobacteria", "Golden algae", "Other", "biovolume"]].values.tolist(),
           "stats": json.load(open(os.path.join("data", "model", "underice_algae_stats.json")))}

# ---- macroinvertebrates (invert_taxonomy.py) and phytoplankton composition (phytoplankton_composition.py) ----
inv = phy = None
if os.path.exists(os.path.join("data", "inverts_tidy", "taxonomy_evaluation.json")):
    inv = json.load(open(os.path.join("data", "inverts_tidy", "taxonomy_evaluation.json")))
if os.path.exists(os.path.join("data", "phytoplankton_tidy", "composition.csv")):
    _c = pd.read_csv(os.path.join("data", "phytoplankton_tidy", "composition.csv"))
    phy = {"groups": list(_c.columns[5:]), "rows": {s: g.drop(columns="siteID").values.tolist() for s, g in _c.groupby("siteID")},
           "stats": json.load(open(os.path.join("data", "phytoplankton_tidy", "evaluation.json")))}

# ---- study-area map (study_map.py), nitrate vs C:N (nitrate_vs_algae.py), nitrifiers (nitrifiers.py, ntl_microbes.py) ----
study_map = ncn = nif = men = refr = None
if os.path.exists(os.path.join("data", "spring_tidy", "refreeze_daily.csv")):  # refreeze_2024.py
    _r = pd.read_csv(os.path.join("data", "spring_tidy", "refreeze_daily.csv"))
    _l, _k = _r[(_r["kind"] == "light") & _r["pct"].notna()], _r[_r["kind"] == "temp"]
    refr = {"light": [[r.site, r.day, int(r.hor_ver), round(r.pct, 1)] for r in _l.itertuples()], "temp": _k[["site", "day", "depth", "v"]].values.tolist(),
            "stats": json.load(open(os.path.join("data", "spring_tidy", "refreeze_2024.json")))}
if os.path.exists(os.path.join("data", "landscape", "study_map.json")):
    study_map = json.load(open(os.path.join("data", "landscape", "study_map.json")))
if os.path.exists(os.path.join("data", "chemistry", "nitrate_vs_algae.csv")):
    _n = pd.read_csv(os.path.join("data", "chemistry", "nitrate_vs_algae.csv")).dropna(subset=["spring_no3", "CN"])
    ncn = {"rows": _n[["siteID", "year", "spring_no3", "spring_lab", "CN"]].round(2).values.tolist(), "tests": json.load(open(os.path.join("data", "chemistry", "nitrate_tests.json")))}
if os.path.exists(os.path.join("data", "microbes_tidy", "nitrifiers.csv")):
    _m = pd.read_csv(os.path.join("data", "microbes_tidy", "nitrifiers.csv"))
    _m = _m[_m["depth"] != "c2"]
    _g = _m.groupby(["siteID", "date"]).agg(v=("nitrosospira", "mean"), ice=("under_ice", "max"), no3=("no3", "mean")).reset_index()
    _w = _g[_g["ice"] & _g["date"].str[5:7].isin(["01", "02"]) & (_g["date"] >= "2020")].assign(y=lambda d: d["date"].str[:4].astype(int)).pivot_table(index="y", columns="siteID", values="v")
    _i = pd.read_csv(os.path.join("data", "sentinel2", "ice_dates.csv")).dropna(subset=["ice_on", "ice_off"])
    nif = {"rows": [[r.siteID, r.date, round(float(r.v), 4), bool(r.ice), None if pd.isna(r.no3) else round(float(r.no3), 1)] for r in _g.itertuples()],
           "mid": [[int(y), round(float(r.CRAM), 4), round(float(r.LIRO), 4)] for y, r in _w.iterrows()],
           "ice": _i[(_i["site"] == "LIRO") & (_i["winter"] >= 2019)][["ice_on", "ice_off"]].values.tolist()}

if os.path.exists(os.path.join("data", "ntl_microbes", "mendota_nitrifiers.csv")):
    _d = pd.read_csv(os.path.join("data", "ntl_microbes", "mendota_nitrifiers.csv"))
    _t = json.load(open(os.path.join("data", "ntl_microbes", "ntl_microbes_tests.json")))
    men = {"rows": _d[["date", "season", "nitrosospira_pct", "nitrotoga_pct"]].values.tolist(),
           "tests": {k: _t[k] for k in ("nitrosospira_pct", "nitrotoga_pct")}}
data = {"studyMap": study_map, "ncn": ncn, "nif": nif, "men": men, "refr": refr, "inv": inv, "phy": phy, "lrl": lrl, "uia": uia, "phen": phen, "deaths": deaths, "extra": extra, "ntl": ntl, "landscape": landscape, "cam": cam, "chem": chem, "algae": algae, "ftHomog": ft_homog, "ftHomogStats": ft_homog_stats, "warm": warm, "ftLong": ft_long, "ftLongStats": ft_long_stats, "ftSeason": ft_season if white_rows else [], "white": white_rows, "whiteCal": white_cal, "thick": thick_rows, "thickModel": thick_model, "snowSeason": snow_season, "iceFits": ice_fits, "airSeason": air_season, "s1": s1_rows, "s2dates": s2_dates, "s2scenes": s2_scenes, "snow": snow_rows, "air": air_rows, "ice": ice_rows, "chain": chain_rows, "par": par_rows, "prof": prof_rows, "gas": gas_rows}
html = open("dashboard_template.html").read().replace("/*__DATA__*/null", json.dumps(data, separators=(",", ":")))
open("winter_under_ice_dashboard.html", "w").write(html)
print("wrote winter_under_ice_dashboard.html", round(len(html) / 1024), "KB")
