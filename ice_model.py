#!/usr/bin/env python3
"""Simple daily black-ice / white-ice model for Crampton (CRAM) and Little Rock (LIRO).

NEON measures only TOTAL ice thickness, so white (snow) ice is estimated with a simple
one-dimensional thermodynamic model run from each lake's Sentinel-2 ice-on date to its ice-off date.
Sources: the black ice / snow ice / snow structure follows Leppäranta (1983, Nordic Hydrology,
"A growth model for black ice, snow ice and snow thickness in subarctic basins"); quasi-steady
conductive growth is Stefan's law (Stefan 1891) with snow and air resistances in series; snow-ice
flooding as in lake-ice models such as CLIMo (Duguay et al. 2003). The on-ice snow fraction,
rain/meltwater slush rules, degree-day melt and the calibration grid are simplifications written
for this project (see lake_ice_research_ideas.md, section 9.7, for details and limitations).

  Snow on ice  hs = f_lake * (snow depth at the lake's NOAA land station) - snow already
               converted to white ice or melted.  f_lake is the median on-ice/land ratio at NEON
               visits (~0.3 CRAM, ~0.5 LIRO): wind leaves less snow on a lake than on land.
  Black ice    grows from below when T < 0 °C:
                 dh/dt = k_i (T_f - T) / (rho_i L (h + (k_i/k_s) hs + k_i/H))
               so snow insulation slows it.
  White ice    when the snow load pushes the ice surface below water level
               (rho_s hs > (rho_w - rho_i) h), the flooded snow freezes into white ice:
                 d = (rho_s hs - (rho_w - rho_i) h) / (rho_s + rho_w - rho_i)
               d moves from the snow layer to the white-ice layer.
  Rain & melt  on days above 0 °C, precipitation is rain. Rain and snowmelt water are held in the
               snowpack; on bare ice a share (DRAIN, calibrated) is lost through cracks and only a thin
               film stays. Ice melts from the top (slush ice, then flood ice, then black ice).
  Refreeze     when it turns cold again, held water refreezes (DDF_REFREEZE per °C below 0): it
               saturates the snow and turns it into slush (white) ice, and any water beyond the
               snow's pore space freezes as superimposed ice on top. Both count as white ice.

Air temperature: UNDE tower daily mean (gaps linearly interpolated). Precipitation: NOAA station
daily PRCP. White ice is reported by origin: snow-load flooding vs refrozen rain/meltwater (slush).
Calibration: snow density, surface heat transfer and water-to-ice heat flux are chosen by grid
search to best match NEON's measured total ice thickness (41 visits). Every parameter set within
15% of the best RMSE is kept as an ensemble; the summary reports the best-fit white-ice fraction
and the ensemble min-max as its uncertainty range. Validation stats: ice_model_calibration.json.

Run with the project venv:  .venv/bin/python ice_model.py
Outputs (data/model/): ice_model_daily.csv, ice_model_summary.csv, ice_model_validation.csv
"""
import os

import numpy as np
import pandas as pd

D, OUT = os.path.join("data", "winter_tidy"), os.path.join("data", "model")
# physical constants
K_I, RHO_I, RHO_W, L_F = 2.2, 917.0, 1000.0, 3.34e5   # ice conductivity W/m/K, densities kg/m3, latent heat J/kg
RHO_S = 300.0                                          # snow density on lake ice, kg/m3
K_S = 2.85e-6 * RHO_S ** 2                             # snow conductivity, Abels (1892) density relation; ~0.26 W/m/K at 300 kg/m3
H_AIR = 10.0                                           # surface heat transfer coefficient, W/m2/K (calibrated)
DDF_SNOW, DDF_ICE = 0.004, 0.0015                      # melt, m per °C per day
H0 = 0.02                                              # ice thickness at the ice-on date, m
F_W = 12.0                                             # heat flux from water to ice, W/m2 (calibrated)
DRAIN = 0.5                                            # share of rain/meltwater on bare ice lost through cracks (calibrated)
DDF_REFREEZE = 0.002                                   # liquid water refrozen, m w.e. per °C below 0 per day


def snow_ratio():
    """Median NEON snow-on-ice / NOAA land snow depth, per lake."""
    ice = pd.read_csv(os.path.join(D, "ice_snow.csv"))
    ice["day"] = pd.to_datetime(ice["date"], utc=True).dt.strftime("%Y-%m-%d")
    sn = pd.read_csv(os.path.join(D, "snow_daily.csv"))
    m = ice.merge(sn, left_on=["site", "day"], right_on=["lake", "day"]).dropna(subset=["snowThickness"])
    m = m[m["snow_depth_cm"] > 0]
    return (m["snowThickness"] * 100 / m["snow_depth_cm"]).groupby(m["site"]).median().to_dict()


def run(site, winter, on, off, air, met, f, fw=None, drain=None):
    """met: DataFrame indexed by date with snow_depth_cm (land) and precip_mm."""
    fw = F_W if fw is None else fw
    drain = DRAIN if drain is None else drain
    days = pd.date_range(on, off, freq="D")
    T = air.reindex(days).interpolate(limit_direction="both").to_numpy()
    S = (met["snow_depth_cm"].reindex(days).interpolate(limit_direction="both").fillna(0).to_numpy() / 100) * f
    P = met["precip_mm"].reindex(days).fillna(0).to_numpy() / 1000          # m water
    hb, used, lw = H0, 0.0, 0.0                 # black ice, snow removed from pack, liquid water held (m w.e.)
    hw_flood, hw_slush = 0.0, 0.0               # white ice by origin: snow-load flooding / refrozen rain+meltwater
    porosity = 1 - RHO_S / RHO_I                # pore space in the snowpack that water can fill
    rows = []
    for d, t, s_land, p in zip(days, T, S, P):
        hs = max(0.0, s_land - used)
        hw = hw_flood + hw_slush
        if t < 0:
            h = hb + hw
            q = K_I * (0 - t) / (h + (K_I / K_S) * hs + K_I / H_AIR)     # conductive heat loss, W/m2
            hb = max(0.0, hb + 86400 * (q - fw) / (RHO_I * L_F))
            # refreeze liquid water (rain/meltwater held in snow or pooled on the ice)
            rf = min(lw, DDF_REFREEZE * (0 - t))
            if rf > 0:
                lw -= rf
                wet = min(hs, rf / porosity)          # snow layer saturated by that water -> slush ice
                hw_slush += wet; used += wet; hs -= wet
                left = rf - wet * porosity            # water beyond the snow's pore space freezes as superimposed ice
                hw_slush += max(0.0, left) * RHO_W / RHO_I
        else:
            hb = max(0.0, hb - 86400 * fw / (RHO_I * L_F))              # water heat still melts from below
            melt = DDF_SNOW * t
            m_s = min(hs, melt); used += m_s; hs -= m_s
            water_in = m_s * RHO_S / RHO_W + p        # snowmelt + rain (precipitation on days above 0 °C is rain)
            # water held: snow keeps it; on bare ice part of it drains through cracks
            lw += water_in * ((1 - drain) if hs <= 0.005 else 1.0)
            if hs <= 0.005:                           # no snow left: pooled water beyond a thin film drains too
                lw = min(lw, 0.02)
            ice_melt = DDF_ICE * t * (1 - m_s / melt if melt > 0 else 1)
            m_w = min(hw_slush, ice_melt); hw_slush -= m_w; rest = ice_melt - m_w
            m_f = min(hw_flood, rest); hw_flood -= m_f; rest -= m_f
            hb = max(0.0, hb - rest)
        h = hb + hw_flood + hw_slush
        if RHO_S * hs > (RHO_W - RHO_I) * h:          # flooding by snow load -> white ice
            dd = (RHO_S * hs - (RHO_W - RHO_I) * h) / (RHO_S + RHO_W - RHO_I)
            hw_flood += dd; used += dd; hs -= dd
        rows.append((site, winter, d.strftime("%Y-%m-%d"), round(t, 2), round(hs * 100, 1),
                     round(hb * 100, 1), round((hw_flood + hw_slush) * 100, 1), round(hw_flood * 100, 1),
                     round(hw_slush * 100, 1), round(p * 1000 if t > 0 else 0, 1)))
    return rows


def set_params(rho_s, h_air):
    global RHO_S, K_S, H_AIR
    RHO_S, K_S, H_AIR = rho_s, 2.85e-6 * rho_s ** 2, h_air


def run_all(dates, air, lsnow, ratios, fw, drain=None):
    rows = []
    for r in dates.itertuples():
        rows += run(r.site, int(r.winter), r.ice_on, r.ice_off, air, lsnow[r.site], ratios[r.site], fw, drain)
    daily = pd.DataFrame(rows, columns=["site", "winter", "day", "air_t", "snow_on_ice_cm", "black_cm", "white_cm",
                                        "white_flood_cm", "white_slush_cm", "rain_mm"])
    daily["total_cm"] = daily["black_cm"] + daily["white_cm"]
    return daily


def white_frac_at_max(daily):
    return daily.groupby(["site", "winter"]).apply(
        lambda g: g.loc[g["total_cm"].idxmax(), "white_cm"] / max(g["total_cm"].max(), 1e-9), include_groups=False)


def main():
    import itertools
    import json
    os.makedirs(OUT, exist_ok=True)
    air = pd.read_csv(os.path.join(D, "air_temp_daily.csv"))
    air = air.assign(d=pd.to_datetime(air["day"])).set_index("d")["mean"]
    sn = pd.read_csv(os.path.join(D, "snow_daily.csv"))
    lsnow = {s: sn[sn["lake"] == s].assign(d=lambda x: pd.to_datetime(x["day"])).set_index("d")[["snow_depth_cm", "precip_mm"]]
             for s in sn["lake"].unique()}
    dates = pd.read_csv(os.path.join("data", "sentinel2", "ice_dates.csv")).dropna(subset=["ice_on", "ice_off"])
    ratios = snow_ratio()
    print("snow-on-ice / land ratio:", {k: round(v, 2) for k, v in ratios.items()})
    neon = pd.read_csv(os.path.join(D, "ice_snow.csv"))
    neon["day"] = pd.to_datetime(neon["date"], utc=True).dt.strftime("%Y-%m-%d")

    # calibration grid
    grid = []
    for rho, h, fw, dr in itertools.product([200, 250, 300, 350], [10, 15, 20], [2, 5, 8, 12, 16], [0.25, 0.5, 0.75]):
        set_params(rho, h)
        dly = run_all(dates, air, lsnow, ratios, fw, dr)
        v = neon.merge(dly, on=["site", "winter", "day"])
        e = v["total_cm"] - v["iceThickness"] * 100
        grid.append({"rho_s": rho, "h_air": h, "f_w": fw, "drain": dr, "rmse": float(np.sqrt((e ** 2).mean())),
                     "bias": float(e.mean()), "r": float(np.corrcoef(v["total_cm"], v["iceThickness"])[0, 1]),
                     "wf": white_frac_at_max(dly)})
    best = min(grid, key=lambda g: g["rmse"])
    good = [g for g in grid if g["rmse"] <= 1.15 * best["rmse"]]
    ens = pd.concat([g["wf"] for g in good], axis=1)
    print(f"best: rho_s={best['rho_s']} H={best['h_air']} Fw={best['f_w']} drain={best['drain']}  RMSE={best['rmse']:.1f} bias={best['bias']:+.1f} r={best['r']:.2f};"
          f" {len(good)} parameter sets in ensemble")
    json.dump({k: v for k, v in best.items() if k != "wf"} | {"n_ensemble": len(good),
              "ensemble": [{k: v for k, v in g.items() if k != "wf"} for g in good],
              "snow_ratio": ratios}, open(os.path.join(OUT, "ice_model_calibration.json"), "w"), indent=1)

    set_params(best["rho_s"], best["h_air"])
    daily = run_all(dates, air, lsnow, ratios, best["f_w"], best["drain"])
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
    print(f"validation vs NEON total ice: n={len(v)}, bias={err.mean():+.1f} cm, RMSE={np.sqrt((err ** 2).mean()):.1f} cm, "
          f"r={np.corrcoef(v['total_cm'], v['neon_cm'])[0, 1]:.2f}")
    print(pd.DataFrame(summ)[["site", "winter", "max_total_cm", "max_black_cm", "max_white_flood_cm", "max_white_slush_cm",
                              "rain_on_ice_mm", "white_frac_at_max",
                              "white_frac_lo", "white_frac_hi"]].to_string(index=False))


if __name__ == "__main__":
    main()
