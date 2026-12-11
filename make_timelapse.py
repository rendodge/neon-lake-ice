#!/usr/bin/env python3
"""True-colour Sentinel-2 time-lapse videos of Crampton (CRAM) and Little Rock (LIRO) lakes.

For every Oct-May Sentinel-2 date where >= 90% of the lake is cloud-free (from s2_ice.py's
scenes_<SITE>.csv), a 1.8 x 1.8 km true-colour chip (B04/B03/B02, 10 m) centred on the lake is
read from Earth Search, stretched, labelled with the date and the s2_ice.py ice/open
classification, and written as a frame. Frames go to MP4 (H.264) via the ffmpeg bundled
with imageio-ffmpeg.

Run with the project venv:  .venv/bin/python make_timelapse.py
Outputs: assets/timelapse_<SITE>.mp4, assets/timelapse_<SITE>_poster.jpg
Cache:   data/sentinel2/chips/<SITE>/<date>.npz  (raw reflectance x 10000; reruns only fetch new dates)
"""
import os
import warnings
from concurrent.futures import ThreadPoolExecutor

import imageio.v2 as imageio
import numpy as np
import pandas as pd
import rasterio
from PIL import Image, ImageDraw, ImageFont
from pyproj import Transformer
from pystac_client import Client
from rasterio.windows import from_bounds
from scipy import ndimage

import s2_ice

warnings.filterwarnings("ignore")
NAMES = {"CRAM": "Crampton Lake (CRAM)", "LIRO": "Little Rock Lake (LIRO)"}
MIN_VALID = 0.9
SCALE = 2            # 180 px chip -> 360 px frame
FPS = 6
CHIPS = os.path.join("data", "sentinel2", "chips")
OUT = "assets"
FONT = "/System/Library/Fonts/Helvetica.ttc"


def font(sz):
    try:
        return ImageFont.truetype(FONT, sz)
    except OSError:
        return ImageFont.load_default()


def read_rgb(item, lat, lon):
    bands = []
    for key in ("red", "green", "blue"):
        with rasterio.open(item.assets[key].href) as src:
            x, y = Transformer.from_crs("EPSG:4326", src.crs, always_xy=True).transform(lon, lat)
            win = from_bounds(x - s2_ice.HALF, y - s2_ice.HALF, x + s2_ice.HALF, y + s2_ice.HALF,
                              src.transform).round_offsets().round_lengths()
            bands.append(src.read(1, window=win, boundless=True, fill_value=0).astype("float32") / 1e4)
    return np.dstack(bands)


def stretch(rgb):
    """Log stretch: dark water/forest (0.01-0.05) stays visible and snow/ice (0.3-1) keeps texture."""
    k = 40.0
    return (np.clip(np.log1p(k * np.clip(rgb, 0, 1.2)) / np.log1p(k * 1.0), 0, 1) * 255).astype("uint8")


def fetch_chip(args):
    item, lat, lon, path = args
    if os.path.exists(path):
        return path
    try:
        np.savez_compressed(path, rgb=(read_rgb(item, lat, lon) * 1e4).astype("uint16"))
        return path
    except Exception:
        return None


def outline(site, shape):
    """Lake outline (from the 20 m lake mask) on the chip's pixel grid."""
    m = np.load(os.path.join(s2_ice.OUT, f"lake_mask_{site}.npz"))["mask"]
    m = np.array(Image.fromarray(m.astype("uint8") * 255).resize(shape[::-1], Image.NEAREST)) > 0
    return m & ~ndimage.binary_erosion(m, iterations=1)


def label(frame, site, date, state, green):
    img = Image.fromarray(frame).resize((frame.shape[1] * SCALE, frame.shape[0] * SCALE), Image.LANCZOS)
    w, h = img.size
    canvas = Image.new("RGB", (w, h + 54 + 22), (25, 25, 25))
    canvas.paste(img, (0, 54))
    d = ImageDraw.Draw(canvas)
    t = pd.Timestamp(date)
    winter = t.year + (1 if t.month >= 10 else 0)
    d.text((10, 6), NAMES[site], font=font(15), fill=(239, 239, 239))
    d.text((10, 28), f"{t:%d %b %Y}  ·  winter {winter - 1}–{str(winter)[2:]}", font=font(13), fill=(190, 190, 190))
    tag, col = ("ICE", (157, 200, 247)) if state else ("OPEN WATER", (30, 120, 220))
    tw = d.textlength(tag, font=font(13))
    d.rounded_rectangle((w - tw - 26, 14, w - 8, 38), radius=6, fill=col)
    d.text((w - tw - 17, 18), tag, font=font(13), fill=(11, 11, 11) if state else (255, 255, 255))
    d.text((10, h + 54 + 4), f"Sentinel-2 true colour (log stretch) · lake green reflectance {green:.3f}", font=font(11), fill=(190, 190, 190))
    return np.array(canvas)


def main():
    os.makedirs(OUT, exist_ok=True)
    cat = Client.open(s2_ice.STAC)
    for site, (lat, lon) in s2_ice.LAKES.items():
        sc = pd.read_csv(os.path.join(s2_ice.OUT, f"scenes_{site}.csv"))
        sc = sc[sc["valid_frac"] >= MIN_VALID].sort_values("valid_frac").drop_duplicates("date", keep="last").sort_values("date")
        states = s2_ice.classify(pd.read_csv(os.path.join(s2_ice.OUT, f"scenes_{site}.csv")))
        states["date"] = states["date"].dt.strftime("%Y-%m-%d")
        sc = sc.merge(states[["date", "ice_state"]], on="date", how="left")
        os.makedirs(os.path.join(CHIPS, site), exist_ok=True)
        todo = [r for r in sc.itertuples() if not os.path.exists(os.path.join(CHIPS, site, f"{r.date}.npz"))]
        items = {}
        for k in range(0, len(todo), 100):
            ids = [r.id for r in todo[k:k + 100]]
            for it in cat.search(collections=["sentinel-2-l2a"], ids=ids, max_items=200).items():
                items[it.id] = it
        print(f"{site}: {len(sc)} clear dates, {len(todo)} chips to fetch")
        with ThreadPoolExecutor(8) as ex:
            list(ex.map(fetch_chip, [(items[r.id], lat, lon, os.path.join(CHIPS, site, f"{r.date}.npz"))
                                     for r in todo if r.id in items]))
        frames, edge = [], None
        for r in sc.itertuples():
            p = os.path.join(CHIPS, site, f"{r.date}.npz")
            if not os.path.exists(p):
                continue
            chip = stretch(np.load(p)["rgb"].astype("float32") / 1e4)
            if edge is None:
                edge = outline(site, chip.shape[:2])
            chip[edge] = (0.55 * chip[edge] + 0.45 * np.array([255, 214, 0])).astype("uint8")   # faint yellow outline
            frames.append(label(chip, site, r.date, int(r.ice_state) if not pd.isna(r.ice_state) else 0, r.green_median))
        hh, ww = frames[0].shape[:2]
        frames = [f[: hh - hh % 2, : ww - ww % 2] for f in frames]          # H.264 needs even sizes
        mp4 = os.path.join(OUT, f"timelapse_{site}.mp4")
        imageio.mimwrite(mp4, frames, fps=FPS, codec="libx264", quality=7, macro_block_size=1,
                         ffmpeg_params=["-pix_fmt", "yuv420p", "-movflags", "+faststart"])
        # poster: a mid-winter ice frame
        pi = next((i for i, r in enumerate(sc.itertuples()) if r.date[5:7] == "02" and r.ice_state == 1), 0)
        Image.fromarray(frames[min(pi, len(frames) - 1)]).save(os.path.join(OUT, f"timelapse_{site}_poster.jpg"), quality=85)
        print(f"{site}: {len(frames)} frames -> {mp4} ({os.path.getsize(mp4) / 1e6:.1f} MB, {len(frames) / FPS:.0f} s)")


if __name__ == "__main__":
    main()
