#!/usr/bin/env python3
"""Simple daily black-ice / white-ice model for Crampton (CRAM) and Little Rock (LIRO).

NEON measures only TOTAL ice thickness, so white (snow) ice is estimated with a simple
one-dimensional thermodynamic model run from each lake's ice-on date to its ice-off date.
Sources: the black ice / snow ice / snow structure follows Leppäranta (1983, Nordic Hydrology,
"A growth model for black ice, snow ice and snow thickness in subarctic basins"); quasi-steady
conductive growth is Stefan's law (Stefan 1891) with snow and air resistances in series; snow-ice
flooding as in lake-ice models such as CLIMo (Duguay et al. 2003). The on-ice snow fraction,
rain/meltwater slush rules, degree-day melt and the calibration grid are simplifications written
for this project (see lake_ice_research_ideas.md, section 9.7, for details and limitations).

  Snow on ice  tracked as its own snowpack (water equivalent, SWE) from the day of ice-on:
                 SWE += f_keep * daily snowfall (water equivalent); precipitation counts as snow on
                 days with recorded snowfall or a mean air temperature below 0 °C
                 hs = SWE * rho_w / rho_s
               and reduced only by melt, flooding and slush formation. f_keep, the share of gauge
               snowfall that stays on the ice, is calibrated (at most 1). Calibration puts it at 1:
               the shallower snow on lakes than on land (on-ice/land depth ratio ~0.3-0.5 at NEON and
               NTL visits) is explained by snow turning into white ice, not by wind removing it.
               (Until Dec 2026 hs was the on-ice/land depth ratio x land snow depth minus snow already used. When the land
               pack settled, that difference fell to zero while snow was still on the ice, which
               starved the model of insulation and flooding: too much black ice, too little white.)
  Black ice    grows from below when T < 0 °C:
                 dh/dt = k_i (T_f - T) / (rho_i L (h + (k_i/k_s) hs + k_i/H))
               so snow insulation slows it.
  White ice    when the snow load pushes the ice surface below water level
               (rho_s hs > (rho_w - rho_i) h), the flooded snow freezes into white ice:
                 d = (rho_s hs - (rho_w - rho_i) h) / (rho_s + rho_w - rho_i)
               d moves from the snow layer to the white-ice layer.
  Rain & melt  all other precipitation is rain. Rain and snowmelt water are held in
               the snowpack; on bare ice a share (DRAIN, calibrated) is lost through cracks and only a
               thin film stays. Ice melts from the top (slush ice, then flood ice, then black ice).
  Refreeze     when it turns cold again, held water refreezes (DDF_REFREEZE per °C below 0): it
               saturates the snow and turns it into slush (white) ice, and any water beyond the
               snow's pore space freezes as superimposed ice on top. Both count as white ice.

Air temperature: UNDE tower daily mean (gaps linearly interpolated). Precipitation: NOAA station
daily PRCP. White ice is reported by origin: snow-load flooding vs refrozen rain/meltwater (slush).

Calibration (joint): a grid over snow density, surface heat transfer, water-to-ice heat flux, drainage,
f_keep, the refreeze rate and the snowmelt rate minimises  RMSE(NEON total ice) + RMSE(NTL total ice) + RMSE(NTL white ice),  where the
NTL terms use only EVEN winters of the NTL-LTER cores (knb-lter-ntl.34; see validate_ice_ntl.py);
odd winters are held out for validation. NTL lakes are forced with Minocqua station temperature
shifted to the UNDE level. Parameter sets within 15% of the best score form the uncertainty ensemble.

Run with the project venv:  .venv/bin/python ice_model.py   (then validate_ice_ntl.py)
Outputs (data/model/): ice_model_daily.csv, ice_model_summary.csv, ice_model_validation.csv,
ice_model_calibration.json
"""
import os

import numpy as np
import pandas as pd

D, OUT = os.path.join("data", "winter_tidy"), os.path.join("data", "model")
# physical constants
K_I, RHO_I, RHO_W, L_F = 2.2, 917.0, 1000.0, 3.34e5   # ice conductivity W/m/K, densities kg/m3, latent heat J/kg
RHO_S = 300.0                                          # snow density on lake ice, kg/m3 (calibrated)
K_S = 2.85e-6 * RHO_S ** 2                             # snow conductivity, Abels (1892) density relation; ~0.26 W/m/K at 300 kg/m3
H_AIR = 10.0                                           # surface heat transfer coefficient, W/m2/K (calibrated)
F_KEEP = 1.0                                           # share of gauge snowfall that stays on the ice (calibrated, <= 1)
DDF_SNOW, DDF_ICE = 0.004, 0.0015                      # melt, m per °C per day (snow: calibrated)
H0 = 0.02                                              # ice thickness at the ice-on date, m
F_W = 12.0                                             # heat flux from water to ice, W/m2 (calibrated)
DRAIN = 0.5                                            # share of rain/meltwater on bare ice lost through cracks (calibrated)
DDF_REFREEZE = 0.002                                   # liquid water refrozen, m w.e. per °C below 0 per day (calibrated)
COLS = ["site", "winter", "day", "air_t", "snow_on_ice_cm", "black_cm", "white_cm", "white_flood_cm", "white_slush_cm", "rain_mm"]


def snow_ratio():
    """Median NEON snow-on-ice / NOAA land snow depth, per lake."""
    ice = pd.read_csv(os.path.join(D, "ice_snow.csv"))
    ice["day"] = pd.to_datetime(ice["date"], utc=True).dt.strftime("%Y-%m-%d")
    sn = pd.read_csv(os.path.join(D, "snow_daily.csv"))
    m = ice.merge(sn, left_on=["site", "day"], right_on=["lake", "day"]).dropna(subset=["snowThickness"])
    m = m[m["snow_depth_cm"] > 0]
    return (m["snowThickness"] * 100 / m["snow_depth_cm"]).groupby(m["site"]).median().to_dict()


def forcing(on, off, air, met):
    """Daily air temperature and precipitation split into snow and rain (m water).
    Phase: snow on days with recorded snowfall, or with mean air temperature below 0 °C; otherwise rain.
    If the gauge missed the water but snowfall was measured, SWE = snowfall / 10."""
    days = pd.date_range(on, off, freq="D")
    T = air.reindex(days).interpolate(limit_direction="both").to_numpy()
    P = met["precip_mm"].reindex(days).to_numpy() / 1000                   # m water
    SF = met["snowfall_cm"].reindex(days).to_numpy() / 100 if "snowfall_cm" in met else np.full(len(days), np.nan)
    snowy = (SF > 0) | (T < 0)
    P = np.where(np.isnan(P), 0.0, P)
    P = np.where((SF > 0) & (P == 0), SF / 10, P)
    return days, T, np.column_stack([np.where(snowy, P, 0.0), np.where(snowy, 0.0, P)])


def simulate(T, P, f, fw, drain):
    """P: (n, 2) snow and rain in m water."""
    """Daily state arrays (m): snow depth, black ice, flood white ice, slush white ice, rain."""
    n = len(T)
    out = np.zeros((n, 5))
    hb, swe, lw = H0, 0.0, 0.0                  # black ice, on-ice snow water equivalent, liquid water held (m w.e.)
    hw_flood, hw_slush = 0.0, 0.0               # white ice by origin: snow-load flooding / refrozen rain+meltwater
    porosity = 1 - RHO_S / RHO_I                # pore space in the snowpack that water can fill
    s2w = RHO_S / RHO_W                         # snow depth -> water equivalent
    fs = f * F_KEEP                             # share of gauge snowfall kept on the ice (f: optional per-lake factor, 1 by default)
    for i in range(n):
        t, sf, p = T[i], P[i, 0], P[i, 1]
        swe += fs * sf                                # snowfall reaching (and staying on) the ice
        if t < 0:
            lw += p                                   # (rare) rain on a freezing day joins the held water
            hs = swe / s2w
            h = hb + hw_flood + hw_slush
            q = K_I * (0 - t) / (h + (K_I / K_S) * hs + K_I / H_AIR)     # conductive heat loss, W/m2
            hb = max(0.0, hb + 86400 * (q - fw) / (RHO_I * L_F))
            # refreeze liquid water (rain/meltwater held in snow or pooled on the ice)
            rf = min(lw, DDF_REFREEZE * (0 - t))
            if rf > 0:
                lw -= rf
                wet = min(hs, rf / porosity)          # snow layer saturated by that water -> slush ice
                hw_slush += wet; swe -= wet * s2w; hs -= wet
                left = rf - wet * porosity            # water beyond the snow's pore space freezes as superimposed ice
                hw_slush += max(0.0, left) * RHO_W / RHO_I
        else:
            hs = swe / s2w
            hb = max(0.0, hb - 86400 * fw / (RHO_I * L_F))              # water heat still melts from below
            melt = DDF_SNOW * t
            m_s = min(hs, melt); swe -= m_s * s2w; hs -= m_s
            water_in = m_s * s2w + p                  # snowmelt + rain
            # water held: snow keeps it; on bare ice part of it drains through cracks
            lw += water_in * ((1 - drain) if hs <= 0.005 else 1.0)
            if hs <= 0.005:                           # no snow left: pooled water beyond a thin film drains too
                lw = min(lw, 0.02)
            ice_melt = DDF_ICE * t * (1 - m_s / melt if melt > 0 else 1)
            m_w = min(hw_slush, ice_melt); hw_slush -= m_w; rest = ice_melt - m_w
            m_f = min(hw_flood, rest); hw_flood -= m_f; rest -= m_f
            hb = max(0.0, hb - rest)
        swe = max(0.0, swe)
        hs = swe / s2w
        h = hb + hw_flood + hw_slush
        if RHO_S * hs > (RHO_W - RHO_I) * h:          # flooding by snow load -> white ice
            dd = (RHO_S * hs - (RHO_W - RHO_I) * h) / (RHO_S + RHO_W - RHO_I)
            hw_flood += dd; swe -= dd * s2w; hs -= dd
        out[i] = (hs, hb, hw_flood, hw_slush, p)
    return out


def to_rows(site, winter, days, T, out):
    return [(site, winter, d.strftime("%Y-%m-%d"), round(t, 2), round(o[0] * 100, 1), round(o[1] * 100, 1),
             round((o[2] + o[3]) * 100, 1), round(o[2] * 100, 1), round(o[3] * 100, 1), round(o[4] * 1000, 1))
            for d, t, o in zip(days, T, out)]


def run(site, winter, on, off, air, met, f, fw=None, drain=None):
    """met: DataFrame indexed by date with precip_mm. Returns one row per day (COLS)."""
    days, T, P = forcing(on, off, air, met)
    out = simulate(T, P, f, F_W if fw is None else fw, DRAIN if drain is None else drain)
    return to_rows(site, winter, days, T, out)


def set_params(rho_s, h_air, f_keep=None, refreeze=None, ddf_snow=None):
    global RHO_S, K_S, H_AIR, F_KEEP, DDF_REFREEZE, DDF_SNOW
    RHO_S, K_S, H_AIR = rho_s, 2.85e-6 * rho_s ** 2, h_air
    if f_keep is not None:
        F_KEEP = f_keep
    if refreeze is not None:
        DDF_REFREEZE = refreeze
    if ddf_snow is not None:
        DDF_SNOW = ddf_snow


def run_all(dates, air, lsnow, fw, drain=None):
    rows = []
    for r in dates.itertuples():
        rows += run(r.site, int(r.winter), r.ice_on, r.ice_off, air, lsnow[r.site], 1.0, fw, drain)
    daily = pd.DataFrame(rows, columns=COLS)
    daily["total_cm"] = daily["black_cm"] + daily["white_cm"]
    return daily


def white_frac_at_max(daily):
    return daily.groupby(["site", "winter"]).apply(
        lambda g: g.loc[g["total_cm"].idxmax(), "white_cm"] / max(g["total_cm"].max(), 1e-9), include_groups=False)


class Seasons:
    """Pre-built forcing for a set of lake-winters, with the observation days to score."""

    def __init__(self):
        self.items = []

    def add(self, key, on, off, air, met, f, obs_map):
        """obs_map: {day 'YYYY-MM-DD': row index of the observation table}"""
        days, T, P = forcing(on, off, air, met)
        idx = {d.strftime("%Y-%m-%d"): i for i, d in enumerate(days)}
        pos = [(idx[d], j) for d, j in obs_map.items() if d in idx]
        self.items.append((key, days, T, P, f, pos))

    def predict(self, fw, drain, n_obs):
        """Modelled (total, white, snow) in cm at each observation, NaN where not in season."""
        pred = np.full((n_obs, 3), np.nan)
        for key, days, T, P, f, pos in self.items:
            if not pos:
                continue
            out = simulate(T, P, f, fw, drain)
            for i, j in pos:
                pred[j] = ((out[i, 1] + out[i, 2] + out[i, 3]) * 100, (out[i, 2] + out[i, 3]) * 100, out[i, 0] * 100)
        return pred


def rmse(a, b):
    m = ~(np.isnan(a) | np.isnan(b))
    return float(np.sqrt(np.mean((a[m] - b[m]) ** 2)))


def main():
    import itertools
    import json

    import validate_ice_ntl as V
    os.makedirs(OUT, exist_ok=True)
    air = pd.read_csv(os.path.join(D, "air_temp_daily.csv"))
    air = air.assign(d=pd.to_datetime(air["day"])).set_index("d")["mean"]
    sn = pd.read_csv(os.path.join(D, "snow_daily.csv"))
    lsnow = {s: sn[sn["lake"] == s].assign(d=lambda x: pd.to_datetime(x["day"])).set_index("d")[["snow_depth_cm", "snowfall_cm", "precip_mm"]]
             for s in sn["lake"].unique()}
    dates = pd.read_csv(os.path.join("data", "sentinel2", "ice_dates.csv")).dropna(subset=["ice_on", "ice_off"])
    ratios = snow_ratio()
    print("observed NEON snow-on-ice / land depth ratio (reported only):", {k: round(v, 2) for k, v in ratios.items()})
    neon = pd.read_csv(os.path.join(D, "ice_snow.csv"))
    neon["day"] = pd.to_datetime(neon["date"], utc=True).dt.strftime("%Y-%m-%d")
    neon = neon.dropna(subset=["iceThickness"]).reset_index(drop=True)

    # NEON seasons (UNDE temperature) scored on total ice
    S_neon = Seasons()
    for r in dates.itertuples():
        o = neon[(neon.site == r.site) & (neon.winter == r.winter)]
        S_neon.add((r.site, r.winter), r.ice_on, r.ice_off, air, lsnow[r.site], 1.0,
                   {d: j for j, d in zip(o.index, o.day)})
    # NTL-LTER even winters (calibration half), Minocqua temperature shifted to the UNDE level
    obs, ndates, nmet, mtemp, _, offset = V.load()
    nratio = V.snow_ratios(obs, nmet)
    obs = obs.dropna(subset=["totice", "whiteice"]).reset_index(drop=True)
    cal_obs = obs[obs.winter % 2 == 0].reset_index(drop=True)
    S_ntl = Seasons()
    for r in ndates.itertuples():
        if r.winter % 2:
            continue
        o = cal_obs[(cal_obs.lakeid == r.site) & (cal_obs.winter == r.winter)]
        if o.empty:
            continue
        S_ntl.add((r.site, r.winter), r.ice_on, r.ice_off, mtemp + offset, nmet, 1.0,
                  {d: j for j, d in zip(o.index, o.day)})
    print(f"calibration data: {len(neon)} NEON total-ice visits, {len(cal_obs)} NTL cores from even winters")

    grid = []
    neon_obs = neon["iceThickness"].to_numpy() * 100
    for rho, h, fw, dr, fsc, rfz, ddf in itertools.product([300, 350], [5, 10], [8, 12, 16], [0.25, 0.5], [0.6, 0.8, 1.0],
                                                           [0.002, 0.004], [0.002, 0.004]):
        set_params(rho, h, fsc, rfz, ddf)
        pn = S_neon.predict(fw, dr, len(neon))
        pt = S_ntl.predict(fw, dr, len(cal_obs))
        e = pn[:, 0] - neon_obs
        m = ~np.isnan(e)
        g = {"rho_s": rho, "h_air": h, "f_w": fw, "drain": dr, "f_keep": fsc, "refreeze": rfz, "ddf_snow": ddf,
             "rmse": float(np.sqrt(np.mean(e[m] ** 2))), "bias": float(e[m].mean()),
             "r": float(np.corrcoef(pn[m, 0], neon_obs[m])[0, 1]),
             "ntl_total_rmse": rmse(pt[:, 0], cal_obs.totice.to_numpy()),
             "ntl_white_rmse": rmse(pt[:, 1], cal_obs.whiteice.to_numpy()),
             "ntl_white_bias": float(np.nanmean(pt[:, 1] - cal_obs.whiteice.to_numpy()))}
        g["score"] = g["rmse"] + g["ntl_total_rmse"] + g["ntl_white_rmse"]
        grid.append(g)
    best = min(grid, key=lambda g: g["score"])
    good = [g for g in grid if g["score"] <= 1.15 * best["score"]]
    print(f"best: rho_s={best['rho_s']} H={best['h_air']} Fw={best['f_w']} drain={best['drain']} f_keep={best['f_keep']} refreeze={best['refreeze']} ddf_snow={best['ddf_snow']}"
          f"  NEON RMSE={best['rmse']:.1f} bias={best['bias']:+.1f} r={best['r']:.2f};"
          f" NTL(cal) total RMSE={best['ntl_total_rmse']:.1f}, white RMSE={best['ntl_white_rmse']:.1f} bias={best['ntl_white_bias']:+.1f};"
          f" {len(good)} parameter sets in ensemble")

    # ensemble white fraction for CRAM/LIRO
    wfs = []
    for g in good:
        set_params(g["rho_s"], g["h_air"], g["f_keep"], g["refreeze"], g["ddf_snow"])
        wfs.append(white_frac_at_max(run_all(dates, air, lsnow, g["f_w"], g["drain"])))
    ens = pd.concat(wfs, axis=1)
    json.dump(best | {"n_ensemble": len(good), "ensemble": good, "snow_ratio": ratios, "ntl_snow_ratio": nratio,
                      "objective": "RMSE(NEON total) + RMSE(NTL total, even winters) + RMSE(NTL white, even winters)",
                      "ntl_temperature": f"Minocqua COOP (Tmax+Tmin)/2 + {offset:.2f} °C (mean winter UNDE - Minocqua)"},
              open(os.path.join(OUT, "ice_model_calibration.json"), "w"), indent=1)

    set_params(best["rho_s"], best["h_air"], best["f_keep"], best["refreeze"], best["ddf_snow"])
    daily = run_all(dates, air, lsnow, best["f_w"], best["drain"])
    daily.to_csv(os.path.join(OUT, "ice_model_daily.csv"), index=False)

    # per-winter summary at the date of maximum total thickness, and on 1 March
    summ = []
    for (site, w), g in daily.groupby(["site", "winter"]):
        mx = g.loc[g["total_cm"].idxmax()]
        m1 = g[g["day"] == f"{w}-03-01"]
        summ.append({"site": site, "winter": w, "max_day": mx["day"], "max_total_cm": mx["total_cm"],
                     "max_black_cm": mx["black_cm"], "max_white_cm": mx["white_cm"],
                     "max_white_flood_cm": mx["white_flood_cm"], "max_white_slush_cm": mx["white_slush_cm"],
                     "rain_on_ice_mm": round(float(g["rain_mm"].sum()), 1),
                     "white_frac_at_max": round(mx["white_cm"] / mx["total_cm"], 3) if mx["total_cm"] else None,
                     "white_frac_lo": round(float(ens.loc[(site, w)].min()), 3),
                     "white_frac_hi": round(float(ens.loc[(site, w)].max()), 3),
                     "mar1_white_frac": round(float(m1["white_cm"].iloc[0] / m1["total_cm"].iloc[0]), 3) if len(m1) and m1["total_cm"].iloc[0] else None})
    pd.DataFrame(summ).to_csv(os.path.join(OUT, "ice_model_summary.csv"), index=False)

    # validation against NEON measured total ice
    v = neon.merge(daily, on=["site", "winter", "day"])
    v["neon_cm"] = v["iceThickness"] * 100
    v["neon_snow_cm"] = v["snowThickness"] * 100
    v[["site", "winter", "day", "neon_cm", "total_cm", "black_cm", "white_cm", "neon_snow_cm", "snow_on_ice_cm"]].to_csv(
        os.path.join(OUT, "ice_model_validation.csv"), index=False)
    err = v["total_cm"] - v["neon_cm"]
    sv = v.dropna(subset=["neon_snow_cm"])
    print(f"NEON total ice: n={len(v)}, bias={err.mean():+.1f} cm, RMSE={np.sqrt((err ** 2).mean()):.1f} cm, "
          f"r={np.corrcoef(v['total_cm'], v['neon_cm'])[0, 1]:.2f};  NEON snow on ice: obs {sv.neon_snow_cm.mean():.1f}, "
          f"model {sv.snow_on_ice_cm.mean():.1f} cm, r={np.corrcoef(sv.snow_on_ice_cm, sv.neon_snow_cm)[0, 1]:.2f}")
    print(pd.DataFrame(summ)[["site", "winter", "max_total_cm", "max_black_cm", "max_white_flood_cm", "max_white_slush_cm",
                              "rain_on_ice_mm", "white_frac_at_max",
                              "white_frac_lo", "white_frac_hi"]].to_string(index=False))


if __name__ == "__main__":
    main()
