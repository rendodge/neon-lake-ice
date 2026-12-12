#!/usr/bin/env python3
"""Daily time-lapse videos of Crampton (CRAM) and Little Rock (LIRO) from NEON's lakeshore cameras (DP1.20002.001, via PhenoCam).

One midday colour photo per day, all year, from October 2017. Photos are unedited apart from resizing; unreadable, near-black
and near-blank ones are skipped. The bar below each photo shows the year, with the ice season shaded. Ice dates are the Sentinel-2
dates in data/sentinel2/ice_dates.csv (the midpoint between clear satellite images, so they can be several days off from the
photo), plus the observed opening in March 2024 (underice_light.OPEN_WATER). They are not read from the photo.
Run: .venv/bin/python make_camera_timelapse.py
Out: assets/camera_timelapse_<SITE>.mp4 and _poster.jpg.  Cache (git-ignored): data/camera/frames/<SITE>/<date>.jpg
"""
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor

import imageio.v2 as imageio
import numpy as np
import pandas as pd
from PIL import Image, ImageDraw

from camera_ice import D, get, midday_list
from make_timelapse import NAMES, font
from underice_light import OPEN_WATER

W, H, BAR, FPS = 960, 710, 74, 20
ICE, WATER = (157, 200, 247), (30, 120, 220)


def fetch(a):
    path, out = a
    if os.path.exists(out):
        return True
    for i in range(3):
        try:
            get(path).convert("RGB").resize((W, H), Image.LANCZOS).save(out, quality=88)
            return True
        except Exception:
            time.sleep(2 * (i + 1))
    return False


def download(site):
    m = midday_list(site)
    m = m[~m.imgpath.str.contains("_IR_")].drop_duplicates("imgdate").sort_values("imgdate")
    out = os.path.join(D, "frames", site)
    os.makedirs(out, exist_ok=True)
    with ThreadPoolExecutor(6) as ex:
        ok = list(ex.map(fetch, [(r.imgpath, os.path.join(out, f"{r.imgdate}.jpg")) for r in m.itertuples()]))
    print(f"{site}: {sum(ok)} of {len(ok)} photos, {m.imgdate.iloc[0]} to {m.imgdate.iloc[-1]}", flush=True)


def ice_periods(site):
    t = pd.read_csv("data/sentinel2/ice_dates.csv", parse_dates=["ice_on", "ice_off"])
    p = []
    for r in t[(t.site == site)].itertuples():
        o = OPEN_WATER.get((site, r.winter))
        if o:
            a, b = pd.Timestamp(o[0]), pd.Timestamp(o[1])
            p += [(r.ice_on, a - pd.Timedelta(days=1)), (b + pd.Timedelta(days=1), r.ice_off)]
        else:
            p.append((r.ice_on, r.ice_off))
    return p


def frame(site, day, img, periods, known):
    c = Image.new("RGB", (W, H + BAR), (22, 22, 22))
    c.paste(img, (0, 0))
    d = ImageDraw.Draw(c)
    d.text((14, H + 8), f"{day:%d %b %Y}", font=font(24), fill=(240, 240, 240))
    d.text((170, H + 15), NAMES[site], font=font(15), fill=(185, 185, 185))
    ice = any(pd.notna(a) and a <= day and (pd.isna(b) or day <= b) for a, b in periods)
    if known[0] <= day <= known[1]:
        tag, col, ink = ("ICE", ICE, (11, 11, 11)) if ice else ("OPEN WATER", WATER, (255, 255, 255))
        tw = d.textlength(tag, font=font(15))
        d.rounded_rectangle((W - tw - 34, H + 9, W - 14, H + 34), radius=6, fill=col)
        d.text((W - tw - 24, H + 13), tag, font=font(15), fill=ink)
    # calendar-year strip, July to June, so each winter is in one piece
    s = pd.Timestamp(day.year if day.month >= 7 else day.year - 1, 7, 1)
    e = s + pd.DateOffset(years=1)
    x = lambda t: 14 + (W - 28) * ((t - s) / (e - s))
    y = H + 46
    d.rectangle((14, y, W - 14, y + 8), fill=(70, 70, 70))
    for a, b in periods:
        a, b = max(a, s), min(b if pd.notna(b) else known[1], e)
        if a < b:
            d.rectangle((x(a), y, x(b), y + 8), fill=ICE)
    for k in range(12):
        t = s + pd.DateOffset(months=k)
        d.text((x(t) + 2, y + 11), f"{t:%b}", font=font(11), fill=(150, 150, 150))
    d.rectangle((x(day) - 1.5, y - 4, x(day) + 1.5, y + 12), fill=(255, 214, 0))
    cr = "NEON / PhenoCam photo · ice dates: Sentinel-2"
    d.text((W - 170 - d.textlength(cr, font=font(11)), H + 18), cr, font=font(11), fill=(140, 140, 140))
    return np.array(c)


def video(site, crf=27):
    src = os.path.join(D, "frames", site)
    P = [p for p in ice_periods(site) if pd.notna(p[0])]
    last = max(b for a, b in P if pd.notna(b))
    known = (pd.Timestamp(2017, 10, 1), last + pd.Timedelta(days=150))   # no label once the next freeze-up is undated
    mp4 = os.path.join("assets", f"camera_timelapse_{site}.mp4")
    n, skipped, poster = 0, [], None
    with imageio.get_writer(mp4, fps=FPS, codec="libx264", macro_block_size=1, quality=None,
                            ffmpeg_params=["-crf", str(crf), "-preset", "slow", "-pix_fmt", "yuv420p", "-movflags", "+faststart"]) as w:
        for f in sorted(os.listdir(src)):
            try:
                im = Image.open(os.path.join(src, f)).convert("RGB")
                im.load()
            except Exception:
                skipped.append(f[:10])
                continue
            g = np.asarray(im.convert("L"), "float32")
            if g.mean() < 12 or g.std() < 6:
                skipped.append(f[:10])
                continue
            fr = frame(site, pd.Timestamp(f[:10]), im, P, known)
            w.append_data(fr)
            n += 1
            if f[:10] == "2019-02-20" or (poster is None and f[5:7] == "02"):
                poster = fr
    Image.fromarray(poster).save(os.path.join("assets", f"camera_timelapse_{site}_poster.jpg"), quality=85)
    print(f"{site}: {n} days, {n / FPS:.0f} s, {os.path.getsize(mp4) / 1e6:.0f} MB; skipped {len(skipped)}: {skipped[:20]}", flush=True)


if __name__ == "__main__":
    for s in ("CRAM", "LIRO"):
        download(s)
    if "--download" not in sys.argv:
        for s in ("CRAM", "LIRO"):
            video(s)
