#!/usr/bin/env python3
"""Daily lake-ice state from NEON's lakeshore cameras (DP1.20002.001, distributed via PhenoCam).

Step 1 (features): for every Oct-May day, download the PhenoCam *midday* RGB and infrared images
for Crampton (CRAM) and Little Rock (LIRO), and compute features over a fixed lake-surface box:
mean R, G, B and IR, brightness, texture (std and Laplacian energy), share of bright pixels,
IR/visible ratio, each also normalised by a fixed forest box (cancels the camera's auto-exposure).
A 240-px thumbnail is kept; full-size images are not stored.

Step 2 (classifier): days with a clear Sentinel-2 view (s2_ice.classify) give ice/open labels.
A random forest is trained on those days and evaluated leave-one-winter-out, then predicts every
camera day (ice-on searched from 1 Nov; October autumn scenes gave false ice). Daily ice probabilities are smoothed with a 5-day centred rolling median (single-day
errors from calm reflective water or glare are common), then thresholded at 0.5. Camera ice-on = first fall day that starts a run of >= 7 iced days; ice-off = last iced
day before a run of >= 7 open days in spring. These are compared with the Sentinel-2 dates.

Run with the project venv:  .venv/bin/python camera_ice.py
Outputs: data/camera/features_<SITE>.csv, data/camera/camera_daily_<SITE>.csv,
         data/camera/camera_vs_s2_dates.csv, data/camera/thumbs/<SITE>/<date>.jpg (git-ignored)
"""
import io
import os
import urllib.request
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import pandas as pd
from PIL import Image, ImageFilter

import s2_ice

H = {"User-Agent": "neon-analysis-script/1.0"}
BASE = "https://phenocam.nau.edu"
D = os.path.join("data", "camera")
LAKE_BOX = {"CRAM": (300, 300, 1200, 480), "LIRO": (500, 560, 1150, 900)}      # on 1296x960 frames
FOREST_BOX = {"CRAM": (500, 60, 1250, 150), "LIRO": (700, 320, 1150, 420)}
MONTHS = {10, 11, 12, 1, 2, 3, 4, 5}


def midday_list(site):
    """All PhenoCam midday images for the site (RGB and IR), cached as CSV."""
    path = os.path.join(D, f"midday_all_{site}.csv")
    if os.path.exists(path):
        return pd.read_csv(path)
    import json
    url, rows = f"{BASE}/api/middayimages/?format=json&limit=1000&site=NEON.D05.{site}.DP1.20002", []
    while url:
        j = json.load(urllib.request.urlopen(urllib.request.Request(url.replace("http://", "https://"), headers=H), timeout=120))
        rows += j["results"]
        url = j["next"]
    d = pd.DataFrame(rows)
    d.to_csv(path, index=False)
    return d


def get(path):
    return Image.open(io.BytesIO(urllib.request.urlopen(urllib.request.Request(BASE + path, headers=H), timeout=120).read()))


def box_stats(arr, box):
    x0, y0, x1, y1 = box
    return arr[y0:y1, x0:x1]


def features(args):
    site, date, rgb_path, ir_path = args
    try:
        im = get(rgb_path).convert("RGB")
        if im.size != (1296, 960):
            im = im.resize((1296, 960))
        a = np.asarray(im).astype("float32")
        lake, forest = box_stats(a, LAKE_BOX[site]), box_stats(a, FOREST_BOX[site])
        gray = lake.mean(axis=2)
        lap = np.asarray(Image.fromarray(gray.astype("uint8")).filter(ImageFilter.FIND_EDGES)).astype("float32")
        f = {"site": site, "date": date,
             "r": lake[..., 0].mean(), "g": lake[..., 1].mean(), "b": lake[..., 2].mean(),
             "bright": gray.mean(), "std": gray.std(), "edges": lap.mean(),
             "bright_frac": (gray > 170).mean(), "forest_bright": forest.mean(),
             "blue_ratio": lake[..., 2].mean() / max(lake[..., 0].mean(), 1)}
        f["bright_rel"] = f["bright"] / max(f["forest_bright"], 1)
        if isinstance(ir_path, str):
            ir = np.asarray(get(ir_path).convert("L").resize((1296, 960))).astype("float32")
            f["ir"] = box_stats(ir, LAKE_BOX[site]).mean()
            f["ir_forest"] = box_stats(ir, FOREST_BOX[site]).mean()
            f["ir_rel"] = f["ir"] / max(f["ir_forest"], 1)
            f["ir_vis"] = f["ir"] / max(f["bright"], 1)
        tdir = os.path.join(D, "thumbs", site)
        os.makedirs(tdir, exist_ok=True)
        im.resize((240, 178)).save(os.path.join(tdir, f"{date}.jpg"), quality=72)
        return f
    except Exception:
        return None


def build_features(site):
    out = os.path.join(D, f"features_{site}.csv")
    done = pd.read_csv(out) if os.path.exists(out) else pd.DataFrame(columns=["date"])
    m = midday_list(site)
    m["is_ir"] = m["imgpath"].str.contains("_IR_")
    rgb = m[~m["is_ir"]].drop_duplicates("imgdate").set_index("imgdate")["imgpath"]
    ir = m[m["is_ir"]].drop_duplicates("imgdate").set_index("imgdate")["imgpath"]
    days = [d for d in rgb.index if pd.Timestamp(d).month in MONTHS and d not in set(done["date"])]
    print(f"{site}: {len(days)} new days to process")
    with ThreadPoolExecutor(8) as ex:
        rows = [r for r in ex.map(features, [(site, d, rgb[d], ir.get(d)) for d in days]) if r]
    f = pd.concat([done, pd.DataFrame(rows)], ignore_index=True).drop_duplicates("date").sort_values("date")
    f.to_csv(out, index=False)
    return f


def runs_dates(days, state, min_run=7):
    """Ice-on: first day starting >= min_run iced days (Oct-Jan). Ice-off: last iced day before >= min_run open days (Feb-May)."""
    s = pd.Series(np.asarray(state, dtype=float), index=pd.to_datetime(np.asarray(days))).sort_index().asfreq("D")   # gaps stay NaN
    on = off = None
    for t in s.index[(s.index.month >= 11) | (s.index.month == 1)]:   # Oct excluded: autumn scenes give false ice
        w = s[t:t + pd.Timedelta(days=min_run - 1)]
        if len(w) == min_run and (w == 1).all():
            on = t
            break
    sp = s[(s.index.month >= 2) & (s.index.month <= 5)]
    for t in sp.index:
        w = s[t:t + pd.Timedelta(days=min_run - 1)]
        if len(w) == min_run and (w == 0).all() and (s[:t] == 1).any():
            prev = s[:t - pd.Timedelta(days=1)]
            off = prev[prev == 1].index.max()
            break
    return on, off


def classify_and_compare(feats):
    from sklearn.ensemble import RandomForestClassifier
    cols = ["r", "g", "b", "bright", "std", "edges", "bright_frac", "blue_ratio", "bright_rel", "ir_rel", "ir_vis"]
    allf = []
    for site, f in feats.items():
        s2 = s2_ice.classify(pd.read_csv(os.path.join(s2_ice.OUT, f"scenes_{site}.csv")))
        s2["date"] = s2["date"].dt.strftime("%Y-%m-%d")
        f = f.merge(s2[["date", "ice_state"]], on="date", how="left")
        f["winter"] = pd.to_datetime(f["date"]).dt.year + (pd.to_datetime(f["date"]).dt.month >= 10).astype(int)
        allf.append(f)
    F = pd.concat(allf, ignore_index=True)
    F = F.dropna(subset=[c for c in cols if c in F])
    lab = F.dropna(subset=["ice_state"])
    # leave-one-winter-out (both lakes together; lake as a feature)
    F["is_liro"] = (F["site"] == "LIRO").astype(int)
    lab = F.dropna(subset=["ice_state"])
    X = cols + ["is_liro"]
    acc = []
    F["pred"] = np.nan
    for w in sorted(F["winter"].unique()):
        tr, te = lab[lab["winter"] != w], F[F["winter"] == w]
        if tr["ice_state"].nunique() < 2 or te.empty:
            continue
        rf = RandomForestClassifier(n_estimators=300, min_samples_leaf=3, random_state=0, n_jobs=-1)
        rf.fit(tr[X], tr["ice_state"].astype(int))
        F.loc[te.index, "pred"] = rf.predict_proba(te[X])[:, 1]
        tl = lab[lab["winter"] == w]
        if len(tl):
            acc.append(((rf.predict(tl[X]) == tl["ice_state"].astype(int)).mean(), len(tl)))
    accw = sum(a * n for a, n in acc) / sum(n for _, n in acc)
    print(f"leave-one-winter-out accuracy vs Sentinel-2 labels: {accw:.3f} on {sum(n for _, n in acc)} days")
    F["cam_ice"] = (F["pred"] >= 0.5).astype(float).where(F["pred"].notna())
    rows = []
    s2d = pd.read_csv(os.path.join(s2_ice.OUT, "ice_dates.csv"))
    for (site, w), g in F.groupby(["site", "winter"]):
        g = g.sort_values("date").copy()
        sm = pd.Series(g["pred"].to_numpy(), index=pd.to_datetime(g["date"])).asfreq("D").rolling(5, center=True, min_periods=2).median()
        g["pred_smooth"] = sm.reindex(pd.to_datetime(g["date"])).to_numpy()
        g["cam_ice"] = (g["pred_smooth"] >= 0.5).astype(float).where(g["pred_smooth"].notna())
        g[["date", "pred", "pred_smooth", "cam_ice", "ice_state"]].to_csv(os.path.join(D, f"camera_daily_{site}.csv"), mode="a", index=False,
                                                          header=not os.path.exists(os.path.join(D, f"camera_daily_{site}.csv")))
        on, off = runs_dates(g["date"], g["cam_ice"])
        r = s2d[(s2d["site"] == site) & (s2d["winter"] == w)]
        rows.append({"site": site, "winter": int(w), "n_days": len(g),
                     "cam_ice_on": on.strftime("%Y-%m-%d") if on is not None else None,
                     "cam_ice_off": off.strftime("%Y-%m-%d") if off is not None else None,
                     "s2_ice_on": r["ice_on"].iloc[0] if len(r) else None, "s2_on_pm": r["ice_on_pm_days"].iloc[0] if len(r) else None,
                     "s2_ice_off": r["ice_off"].iloc[0] if len(r) else None, "s2_off_pm": r["ice_off_pm_days"].iloc[0] if len(r) else None})
    R = pd.DataFrame(rows)
    for k in ("on", "off"):
        R[f"diff_{k}_days"] = (pd.to_datetime(R[f"cam_ice_{k}"]) - pd.to_datetime(R[f"s2_ice_{k}"])).dt.days
        R[f"within_{k}"] = R[f"diff_{k}_days"].abs() <= R[f"s2_{k}_pm"] + 1
    R.to_csv(os.path.join(D, "camera_vs_s2_dates.csv"), index=False)
    print(R.to_string(index=False))
    return accw, R


def main():
    os.makedirs(D, exist_ok=True)
    feats = {site: build_features(site) for site in ("CRAM", "LIRO")}
    for site in feats:
        p = os.path.join(D, f"camera_daily_{site}.csv")
        if os.path.exists(p):
            os.remove(p)
    classify_and_compare(feats)


if __name__ == "__main__":
    main()
