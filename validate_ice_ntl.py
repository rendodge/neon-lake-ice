#!/usr/bin/env python3
"""Independent check of the black-ice / white-ice model (ice_model.py) against NTL-LTER ice cores.

NEON measures only total ice, so the model's split into black and white ice was never tested.
NTL-LTER "Snow and Ice Depth 1982 - current" (knb-lter-ntl.34, here revision 35, downloaded by the
user from EDI into data/knb-lter-ntl.34.35/) records white ice and blue (black) ice separately on the
seven Trout Lake-area lakes, 20-30 km from Crampton and Little Rock, about every 6 weeks under ice.

The model is run with the parameters in data/model/ice_model_calibration.json. Since Dec 2026 those are
fitted jointly to NEON total ice and the EVEN winters of these NTL cores, so the ODD winters are the
independent test; stats are reported for all cores and for the held-out odd winters.
  Ice season      NTL-LTER observed ice-on / ice-off (data/ntl32_v10.csv); winters after its last
                  year use the Sentinel-2 dates from data/ntl/ntl_s2_dates.csv.
  Snow and rain   NOAA GHCN-Daily (precipitation, snowfall, snow depth), Minocqua COOP USC00475516 (data/noaa/USC00475516_ghcnd.csv).
  Snow on ice     built from Minocqua daily snowfall (share kept on the ice = calibrated f_keep). The
                  observed on-ice / land snow-depth ratio is reported for reference only.
  Air temperature three runs:
     minocqua     Minocqua COOP daily mean, (Tmax + Tmin) / 2, 1982-2026. (The project's nClimGrid county
                  file holds only Dec-Mar, too short for full ice seasons.)
     minocqua+off the same shifted by the mean winter UNDE-minus-Minocqua difference, because the
                  model was calibrated with UNDE tower temperatures
     unde         UNDE tower daily mean, winters 2016-2026 only (the calibration forcing)

Run with the project venv:  .venv/bin/python validate_ice_ntl.py
Outputs (data/model/): ntl_ice_validation.csv (one row per core x run), ntl_ice_validation_stats.json
"""
import json
import os

import numpy as np
import pandas as pd
from scipy import stats

import ice_model as M

OUT = os.path.join("data", "model")
NORTH = ["AL", "BM", "CB", "CR", "SP", "TB", "TR"]
NAMES = {"AL": "Allequash", "BM": "Big Muskellunge", "CB": "Crystal Bog", "CR": "Crystal", "SP": "Sparkling",
         "TB": "Trout Bog", "TR": "Trout"}


def winter_of(d):
    return d.dt.year + (d.dt.month >= 10)


def load():
    obs = pd.read_csv(os.path.join("data", "knb-lter-ntl.34.35", "ntl34_v10.csv"), parse_dates=["sampledate"])
    obs = obs[obs.lakeid.isin(NORTH)].copy()
    obs["winter"] = winter_of(obs.sampledate)
    obs["day"] = obs.sampledate.dt.strftime("%Y-%m-%d")

    ice = pd.read_csv(os.path.join("data", "ntl32_v10.csv"))
    ice = ice[ice.lakeid.isin(NORTH)].rename(columns={"lakeid": "site", "year": "winter"})[["site", "winter", "ice_on", "ice_off"]]
    s2 = pd.read_csv(os.path.join("data", "ntl", "ntl_s2_dates.csv"))[["site", "winter", "ice_on", "ice_off"]]
    s2 = s2[s2.site.isin(NORTH) & (s2.winter > ice.winter.max())].dropna()
    dates = pd.concat([ice.assign(src="NTL observed"), s2.assign(src="Sentinel-2")]).dropna(subset=["ice_on", "ice_off"])

    gp = os.path.join("data", "noaa", "USC00475516_ghcnd.csv")
    if not os.path.exists(gp):  # NOAA GHCN-Daily station file (public)
        import urllib.request
        req = urllib.request.Request("https://www.ncei.noaa.gov/data/global-historical-climatology-network-daily/access/USC00475516.csv",
                                     headers={"User-Agent": "neon-lake-ice-research/1.0"})
        open(gp, "wb").write(urllib.request.urlopen(req, timeout=120).read())
    g = pd.read_csv(gp, usecols=["DATE", "PRCP", "SNOW", "SNWD", "TMAX", "TMIN"],
                    low_memory=False, parse_dates=["DATE"]).set_index("DATE")
    met = pd.DataFrame({"snow_depth_cm": g["SNWD"] / 10, "snowfall_cm": g["SNOW"] / 10,
                        "precip_mm": g["PRCP"] / 10})  # GHCN: SNWD and SNOW in mm, PRCP in tenths of mm

    vilas = ((g["TMAX"] + g["TMIN"]) / 20).dropna()        # tenths of °C -> daily mean °C (Minocqua station)
    u = pd.read_csv(os.path.join("data", "winter_tidy", "air_temp_daily.csv"), parse_dates=["day"]).set_index("day")["mean"]
    j = pd.concat([u, vilas], axis=1, keys=["u", "v"]).dropna()
    j = j[j.index.month.isin([11, 12, 1, 2, 3, 4])]
    offset = float((j.u - j.v).mean())
    return obs, dates, met, vilas, u, offset


def snow_ratios(obs, met):
    m = obs.merge(met, left_on="sampledate", right_index=True)
    m = m[(m.snow_depth_cm > 0) & m.avsnow.notna()]
    return (m.avsnow / m.snow_depth_cm).groupby(m.lakeid).median().to_dict()


def score(v, mod, ob):
    e = v[mod] - v[ob]
    return {"n": int(len(v)), "bias": float(e.mean()), "rmse": float(np.sqrt((e ** 2).mean())),
            "mae": float(e.abs().mean()), "r": float(stats.pearsonr(v[mod], v[ob])[0]) if len(v) > 2 else None,
            "obs_mean": float(v[ob].mean()), "mod_mean": float(v[mod].mean())}


def main():
    cal = json.load(open(os.path.join(OUT, "ice_model_calibration.json")))
    M.set_params(cal["rho_s"], cal["h_air"], cal.get("f_keep", 1.0), cal.get("refreeze", 0.002), cal.get("ddf_snow", 0.004))
    obs, dates, met, vilas, unde, offset = load()
    ratios = snow_ratios(obs, met)
    print("observed snow-on-ice / Minocqua land depth ratio (reference only):", {k: round(v, 2) for k, v in ratios.items()})
    print(f"UNDE minus Minocqua station, winter daily mean: {offset:+.2f} °C")

    runs = {"minocqua": (vilas, None), "minocqua+offset": (vilas + offset, None), "unde": (unde, 2016)}
    rows = []
    for name, (air, start) in runs.items():
        for r in dates.itertuples():
            if start and r.winter < start:
                continue
            o = obs[(obs.lakeid == r.site) & (obs.winter == r.winter)]
            if o.empty or air.reindex(pd.date_range(r.ice_on, r.ice_off)).notna().mean() < 0.9:
                continue
            f = 1.0
            out = M.run(r.site, int(r.winter), r.ice_on, r.ice_off, air, met, f, cal["f_w"], cal["drain"])
            d = pd.DataFrame(out, columns=["site", "winter", "day", "air_t", "snow_on_ice_cm", "black_cm", "white_cm",
                                           "white_flood_cm", "white_slush_cm", "rain_mm"])
            d["total_cm"] = d.black_cm + d.white_cm
            m = o.merge(d, on="day")
            for x in m.itertuples():
                rows.append({"run": name, "lake": r.site, "winter": r.winter, "day": x.day, "dates_src": r.src,
                             "obs_total": x.totice, "obs_white": x.whiteice, "obs_black": x.blueice, "obs_snow": x.avsnow,
                             "mod_total": x.total_cm, "mod_white": x.white_cm, "mod_black": x.black_cm,
                             "mod_snow": x.snow_on_ice_cm, "mod_white_flood": x.white_flood_cm, "mod_white_slush": x.white_slush_cm})
    v = pd.DataFrame(rows)
    v.to_csv(os.path.join(OUT, "ntl_ice_validation.csv"), index=False)

    res = {"source": "NTL-LTER knb-lter-ntl.34.35, northern lakes", "params": {k: cal[k] for k in ("rho_s", "h_air", "f_w", "drain")},
           "unde_minus_minocqua_C": offset, "observed_snow_ratio": ratios, "runs": {}}
    v["split"] = np.where(v.winter % 2 == 0, "calibration", "held-out")
    for name, g in [(f"{n} [held-out]", x[x.split == "held-out"]) for n, x in v.groupby("run", sort=False)] + list(v.groupby("run", sort=False)):
        g = g.dropna(subset=["obs_white", "obs_black", "obs_total"])
        g = g[g.obs_total > 0]
        g = g.assign(obs_wf=g.obs_white / g.obs_total, mod_wf=g.mod_white / g.mod_total.where(g.mod_total > 0))
        rr = {k: score(g.dropna(subset=[f"mod_{k}", f"obs_{k}"]), f"mod_{k}", f"obs_{k}") for k in ("total", "white", "black", "snow", "wf")}
        # does the model rank winters right? per-winter mean over all lakes (late-winter cores, Feb-Mar)
        late = g[pd.to_datetime(g.day).dt.month.isin([2, 3])]
        w = late.groupby("winter")[["obs_white", "mod_white", "obs_wf", "mod_wf", "obs_total", "mod_total"]].mean()
        rr["winters"] = {"n": int(len(w)),
                         "white_r": float(stats.pearsonr(w.obs_white, w.mod_white)[0]),
                         "white_p": float(stats.pearsonr(w.obs_white, w.mod_white)[1]),
                         "wf_r": float(stats.pearsonr(w.obs_wf, w.mod_wf.fillna(0))[0]),
                         "wf_p": float(stats.pearsonr(w.obs_wf, w.mod_wf.fillna(0))[1]),
                         "total_r": float(stats.pearsonr(w.obs_total, w.mod_total)[0])}
        rr["by_lake"] = {k: {"white": score(x, "mod_white", "obs_white"), "black": score(x, "mod_black", "obs_black")}
                         for k, x in g.groupby("lake")}
        res["runs"][name] = rr
        print(f"\n== {name}  (cores {rr['total']['n']}, winters {rr['winters']['n']})")
        for k in ("total", "black", "white", "snow"):
            s = rr[k]
            print(f"  {k:6s} obs {s['obs_mean']:5.1f}  model {s['mod_mean']:5.1f} cm  bias {s['bias']:+5.1f}  RMSE {s['rmse']:4.1f}  r {s['r']:.2f}")
        s = rr["wf"]
        print(f"  white fraction obs {s['obs_mean']:.2f} model {s['mod_mean']:.2f}  r {s['r']:.2f}")
        ws = rr["winters"]
        print(f"  winter-to-winter (Feb-Mar means): white r {ws['white_r']:.2f} (p {ws['white_p']:.3f}), "
              f"white fraction r {ws['wf_r']:.2f} (p {ws['wf_p']:.3f}), total r {ws['total_r']:.2f}")
    json.dump(res, open(os.path.join(OUT, "ntl_ice_validation_stats.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
