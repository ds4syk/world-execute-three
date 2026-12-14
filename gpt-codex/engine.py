"""world.execute(me); // terminal dragon -- GPT / OpenAI Codex version.

Pure time-function frame renderer: frame(t) depends only on t (24 fps, 1280x720,
5086 frames).  Everything is drawn with Pillow + numpy; the ZipZipPipe "GPT
dragon" illustration is sampled, cut out and re-styled into halftone / ASCII /
wireframe / heatmap / duotone / full-colour sprites.

This module is imported by build.py.  It is intentionally self contained: no
network, no browser, no video decoding.  Run `python build.py --help`.
"""
from __future__ import annotations

import bisect
import functools
import json
import math
import random
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageOps

# --------------------------------------------------------------------------- #
# config
# --------------------------------------------------------------------------- #
W, H = 1280, 720
FPS = 24
NFRAMES = 5086
DURATION = 211.9

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
INPUT_DIR = ROOT / "input"
SHARED = ROOT / "shared"
ART_PATH = ROOT / "assets" / "zipzip" / "gpt-zipzippipe.jpg"
SONG_PATH = INPUT_DIR / "song.mp3"
TIMING_PATH = INPUT_DIR / "timing.json"
FEATURES_PATH = SHARED / "data" / "audio_features.json"
FONT_JB = SHARED / "fonts" / "JetBrainsMono.ttf"
FONT_ANTON = SHARED / "fonts" / "Anton-Regular.ttf"

# top bar / content / lyric band / status bar geometry
TOP_H = 40
MAIN_Y0, MAIN_Y1 = 46, 560
BAND_Y0, BAND_Y1 = 566, 690
STATUS_Y0 = 694

LEFT = (14, 46, 600, 560)
RIGHT = (608, 46, 1266, 560)
FULL = (14, 46, 1266, 560)

# palette (from work/harness-refs/codex-splash.png)
BG = (11, 11, 22)
BG_DEEP = (7, 7, 14)
PANEL = (14, 13, 30)
PANEL2 = (19, 17, 40)
INK = (233, 228, 255)
DIM = (128, 119, 168)
FAINT = (74, 66, 112)
VIOLET = (124, 108, 255)
LVIOLET = (169, 155, 255)
GREEN = (95, 224, 138)
RED = (255, 107, 129)
BLUE = (125, 182, 255)
CYAN = (120, 220, 235)
YELLOW = (245, 196, 95)
PINK = (255, 150, 215)
BAND_BG = (8, 8, 17)
DIFF_GREEN_BG = (20, 56, 38)
DIFF_RED_BG = (58, 22, 34)

rng_global = random.Random(20261114)


def mix(c1, c2, a):
    """opaque blend c1->c2 by a (0..1)."""
    return tuple(int(round(c1[k] + (c2[k] - c1[k]) * a)) for k in range(3))


# --------------------------------------------------------------------------- #
# data
# --------------------------------------------------------------------------- #
with open(TIMING_PATH, "r", encoding="utf-8") as fh:
    TIMING = json.load(fh)
LINES = TIMING["lines"]
LINE_STARTS = [l["start"] for l in LINES]
ID2LINE = {l["id"]: l for l in LINES}
ID2IDX = {l["id"]: i for i, l in enumerate(LINES)}
SECTIONS = TIMING["sections"]

with open(FEATURES_PATH, "r", encoding="utf-8") as fh:
    _AF = json.load(fh)
AF_RATE = _AF["rate"]
AF_LOUD = np.asarray(_AF["loud"], dtype=np.float32)
AF_BANDS = np.asarray(_AF["bands"], dtype=np.float32).T  # (frames, 7)
AF_KICK = np.asarray(_AF["kick"], dtype=np.float32)
AF_FLUX = np.asarray(_AF["flux"], dtype=np.float32)
AF_CENT = np.asarray(_AF["cent"], dtype=np.float32)
AF_N = len(AF_KICK)


def feat(t):
    i = max(0, min(AF_N - 1, int(t * AF_RATE)))
    j0 = max(0, i - 2)
    return {
        "loud": float(np.mean(AF_LOUD[j0:i + 1])),
        "kick": float(np.max(AF_KICK[j0:i + 1])),
        "flux": float(np.mean(AF_FLUX[j0:i + 1])),
        "cent": float(np.mean(AF_CENT[j0:i + 1])),
        "bands": [float(v) for v in AF_BANDS[i]],
        "bandmean": [float(v) for v in AF_BANDS[j0:i + 1].mean(axis=0)],
    }


def lstart(line_id, default=1e9):
    l = ID2LINE.get(line_id)
    return l["start"] if l else default


def ldend(line_id, default=-1e9):
    l = ID2LINE.get(line_id)
    return l["display_end"] if l else default


def ly(line_id, suffix=""):
    """Runtime lyric text lookup (keeps lyric text out of committed source)."""
    return ID2LINE[line_id]["text"] + suffix


# --------------------------------------------------------------------------- #
# fonts / text helpers
# --------------------------------------------------------------------------- #
@functools.lru_cache(maxsize=256)
def font(size, weight="regular", family="jb"):
    size = max(1, int(round(size)))
    if family == "jb":
        f = ImageFont.truetype(str(FONT_JB), size)
        names = {"regular": "Regular", "bold": "Bold", "medium": "Medium",
                 "light": "Light", "xbold": "ExtraBold", "thin": "Thin"}
        try:
            f.set_variation_by_name(names.get(weight, "Regular"))
        except Exception:
            pass
    elif family == "anton":
        f = ImageFont.truetype(str(FONT_ANTON), size)
    elif family == "cjk":
        f = font_cjk(size, weight)
    else:
        f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf", size)
    return f


def has_cjk(s):
    return any("\u4e00" <= ch <= "\u9fff" for ch in s)


def text(d, xy, s, size=15, color=INK, weight="regular", anchor="lt", family="auto"):
    if family == "auto":
        family = "cjk" if has_cjk(s) else "jb"
    d.text(xy, s, font=font(size, weight, family), fill=color, anchor=anchor)


def fit_text(s, f, maxw, ell="…"):
    if f.getlength(s) <= maxw:
        return s
    if f.getlength(ell) > maxw:
        return ""
    lo, hi = 0, len(s)
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if f.getlength(s[:mid] + ell) <= maxw:
            lo = mid
        else:
            hi = mid - 1
    return s[:lo] + ell


def wrap_text(s, f, maxw, max_lines=99):
    words = s.split(" ")
    out, cur = [], ""
    for w in words:
        cand = w if not cur else cur + " " + w
        if f.getlength(cand) <= maxw:
            cur = cand
            continue
        if cur:
            out.append(cur)
            cur = ""
        while f.getlength(w) > maxw:
            lo, hi = 1, len(w)
            while lo < hi:
                mid = (lo + hi + 1) // 2
                if f.getlength(w[:mid]) <= maxw:
                    lo = mid
                else:
                    hi = mid - 1
            out.append(w[:lo])
            w = w[lo:]
        cur = w
    if cur:
        out.append(cur)
    if len(out) > max_lines:
        out = out[:max_lines]
        out[-1] = fit_text(out[-1], f, maxw)
    return out


def typewriter(s, t, t0, speed=80.0):
    if t < t0:
        return ""
    n = int((t - t0) * speed) + 1
    return s[:n]


# --------------------------------------------------------------------------- #
# static background / post effects
# --------------------------------------------------------------------------- #
def _make_bg():
    xx, yy = np.meshgrid(np.linspace(0, 1, W), np.linspace(0, 1, H))
    d = np.sqrt(((xx - 0.5) * 1.35) ** 2 + ((yy - 0.42) * 1.7) ** 2)
    g = np.clip(1.0 - d * 1.05, 0, 1) ** 1.6
    base = np.array(BG, dtype=np.float32)
    glow = np.array((16, 13, 38), dtype=np.float32)
    arr = base[None, None, :] + g[..., None] * glow[None, None, :]
    arr += (np.abs(yy - 0.5) < 0.04)[..., None] * np.array((2, 2, 5))[None, None, :]
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB")


BG_IMG = _make_bg()


def _make_scan():
    a = np.full(H, 232, dtype=np.uint8)
    a[1::2] = 247
    a[2::4] = 238
    return Image.fromarray(np.tile(a[:, None], (1, W)), "L")


SCAN_IMG = _make_scan()


def _make_vignette():
    xx, yy = np.meshgrid(np.linspace(-1, 1, W), np.linspace(-1, 1, H))
    d = np.sqrt((xx * 0.95) ** 2 + (yy * 0.85) ** 2)
    v = np.clip(1.08 - 0.34 * d ** 2.4, 0.55, 1.0)
    return Image.fromarray((v * 255).astype(np.uint8), "L")


VIG_IMG = _make_vignette()
WHITE_L = Image.new("L", (W, H), 255)

_NOISE = None


def bloom(img, amount=0.26, radius=7):
    small = img.resize((W // 4, H // 4), Image.BILINEAR).filter(ImageFilter.GaussianBlur(radius / 4))
    up = small.resize((W, H), Image.BILINEAR)
    if amount < 0.999:
        up = Image.eval(up, lambda v: int(v * amount))
    return ImageChops.screen(img, up)


def post(img, frame_no, t, glitch=0.0, scan=1.0, vig=1.0, bloom_amt=0.26, grain=3):
    if glitch > 0.01:
        arr = np.asarray(img).copy()
        rg = np.random.default_rng(frame_no * 977 + 17)
        n = int(6 + glitch * 22)
        for _ in range(n):
            y0 = int(rg.integers(MAIN_Y0, BAND_Y0 - 4))
            hh = int(rg.integers(1, 10))
            dx = int(rg.integers(-int(4 + glitch * 46), int(4 + glitch * 46) + 1))
            arr[y0:min(BAND_Y0, y0 + hh)] = np.roll(arr[y0:min(BAND_Y0, y0 + hh)], dx, axis=1)
        img = Image.fromarray(arr, "RGB")
    if scan > 0:
        m = Image.blend(WHITE_L, SCAN_IMG, min(1.0, scan * 0.75)).convert("RGB")
        img = ImageChops.multiply(img, m)
    if vig > 0:
        m = Image.blend(WHITE_L, VIG_IMG, vig).convert("RGB")
        img = ImageChops.multiply(img, m)
    if bloom_amt > 0:
        img = bloom(img, bloom_amt)
    if grain > 0:
        rg = np.random.default_rng(frame_no * 31 + 5)
        n = 1100
        xs = rg.integers(0, W, n)
        ys = rg.integers(0, H, n)
        a = np.asarray(img).copy()
        vals = rg.integers(0, 255, n)
        for k in range(3):
            ch = a[ys, xs, k].astype(np.int16) + ((vals - 128) * grain // 60)
            a[ys, xs, k] = np.clip(ch, 0, 255).astype(np.uint8)
        img = Image.fromarray(a, "RGB")
    return img


# --------------------------------------------------------------------------- #
# character art: cutout, cloud, stylisation
# --------------------------------------------------------------------------- #
BASE_RGBA = None
CLOUD_RGBA = None

CROPS = {
    "full": (0.0, 0.0, 1.0, 1.0),
    "bust": (0.0, 0.0, 1.0, 0.60),
    "head": (0.14, 0.0, 0.86, 0.36),
}
CANON_H = {"full": 640, "bust": 560, "head": 440}

LUTS = {
    "violet": [(0.0, (21, 16, 46)), (0.36, (76, 62, 168)), (0.72, (156, 140, 248)),
               (0.92, (222, 214, 255)), (1.0, (247, 243, 255))],
    "ice": [(0.0, (5, 11, 24)), (0.40, (52, 104, 200)), (0.75, (140, 196, 255)),
            (0.93, (216, 240, 255)), (1.0, (242, 250, 255))],
    "warm": [(0.0, (24, 9, 28)), (0.38, (120, 58, 150)), (0.70, (216, 128, 214)),
             (0.90, (252, 196, 224)), (1.0, (255, 240, 248))],
    "red": [(0.0, (16, 3, 8)), (0.38, (120, 18, 38)), (0.72, (240, 68, 96)),
            (0.92, (255, 200, 196)), (1.0, (255, 240, 232))],
    "gray": [(0.0, (14, 14, 20)), (0.45, (92, 92, 106)), (0.78, (170, 170, 182)),
             (1.0, (232, 232, 240))],
    "heativ": [(0.0, (0, 0, 4)), (0.25, (42, 12, 88)), (0.5, (112, 28, 110)),
               (0.72, (200, 62, 66)), (0.9, (248, 150, 28)), (1.0, (255, 240, 160))],
}
CHAR_MODES = ("color", "violet", "ice", "warm", "red", "gray", "wire", "heat", "dots", "ascii", "block")


def _gradient(lum, stops):
    xs = np.array([s[0] for s in stops], dtype=np.float32)
    out = np.empty(lum.shape + (3,), dtype=np.float32)
    for k in range(3):
        ys = np.array([s[1][k] for s in stops], dtype=np.float32)
        out[..., k] = np.interp(lum, xs, ys)
    return out


def init_assets(verbose=False):
    global BASE_RGBA, CLOUD_RGBA
    if BASE_RGBA is not None:
        return
    im = Image.open(ART_PATH).convert("RGB")
    tw = 1024
    im = im.resize((tw, round(im.height * tw / im.width)), Image.LANCZOS)
    arr = np.asarray(im).astype(np.int16)
    white = (arr.min(axis=2) > 225) & (arr.mean(axis=2) > 232)
    mask = Image.fromarray((white * 255).astype(np.uint8)).copy()
    ImageDraw.floodfill(mask, (5, 5), 128, thresh=0)
    alpha = (np.asarray(mask) != 128).astype(np.uint8) * 255
    rgba = im.convert("RGBA")
    rgba.putalpha(Image.fromarray(alpha))
    ww, hh = rgba.size
    cloud = rgba.crop((int(ww * 0.770), int(hh * 0.105), int(ww * 0.998), int(hh * 0.220)))
    bb = cloud.getbbox()
    if bb:
        cloud = cloud.crop(bb)
    CLOUD_RGBA = cloud
    bb = rgba.getbbox()
    BASE_RGBA = rgba.crop(bb)
    if verbose:
        print("character cutout", BASE_RGBA.size, "cloud", CLOUD_RGBA.size)
    # warm up the common sprites in the parent so forked workers share them
    for mode in ("violet", "dots", "wire", "color"):
        for crop in ("full", "bust", "head"):
            get_base(mode, crop)


@functools.lru_cache(maxsize=32)
def crop_art(crop):
    x0, y0, x1, y1 = CROPS[crop]
    ww, hh = BASE_RGBA.size
    c = BASE_RGBA.crop((int(x0 * ww), int(y0 * hh), int(x1 * ww), int(y1 * hh)))
    bb = c.getbbox()
    return c.crop(bb) if bb else c


def _stylize(rgba, mode):
    if mode == "color":
        return rgba
    arr = np.asarray(rgba).astype(np.float32)
    rgb = arr[..., :3]
    al = arr[..., 3] / 255.0
    lum = (0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2]) / 255.0
    if mode in LUTS:
        col = _gradient(np.clip(lum, 0, 1), LUTS[mode])
    elif mode == "wire":
        gx = np.abs(np.diff(lum, axis=1, prepend=lum[:, :1]))
        gy = np.abs(np.diff(lum, axis=0, prepend=lum[:1, :]))
        edge = np.clip((gx + gy) * 3.0, 0, 1)
        edge = np.clip(edge * 1.9, 0, 1)
        col = np.empty_like(rgb)
        base = np.array((52, 44, 110), dtype=np.float32)
        hi = np.array((186, 176, 255), dtype=np.float32)
        col[:] = base[None, None, :] + edge[..., None] * (hi - base)[None, None, :]
        al = np.clip(edge * 2.0 + 0.05, 0, 1) * (arr[..., 3] / 255.0)
        out = np.dstack([np.clip(col, 0, 255), np.clip(al * 255, 0, 255)]).astype(np.uint8)
        return Image.fromarray(out, "RGBA")
    elif mode == "heat":
        col = _gradient(np.clip(lum, 0, 1), LUTS["heativ"])
        al = al * 0.92
    else:  # fallback
        col = rgb
    out = np.dstack([np.clip(col, 0, 255), np.clip(al * 255, 0, 255)]).astype(np.uint8)
    return Image.fromarray(out, "RGBA")


def _pattern(rgba, mode):
    """Halftone dots / ASCII glyphs / block mosaic derived from the art."""
    ww, hh = rgba.size
    arr = np.asarray(rgba).astype(np.float32)
    rgb = arr[..., :3]
    al = arr[..., 3] / 255.0
    lum = (0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2]) / 255.0
    if mode == "dots":
        cell = 6
        out = Image.new("RGBA", (ww, hh), (0, 0, 0, 0))
        dr = ImageDraw.Draw(out)
        for r in range(0, hh, cell):
            for c in range(0, ww, cell):
                sl = (slice(r, min(hh, r + cell)), slice(c, min(ww, c + cell)))
                a = float(al[sl].mean())
                if a < 0.18:
                    continue
                l = float(lum[sl].mean())
                rad = cell * 0.47 * math.sqrt(max(0.0, min(1.0, l)))
                if rad < 0.5:
                    continue
                col = (int(120 + 120 * l), int(112 + 112 * l), 255, int(255 * min(1.0, a * 1.2)))
                cx = c + cell / 2
                cy = r + cell / 2
                dr.ellipse((cx - rad, cy - rad, cx + rad, cy + rad), fill=col)
        return out
    if mode == "ascii":
        chars = " .:-=+*#%@"
        cw, chh = 7, 11
        out = Image.new("RGBA", (ww, hh), (0, 0, 0, 0))
        dr = ImageDraw.Draw(out)
        f = font(10, "medium")
        for r in range(0, hh, chh):
            for c in range(0, ww, cw):
                sl = (slice(r, min(hh, r + chh)), slice(c, min(ww, c + cw)))
                a = float(al[sl].mean())
                if a < 0.22:
                    continue
                l = float(lum[sl].mean())
                idx = int(l * (len(chars) - 1) + 0.5)
                if idx <= 0:
                    continue
                gr = chars[idx]
                col = (int(130 + 110 * l), int(122 + 105 * l), 255, int(255 * min(1.0, 0.35 + a)))
                dr.text((c, r), gr, font=f, fill=col)
        return out
    # block
    cell = 8
    out = Image.new("RGBA", (ww, hh), (0, 0, 0, 0))
    dr = ImageDraw.Draw(out)
    for r in range(0, hh, cell):
        for c in range(0, ww, cell):
            sl = (slice(r, min(hh, r + cell)), slice(c, min(ww, c + cell)))
            a = float(al[sl].mean())
            if a < 0.2:
                continue
            l = float(lum[sl].mean())
            col = (int(90 + 150 * l), int(80 + 140 * l), int(190 + 50 * l), int(240 * min(1, a * 1.2)))
            dr.rectangle((c, r, c + cell - 2, r + cell - 2), fill=col)
    return out


@functools.lru_cache(maxsize=96)
def get_base(mode, crop):
    rgba = crop_art(crop)
    hh = CANON_H[crop]
    base = rgba.resize((max(1, round(rgba.width * hh / rgba.height)), hh), Image.LANCZOS)
    if mode in ("dots", "ascii", "block"):
        return _pattern(base, mode)
    return _stylize(base, mode)


@functools.lru_cache(maxsize=256)
def sprite(mode, crop, height):
    base = get_base(mode, crop)
    height = max(24, int(round(height)))
    ww = max(1, round(base.width * height / base.height))
    if ww == base.width and height == base.height:
        return base
    return base.resize((ww, height), Image.LANCZOS)


@functools.lru_cache(maxsize=32)
def cloud_sprite(height):
    c = CLOUD_RGBA
    height = max(16, int(height))
    return c.resize((max(1, round(c.width * height / c.height)), height), Image.LANCZOS)


def put(img, sp, cx, bottom, alpha=1.0, rot=0.0, flip=False):
    if flip:
        sp = sp.transpose(Image.FLIP_LEFT_RIGHT)
    if abs(rot) > 0.05:
        sp = sp.rotate(rot, resample=Image.BICUBIC, expand=True)
    if alpha < 0.999:
        a = sp.getchannel("A").point(lambda v: int(v * alpha))
        sp = sp.copy()
        sp.putalpha(a)
    img.paste(sp, (int(round(cx - sp.width / 2)), int(round(bottom - sp.height))), sp)


def put_char(img, mode, crop, height, cx, bottom, alpha=1.0, rot=0.0, flip=False):
    put(img, sprite(mode, crop, int(round(height / 8) * 8)), cx, bottom, alpha, rot, flip)


# --------------------------------------------------------------------------- #
# shared scene primitives
# --------------------------------------------------------------------------- #
def rect_draw(d, r, fill=None, outline=None, width=1, radius=0):
    if radius:
        d.rounded_rectangle(r, radius=radius, fill=fill, outline=outline, width=width)
    else:
        d.rectangle(r, fill=fill, outline=outline, width=width)


def pane_frame(img, d, rect, tab="world.py", subtitle="", fill=PANEL, border=(48, 41, 92),
               header_h=34, tabs=("world.py",), tab_idx=0, right_label="Preview"):
    x0, y0, x1, y1 = rect
    rect_draw(d, (x0, y0, x1, y1), fill=fill, outline=border, radius=8)
    d.rectangle((x0 + 1, y0 + 1, x1 - 1, y0 + header_h), fill=PANEL2)
    d.line((x0 + 1, y0 + header_h, x1 - 1, y0 + header_h), fill=border)
    tx = x0 + 12
    for i, name in enumerate(tabs):
        col = INK if i == tab_idx else DIM
        text(d, (tx, y0 + 9), name, 13, col, "medium" if i == tab_idx else "regular")
        wdt = font(13, "medium").getlength(name)
        if i == tab_idx:
            d.line((tx, y0 + 27, tx + wdt, y0 + 27), fill=VIOLET, width=2)
        tx += int(wdt) + 22
    if right_label:
        text(d, (x1 - 12, y0 + 9), right_label, 12, FAINT, anchor="rt")
    return (x0, y0 + header_h + 6, x1, y1)


def session_left(img, d, rect, t, entries, title_right=""):
    """Codex session pane: header + log feed."""
    x0, y0, x1, y1 = rect
    rect_draw(d, rect, fill=PANEL, outline=(48, 41, 92), radius=8)
    text(d, (x0 + 12, y0 + 9), ">_", 17, VIOLET, "bold")
    text(d, (x0 + 34, y0 + 9), "OpenAI Codex", 16, INK, "bold")
    text(d, (x0 + 34 + font(16, "bold").getlength("OpenAI Codex") + 8, y0 + 11), "(v0.172.0)", 13, DIM)
    text(d, (x0 + 34, y0 + 32), "~/world", 12, FAINT)
    if title_right:
        text(d, (x1 - 12, y0 + 11), title_right, 11, FAINT, anchor="rt")
    d.line((x0 + 1, y0 + 52, x1 - 1, y0 + 52), fill=(40, 34, 78))
    feed(img, d, (x0 + 2, y0 + 58, x1 - 2, y1 - 2), t, entries)


def feeder(d, entries, rect, t, size=14, line_h=19):
    """Draw terminal feed entries bottom-anchored. entries: (t0, kind, text)."""
    x0, y0, x1, y1 = rect
    maxw = x1 - x0 - 26
    f = font(size)
    ebuf = entries[-2][0] if len(entries) > 1 else -9
    rows = []
    for t0, kind, msg in entries:
        if t0 > t:
            break
        reveal = (t - t0) * 95.0 + 1
        s = msg[: int(reveal)]
        if kind == "user":
            lines = wrap_text(s, f, maxw - 42)
            rows.append((kind, lines, t0))
        elif kind in ("diff+", "diff-", "code", "blank"):
            lines = wrap_text(s, f, maxw - 8) if s else [""]
            rows.append((kind, lines, t0))
            if kind == "blank":
                rows.append(("pad", [], t0))
        else:
            lines = wrap_text(s, f, maxw)
            rows.append((kind, lines, t0))
    # total height
    heights = []
    for kind, lns, _ in rows:
        if kind == "user":
            heights.append(len(lns) * line_h + 10)
        elif kind == "pad":
            heights.append(7)
        else:
            heights.append(max(1, len(lns)) * line_h + 2)
    total = sum(heights)
    avail = y1 - y0
    y = y0
    used = total
    skip_until = -1
    if total > avail:
        acc = 0
        for i, hgt in enumerate(heights):
            acc += hgt
            if total - acc <= avail - 2:
                skip_until = i
                break
        y -= (total - acc)
    for i, (kind, lns, t0) in enumerate(rows):
        hgt = heights[i]
        yy = y
        if yy + hgt < y0:
            y += hgt
            continue
        if kind == "user":
            rect_draw(d, (x0 + 4, yy + 2, x1 - 4, yy + hgt - 2), fill=(40, 31, 24), radius=4)
            d.rectangle((x0 + 4, yy + 2, x0 + 7, yy + hgt - 2), fill=(255, 184, 112))
            d.ellipse((x0 + 12, yy + 9, x0 + 22, yy + 19), fill=(255, 184, 112))
            text(d, (x0 + 28, yy + 7), "›", size, (255, 184, 112), "bold")
            for j, ln in enumerate(lns):
                text(d, (x0 + 44, yy + 7 + j * line_h), ln, size, (255, 232, 208))
        elif kind == "bullet":
            text(d, (x0 + 10, yy + 1), "•", size, LVIOLET, "bold")
            for j, ln in enumerate(lns):
                text(d, (x0 + 24, yy + 1 + j * line_h), ln, size, INK)
        elif kind == "run":
            text(d, (x0 + 10, yy + 1), "•", size, LVIOLET, "bold")
            for j, ln in enumerate(lns):
                text(d, (x0 + 24, yy + 1 + j * line_h), ln, size, INK)
        elif kind == "out":
            for j, ln in enumerate(lns):
                text(d, (x0 + 26, yy + 1 + j * line_h), ln, size, DIM)
        elif kind == "dim":
            for j, ln in enumerate(lns):
                text(d, (x0 + 12, yy + 1 + j * line_h), ln, size, FAINT)
        elif kind == "ok":
            text(d, (x0 + 8, yy + 1), "✔", size, GREEN, "bold", family="dj")
            for j, ln in enumerate(lns):
                text(d, (x0 + 26, yy + 1 + j * line_h), ln, size, mix(INK, GREEN, 0.35))
        elif kind == "err":
            text(d, (x0 + 8, yy + 1), "✗", size, RED, "bold", family="dj")
            for j, ln in enumerate(lns):
                text(d, (x0 + 26, yy + 1 + j * line_h), ln, size, mix(INK, RED, 0.35))
        elif kind == "warn":
            text(d, (x0 + 10, yy + 1), "!", size, YELLOW, "bold")
            for j, ln in enumerate(lns):
                text(d, (x0 + 26, yy + 1 + j * line_h), ln, size, mix(INK, YELLOW, 0.3))
        elif kind in ("diff+", "diff-"):
            bgc = DIFF_GREEN_BG if kind == "diff+" else DIFF_RED_BG
            fg = mix(INK, GREEN if kind == "diff+" else RED, 0.45)
            rect_draw(d, (x0 + 6, yy, x1 - 8, yy + hgt - 2), fill=bgc)
            for j, ln in enumerate(lns):
                text(d, (x0 + 26, yy + 1 + j * line_h), ln, size, fg)
        elif kind == "code":
            for j, ln in enumerate(lns):
                text(d, (x0 + 16, yy + 1 + j * line_h), ln, size, (196, 188, 255))
        elif kind == "pad":
            pass
        else:
            for j, ln in enumerate(lns):
                text(d, (x0 + 12, yy + 1 + j * line_h), ln, size, INK)
        y += hgt
    return y


def feed(img, d, rect, t, entries, size=14, line_h=19):
    return feeder(d, entries, rect, t, size, line_h)


def token_rain(img, d, rect, t, n=60, colors=(VIOLET, LVIOLET, DIM, CYAN), seed=11, size=12, speed=130.0):
    x0, y0, x1, y1 = rect
    fi = max(0, min(AF_N - 1, int(t * AF_RATE)))
    fl = float(AF_FLUX[max(0, fi - 2):fi + 1].mean())
    n = max(2, int(round(n * (0.55 + 0.9 * fl))))
    rg = random.Random(seed)
    chars = "01{}[]<>/\\|=+-*#@$%&_abcdef0123456789"
    f = font(size)
    for i in range(n):
        x = rg.randint(x0, x1 - 8)
        base = rg.random()
        sp = speed * (0.5 + rg.random())
        ch = chars[rg.randrange(len(chars))]
        col = colors[rg.randrange(len(colors))]
        yy = y0 + (base * (y1 - y0) + t * sp) % (y1 - y0)
        d.text((x, yy), ch, font=f, fill=mix(PANEL, col, 0.62), anchor="lt")


def scan_cursor(d, x, y, size, on=True, color=LVIOLET):
    if on:
        wdt = max(6, size * 0.6)
        d.rectangle((x, y, x + wdt - 1, y + size - 1), fill=color)


def progress_bar(d, x, y, wdt, hgt, frac, color=VIOLET, bg=(32, 28, 62), label=None, size=11, label_color=None):
    rect_draw(d, (x, y, x + wdt, y + hgt), fill=bg, radius=hgt // 2)
    fw = int(max(0, min(1, frac)) * (wdt - 2))
    if fw > 0:
        rect_draw(d, (x + 1, y + 1, x + 1 + fw, y + hgt - 1), fill=color, radius=max(1, (hgt - 2) // 2))
    if label:
        text(d, (x + wdt // 2, y + hgt // 2), label, size, label_color or INK, anchor="mm")


def bez(p0, p1, p2, p3, n=24):
    pts = []
    for i in range(n + 1):
        u = i / n
        v = 1 - u
        x = v ** 3 * p0[0] + 3 * v * v * u * p1[0] + 3 * v * u * u * p2[0] + u ** 3 * p3[0]
        y = v ** 3 * p0[1] + 3 * v * v * u * p1[1] + 3 * v * u * u * p2[1] + u ** 3 * p3[1]
        pts.append((x, y))
    return pts


def draw_tail(img, d, x, y, length, t, color=VIOLET, energy=0.5, up=True):
    """A dragon tail / curve pen that waves with the music."""
    fi = max(0, min(AF_N - 1, int(t * AF_RATE)))
    energy = max(0.0, min(1.0, energy * 0.7 + 0.5 * float(AF_BANDS[fi, 4])))
    sg = -1 if up else 1
    p0 = (x, y)
    p1 = (x + length * 0.30, y + sg * length * 0.22)
    p2 = (x + length * 0.66, y - sg * length * (0.22 + 0.25 * energy))
    p3 = (x + length * 0.95, y + sg * length * (0.10 + 0.16 * math.sin(t * 2.3)) + sg * length * 0.18)
    pts = bez(p0, p1, p2, p3, 26)
    for wdt, col, a in ((10, color, 0.18), (5, color, 0.38), (2, LVIOLET, 0.95)):
        d.line(pts, fill=mix(PANEL, col, a) if a < 0.9 else col, width=wdt, joint="curve")


def draw_wings(img, d, cx, cy, span, open_amt, t, color=VIOLET, energy=0.4, alpha=1.0):
    """Procedural dragon wings behind the character, beating with the kick."""
    fi = max(0, min(AF_N - 1, int(t * AF_RATE)))
    open_amt = min(1.0, open_amt + 0.18 * float(AF_BANDS[fi, 6]) - 0.04)
    a = 0.22 + 0.5 * max(0.0, min(1.0, open_amt)) + 0.12 * math.sin(t * 2.1) + 0.16 * energy
    for side in (-1, 1):
        base = (cx, cy)
        fingers = []
        for k, ang in enumerate((0.22, -0.18, -0.6, -1.0)):
            ang = ang * (0.75 + 0.45 * a) + (0.16 * math.sin(t * 2.0 + k) if k else 0)
            L = span * (1.0 - 0.13 * k)
            fingers.append((cx + side * math.cos(ang) * L, cy + math.sin(ang) * L * (0.55 + 0.45 * a)))
        # membrane
        poly = [base] + fingers + [fingers[-1]]
        memb = [(int(x), int(y)) for x, y in poly]
        d.polygon(memb, fill=mix(PANEL, color, 0.30 * alpha))
        # bones
        for fp in fingers:
            d.line([base, (int(fp[0]), int(fp[1]))], fill=mix(PANEL, color, 0.72 * alpha), width=2)
        # leading edge
        d.line([(int(p[0]), int(p[1])) for p in fingers], fill=mix(PANEL, LVIOLET, 0.85 * alpha), width=2)
        # wing tip glow
        tip = fingers[0]
        d.ellipse((int(tip[0] - 4), int(tip[1] - 4), int(tip[0] + 4), int(tip[1] + 4)),
                  fill=mix(PANEL, LVIOLET, 0.9 * alpha))


def draw_cloud(img, d, t, cx, cy, height=110, bob=8.0, flash=0.0, flip=False, alpha=1.0):
    c = cloud_sprite(height)
    if flip:
        c = c.transpose(Image.FLIP_LEFT_RIGHT)
    if flash > 0.02:
        rgb = Image.blend(c.convert("RGB"), Image.new("RGB", c.size, (200, 225, 255)), min(0.6, flash))
        rgb.putalpha(c.getchannel("A"))
        c = rgb
    if alpha < 0.999:
        a = c.getchannel("A").point(lambda v: int(v * alpha))
        c = c.copy()
        c.putalpha(a)
    yy = cy + math.sin(t * 1.7) * bob
    img.paste(c, (int(cx - c.width / 2), int(yy - c.height / 2)), c)


def active_lyric(t):
    """Return (line, alpha, fade) for the lyric band at time t (or None)."""
    i = bisect.bisect_right(LINE_STARTS, t) - 1
    if i < 0:
        return None
    l = LINES[i]
    nxt = LINE_STARTS[i + 1] if i + 1 < len(LINES) else 1e9
    end = min(l["display_end"], nxt)
    if t > end:
        return None
    fade = 1.0
    if end - t < 0.16 and nxt - end > 0.18:
        fade = max(0.0, (end - t) / 0.16)
    if t - l["start"] < 0.06:
        fade = min(fade, (t - l["start"]) / 0.06)
    return l, max(0.0, min(1.0, fade))


_word_offsets_cache = {}


def word_offsets(l):
    key = l["id"]
    if key in _word_offsets_cache:
        return _word_offsets_cache[key]
    offs = []
    pos = 0
    for w in l["words"]:
        offs.append((pos, pos + len(w["text"])))
        pos += len(w["text"]) + 1
    res = tuple(offs)
    _word_offsets_cache[key] = res
    return res


def draw_lyric_band(img, d, t):
    d.rectangle((0, BAND_Y0, W, BAND_Y1), fill=BAND_BG)
    d.line((0, BAND_Y0, W, BAND_Y0), fill=(58, 49, 108))
    d.line((0, BAND_Y1, W, BAND_Y1), fill=(34, 29, 66))
    # accents / label
    d.rectangle((14, BAND_Y0 + 8, 18, BAND_Y1 - 10), fill=VIOLET)
    text(d, (28, BAND_Y0 + 7), "LYRIC", 11, FAINT, "medium")
    active = active_lyric(t)
    f_act = feat(t)
    # tiny audio meters right side of label row
    bx = W - 26
    for k in range(8):
        v = f_act["bands"][min(6, k % 7)] if k < 7 else f_act["loud"]
        hh = int(3 + v * 15)
        d.rectangle((bx - k * 7 - 4, BAND_Y0 + 24 - hh, bx - k * 7 - 1, BAND_Y0 + 24), fill=mix(BAND_BG, LVIOLET, 0.35 + 0.5 * v))
    if active is None:
        # instrumental placeholder
        dots = "." * (1 + int(t * 3) % 3)
        if t >= 207.06:
            text(d, (56, 608), "// EOF · process finished with exit code 0", 30, (74, 66, 112), "medium")
        else:
            text(d, (56, 608), f"// instrumental {dots}", 34, (58, 52, 92), "medium")
        # sparse waveform
        pts = []
        for i in range(0, 1180, 8):
            x = 56 + i
            yv = 664 + math.sin(i * 0.03 + t * 3.0) * 6 * (0.4 + f_act["loud"])
            pts.append((x, yv))
        if len(pts) > 1:
            d.line(pts, fill=(44, 38, 78), width=2)
        return
    l, fade = active
    s = l["text"]
    avail = W - 56 - 24
    fsize = min(44, max(20, int(avail / (0.6 * max(1, len(s))))))
    f = font(fsize, "medium")
    x0, ytop = 56, 604
    dimcol = mix(BAND_BG, (126, 116, 168), fade)
    actcol = mix(BAND_BG, (246, 242, 255), fade)
    text(d, (x0, ytop), s, fsize, dimcol, "medium")
    # active words
    tcur = t
    last_word = -1
    for i, w in enumerate(l["words"]):
        if w["start"] <= tcur:
            last_word = i
    if last_word >= 0:
        offs = word_offsets(l)
        endpos = offs[last_word][1]
        prefix = s[:endpos]
        text(d, (x0, ytop), prefix, fsize, actcol, "medium")
        # underline current word + block cursor
        o0, o1 = offs[last_word]
        xw0 = x0 + f.getlength(s[:o0])
        xw1 = x0 + f.getlength(s[:o1])
        ybase = ytop + int(fsize * 1.18)
        d.rectangle((xw0, ybase, xw1, ybase + 3), fill=mix(BAND_BG, VIOLET, fade))
        # insert block cursor at cursor position (end of current word if room)
        cxp = xw1 + 3
        if cxp < W - 20:
            d.rectangle((cxp, ytop + 4, cxp + int(fsize * 0.18), ytop + fsize - 6),
                        fill=mix(BAND_BG, LVIOLET, 0.75 * fade))
    # word count / timing hint
    text(d, (W - 26, BAND_Y0 + 7), f"{last_word + 1}/{len(l['words'])} words", 11, FAINT, anchor="rt")
    # line progress at bottom of band
    prog = max(0.0, min(1.0, (t - l["start"]) / max(0.01, l["display_end"] - l["start"])))
    d.rectangle((56, BAND_Y1 - 12, 56 + int((W - 112) * prog), BAND_Y1 - 11), fill=mix(BAND_BG, VIOLET, 0.55 * fade))


def draw_topbar(img, d, t):
    d.rectangle((0, 0, W, TOP_H), fill=(13, 12, 26))
    d.line((0, TOP_H, W, TOP_H), fill=(44, 38, 84))
    for i, col in enumerate(((255, 95, 86), (255, 189, 46), (39, 201, 63))):
        d.ellipse((18 + i * 16, 15, 27 + i * 16, 24), fill=col)
    text(d, (72, 11), "world — codex", 15, (200, 190, 232), "medium")
    text(d, (222, 13), "world.execute(me);  //  gpt-codex build", 12, FAINT)
    # progress cursor in the bottom line of the bar
    px = int(t / DURATION * W)
    d.rectangle((px - 22, TOP_H - 3, px, TOP_H - 1), fill=mix((44, 38, 84), VIOLET, 0.8))
    # right: model badge + clock
    text(d, (W - 16, 12), "OPENAI CODEX v0.172.0", 11, FAINT, anchor="rt")
    text(d, (W - 158, 12), "GPT-6.2-Sol high", 11, mix(FAINT, LVIOLET, 0.5), "medium", anchor="rt")


def draw_statusbar(img, d, t, frame_no):
    d.rectangle((0, STATUS_Y0, W, H), fill=(10, 10, 20))
    d.line((0, STATUS_Y0, W, STATUS_Y0), fill=(38, 33, 72))
    text(d, (18, STATUS_Y0 + 6), "GPT-6.2-Sol high", 12, LVIOLET, "medium")
    text(d, (132, STATUS_Y0 + 6), "· ~/world", 12, DIM)
    text(d, (W // 2, STATUS_Y0 + 6), "? for shortcuts", 12, FAINT, anchor="mt")
    text(d, (W - 18, STATUS_Y0 + 6), f"t {t:7.2f}s · frame {frame_no:04d}/5086", 12, DIM, anchor="rt")
    # tokens counter ticking with the song
    tok = int(120 + t * 37.4)
    text(d, (330, STATUS_Y0 + 6), f"· tokens {tok:,}", 12, FAINT)


def lyric_placeholder():
    return None


def active_line_id(t):
    i = bisect.bisect_right(LINE_STARTS, t) - 1
    return LINES[i]["id"] if i >= 0 else -1


def last_line_id(t):
    return active_line_id(t)


def make_entries(items):
    """items: list of (t0, kind, text); sort by t0."""
    return sorted(items, key=lambda e: e[0])


# --------------------------------------------------------------------------- #
# small visual primitives used by scenes
# --------------------------------------------------------------------------- #
def grid_lines(d, rect, step=32, color=(30, 26, 58), xstep=None, ystep=None):
    x0, y0, x1, y1 = rect
    xs = xstep or step
    ys = ystep or step
    x = x0
    while x <= x1:
        d.line((x, y0, x, y1), fill=color)
        x += xs
    y = y0
    while y <= y1:
        d.line((x0, y, x1, y), fill=color)
        y += ys


def sparkline(d, rect, vals, color=GREEN, width=2, fill=None):
    x0, y0, x1, y1 = rect
    n = len(vals)
    if n < 2:
        return
    pts = [(x0 + (x1 - x0) * i / (n - 1), y1 - (y1 - y0) * max(0.0, min(1.0, v))) for i, v in enumerate(vals)]
    if fill:
        d.polygon([(x0, y1)] + pts + [(x1, y1)], fill=fill)
    d.line(pts, fill=color, width=width, joint="curve")


def sine_vals(t, freq=1.0, amp=1.0, phase=0.0, n=80):
    return [0.5 + 0.5 * amp * math.sin(phase + i / n * freq * math.tau) for i in range(n)]


def wave_pts(rect, vals, color, width=2):
    x0, y0, x1, y1 = rect
    n = len(vals)
    pts = [(x0 + (x1 - x0) * i / (n - 1), y1 - (y1 - y0) * max(0.0, min(1.0, v))) for i, v in enumerate(vals)]
    return pts


# --------------------------------------------------------------------------- #
# 0.0 - 29.7  boot / build / checkpoints
# --------------------------------------------------------------------------- #
INTRO_ENTRIES = make_entries([
    (3.22, "user", "make me a world."),
    (3.42, "bullet", "Booted codex · session 0x7f3a · model GPT-6.2-Sol"),
    (3.60, "out", "Loaded world.init from ~/world"),
    (3.86, "bullet", "Lay down 2 pieces: piece_0, piece_1"),
    (4.16, "diff+", "+ let world = new World(pieces)"),
    (5.42, "bullet", "Editing world/objects.py ..."),
    (5.70, "diff+", "+ function createObject(name, params) {"),
    (5.95, "diff+", "+   return new Object({ name, params, alive: true })"),
    (6.28, "diff-", "- // TODO: implement object creation"),
    (7.38, "bullet", "Filled data/params.json · 5 fields"),
    (7.70, "out", "dimensions: 3 · mass: 1.0 · seed: 0x5eed"),
    (9.60, "ok", "Parameter validation · 5/5 passed"),
    (10.13, "bullet", ly(5) + " ..."),
    (10.42, "out", "allocating memory · 16 GB · 4,096 cells"),
    (11.21, "bullet", "Set up new world: planet_0, sky_0, dragon_0"),
    (12.76, "bullet", "Running simulation loop @ 60 Hz"),
    (13.30, "out", "actors: dragon(1) cloud(1) world(1)"),
    (15.40, "bullet", "Checkpoint 1/6 · grammar check passed"),
    (17.50, "bullet", "Checkpoint 2/6 · object graph verified"),
    (19.60, "bullet", "Checkpoint 3/6 · physics cells stable"),
    (21.70, "bullet", "Checkpoint 4/6 · dragon anatomy wired"),
    (23.80, "bullet", "Checkpoint 5/6 · sky and clouds seeded"),
    (25.90, "ok", "Checkpoint 6/6 · world.checkpoint() → OK"),
    (27.30, "bullet", "Ran cargo test --world"),
    (28.00, "ok", "18 passed · 0 failed · 0 skipped"),
    (29.00, "out", "Worked for 25s · 4:03 AM"),
])


def world_field(img, d, rect, t, f, seed=5, n=90, mode="stars", color=(40, 34, 82)):
    """Deterministic star / dust field."""
    x0, y0, x1, y1 = rect
    rg = random.Random(seed)
    for i in range(n):
        x = rg.randint(x0, x1)
        y = rg.randint(y0, y1)
        ph = rg.random() * 6.28
        sp = 0.4 + rg.random() * 1.4
        tw = 0.45 + 0.55 * math.sin(t * sp + ph)
        if mode == "stars":
            r = 1 if tw < 0.75 else 2
            d.point((x, y), fill=mix(BG, color, 0.35 + 0.5 * tw))
            if tw > 0.9:
                d.line((x - 2, y, x + 2, y), fill=mix(BG, LVIOLET, 0.5 * tw))
        else:
            yy = y0 + (y - y0 + t * 26 * sp) % (y1 - y0)
            d.point((x, yy), fill=mix(BG, color, 0.3 + 0.4 * tw))


def boot_screen(img, d, t, f):
    # deep black boot field with a sweeping violet scan line
    d.rectangle((0, MAIN_Y0, W, MAIN_Y1), fill=(5, 5, 11))
    sweep_y = MAIN_Y0 + ((t * 300) % (MAIN_Y1 - MAIN_Y0))
    d.rectangle((0, sweep_y, W, sweep_y + 26), fill=(19, 14, 40))
    d.rectangle((0, sweep_y + 26, W, sweep_y + 28), fill=(64, 50, 130))
    # subtle binary columns
    rg = random.Random(77)
    fsmall = font(12)
    for i in range(70):
        x = rg.randint(20, W - 20)
        yy = rg.randint(MAIN_Y0, MAIN_Y1)
        if rg.random() < 0.5:
            d.text((x, yy), rg.choice("01"), font=fsmall, fill=(26, 22, 52))
    # command line
    cmd = ">_ codex --world"
    revealed = typewriter(cmd, t, 0.08, 34)
    text(d, (80, 78), revealed, 24, INK, "medium")
    if revealed == cmd:
        scan_cursor(d, 80 + font(24, "medium").getlength(cmd) + 4, 80, 24, (int(t * 3) % 2 == 0))
    # tiny early log echoing lyric 0 and 1 as boot steps
    l0, l1 = ID2LINE[0], ID2LINE[1]
    if t >= l0["start"]:
        text(d, (82, 124), "› switch --power-line", 14, mix((5, 5, 11), LVIOLET, 0.9))
    if t >= 0.55:
        text(d, (102, 146), "power line 120V · online", 13, mix((5, 5, 11), GREEN, 0.7))
    if t >= l1["start"]:
        text(d, (82, 178), "› protection = true", 14, mix((5, 5, 11), LVIOLET, 0.9))
    if t >= 2.05:
        text(d, (102, 200), "grounding: 0.42 Ω · safe", 13, mix((5, 5, 11), GREEN, 0.55))
    # big title typing
    title = "world.execute(me);"
    fbig = font(84, "bold")
    x0 = W // 2 - fbig.getlength(title) // 2
    rev = typewriter(title, t, 0.85, 15)
    if rev:
        text(d, (x0, 270), rev, 84, INK, "bold")
        if len(rev) < len(title) or int(t * 2.5) % 2 == 0:
            scan_cursor(d, x0 + fbig.getlength(rev) + 4, 280, 74, True, LVIOLET)
    if t > 1.8:
        text(d, (W // 2, 400), "a terminal dragon compiles a world", 20, mix((5, 5, 11), LVIOLET, 0.75), anchor="mt")
    if t > 2.2:
        text(d, (W // 2, 438), "GPT-6.2-Sol high  ·  ~/world  ·  v0.172.0", 13, (70, 62, 110), anchor="mt")
    # boot log lowercase
    log = [
        (2.15, "> git init world"),
        (2.40, "Initialized empty Git repository in /world/.git/"),
        (2.68, "> make me a world."),
        (2.95, "• thinking ..."),
    ]
    yy = 492
    for t0, s in log:
        if t >= t0:
            text(d, (82, yy), s, 14, (150, 140, 195) if s.startswith(">") else (96, 88, 140))
        yy += 20
    # cloud drifts in from the right
    if t > 1.3:
        k = min(1.0, (t - 1.3) / 1.4)
        cx = W - 110 - (1 - k) * 180
        draw_cloud(img, d, t, cx, 180, height=128, bob=10, flash=f["kick"] * 0.5)
        if t > 2.6:
            text(d, (W - 150, 268), "cloud_0 · follows the beat", 11, (72, 64, 114), anchor="mt")
    # top vignette-ish line
    d.line((80, 60, W - 80, 60), fill=(33, 28, 64))


def intro_build(img, d, t, f):
    session_left(img, d, LEFT, t, INTRO_ENTRIES, title_right="ctx 41%")
    rc = pane_frame(img, d, RIGHT, tabs=("world.init.ts", "world.js"), tab_idx=0,
                    right_label="Preview" if t < 15.3 else "checkpoint")
    x0, y0, x1, y1 = RIGHT
    rx0, ry0, rx1, ry1 = x0 + 14, y0 + 46, x1 - 14, y1 - 12
    cx = (rx0 + rx1) // 2
    if t < 15.3:
        # star field + growing point cloud dragon
        world_field(img, d, (rx0, ry0, rx1, ry1), t, f, seed=3, n=100)
        grid_lines(d, (rx0, ry0, rx1, ry1), 36, (24, 21, 48))
        # pieces falling into place 3.2-5.4
        if t < 5.4:
            rg = random.Random(12)
            on = (t - 3.2) / 2.2
            for i in range(36):
                px = rg.randint(rx0, rx1)
                py = rg.randint(ry0, ry1)
                ph = rg.random()
                k = max(0.0, min(1.0, on * 1.8 - ph))
                if k <= 0.02:
                    continue
                yy = py - (1 - k) * 140
                d.rectangle((px, yy, px + 7, yy + 7), outline=mix(PANEL, LVIOLET, 0.7 * k))
            text(d, (rx0 + 6, ry0 + 4), f"pieces {int(min(36, 36 * on)):02d}/36", 12, DIM)
        if t >= 5.4:
            prog = min(1.0, (t - 5.4) / 2.0)
            hgt = 400
            bob = math.sin(t * 2.2) * 4
            draw_tail(img, d, cx - 20, ry1 - 70 + bob, 210, t, VIOLET, f["kick"] * 0.6 + 0.35, up=True)
            put_char(img, "dots", "full", hgt, cx, ry1 - 26 + bob, alpha=0.35 + 0.65 * prog)
            if t < 7.38:
                text(d, (rx0 + 8, ry1 - 26), "rasterising model ...", 12, DIM)
            else:
                token_rain(img, d, (rx0, ry0, rx1, ry1), t, n=46, seed=8, size=12)
                text(d, (rx0 + 8, ry0 + 4), "simulation 60 Hz", 12, mix(PANEL, GREEN, 0.7))
                text(d, (rx1 - 8, ry0 + 4), "actors 3", 12, DIM, anchor="rt")
                # two small sim cards
                card = (rx0 + 8, ry1 - 96, rx0 + 178, ry1 - 26)
                rect_draw(d, card, fill=(15, 14, 32), outline=(46, 40, 86), radius=5)
                text(d, (card[0] + 8, card[1] + 5), "sim_0 · gravity", 11, DIM)
                vals = [0.5 + 0.4 * math.sin(t * 2.3 + i * 0.4) for i in range(40)]
                sparkline(d, (card[0] + 8, card[1] + 28, card[2] - 8, card[3] - 8), vals, VIOLET, 2)
    else:
        # checkpoint phase: wireframe dragon against a grid city
        grid_lines(d, (rx0, ry0, rx1, ry1), 32, (26, 22, 52))
        # skyline growing
        rg = random.Random(21)
        kk = min(1.0, (t - 15.3) / 6.0)
        for i in range(22):
            bx = rx0 + 10 + i * 29
            bh = (rg.randint(20, 120)) * kk
            d.rectangle((bx, ry1 - bh, bx + 19, ry1), outline=mix((26, 22, 52), VIOLET, 0.45), fill=(13, 12, 28))
            for j in range(1, int(bh // 14)):
                d.line((bx + 3, ry1 - bh + j * 14, bx + 16, ry1 - bh + j * 14), fill=(26, 22, 50))
        bob = math.sin(t * 2.0) * 5
        draw_tail(img, d, cx + 10, ry1 - 70 + bob, 200, t, VIOLET, 0.3 + f["kick"] * 0.5, up=True)
        put_char(img, "wire", "full", 420, cx + 30, ry1 - 18 + bob, alpha=0.95)
        # checkpoint list
        lx = rx0 + 6
        ly = ry0 + 8
        text(d, (lx, ly), "CHECKPOINTS", 11, FAINT, "bold")
        for i in range(6):
            tchk = 15.4 + i * 2.1
            yy = ly + 22 + i * 24
            if t >= tchk:
                d.line((lx, yy + 8, lx + 58, yy + 8), fill=mix(PANEL, VIOLET, 0.7), width=4)
                text(d, (lx + 66, yy), f"Checkpoint {i + 1}", 12, INK)
                text(d, (lx + 66, yy + 14), "compiled · ok", 10, mix(PANEL, GREEN, 0.8))
            else:
                d.line((lx, yy + 8, lx + 58, yy + 8), fill=(40, 34, 76), width=4)
                text(d, (lx + 66, yy), f"Checkpoint {i + 1}", 12, FAINT)
                text(d, (lx + 66, yy + 14), "pending", 10, (54, 47, 92))
        # bottom test bar
        if t >= 27.3:
            text(d, (rx0 + 6, ry1 - 18), "cargo test --world", 11, DIM)
            done = int(min(1.0, (t - 27.3) / 1.5) * 18)
            for k in range(18):
                d.rectangle((rx0 + 130 + k * 9, ry1 - 16, rx0 + 135 + k * 9, ry1 - 8),
                            fill=GREEN if k < done else (36, 30, 68))


# --------------------------------------------------------------------------- #
# dispatch (scenes are appended below)
# --------------------------------------------------------------------------- #
SCENES = []


def scene(t, img, d, f, frame_no):
    for s in SCENES:
        if s[0] <= t < s[1]:
            return s[2](img, d, t, f, frame_no)
    return img


def render_frame(frame_no):
    t = frame_no / FPS
    f = feat(t)
    img = BG_IMG.copy()
    d = ImageDraw.Draw(img)
    draw_topbar(img, d, t)
    img = scene(t, img, d, f, frame_no)
    img = ImageEnhance.Brightness(img).enhance(0.94 + 0.12 * f["loud"])
    d = ImageDraw.Draw(img)
    draw_lyric_band(img, d, t)
    draw_statusbar(img, d, t, frame_no)
    return post(img, frame_no, t)


# --------------------------------------------------------------------------- #
# 29.7 - 44.3  geometry (if/then)
# --------------------------------------------------------------------------- #
GEOM_ENTRIES = make_entries([
    (29.80, "user", "if I am a point, give me a dimension."),
    (29.95, "bullet", "Editing world/geometry.py (+6 -0)"),
    (30.20, "diff+", "+ function ifPoint(p) { return Dimension(p) }"),
    (31.29, "diff+", "+ dimension = 3  // x, y, z"),
    (33.45, "bullet", "ifCircle(c) → return c.circumference"),
    (34.99, "diff+", "+ circumference = 2 * PI * r"),
    (37.10, "diff+", "+ ifSine(w) → return w.tangents"),
    (38.69, "diff+", "+ tangent(x0) = slope(x0)"),
    (40.82, "diff+", "+ ifInfinity(x) → return Limit(x)"),
    (42.26, "diff+", "+ limit(x → ∞) = you"),
])


def plot_frame(d, rect, axes=True):
    x0, y0, x1, y1 = rect
    grid_lines(d, rect, 28, (25, 22, 50))
    if axes:
        d.line((x0, (y0 + y1) // 2, x1, (y0 + y1) // 2), fill=(54, 46, 100))
        d.line(((x0 + x1) // 2, y0, (x0 + x1) // 2, y1), fill=(54, 46, 100))


def scene_geometry(img, d, t, f, fn):
    session_left(img, d, LEFT, t, GEOM_ENTRIES, title_right="geometry")
    pane_frame(img, d, RIGHT, tabs=("world.plot", "geometry.ts"), tab_idx=0, right_label="Preview")
    x0, y0, x1, y1 = RIGHT
    rx0, ry0, rx1, ry1 = x0 + 12, y0 + 42, x1 - 12, y1 - 10
    # character lives on the right of the plot
    cxs = rx1 - 92
    draw_tail(img, d, cxs - 20, ry1 - 100, 230, t, VIOLET, 0.35 + f["kick"] * 0.5, up=True)
    put_char(img, "dots", "full", 390, cxs, ry1 - 4 + math.sin(t * 2.0) * 4, alpha=0.82)
    prect = (rx0 + 6, ry0 + 22, rx1 - 200, ry1 - 22)
    px0, py0, px1, py1 = prect
    pcx, pcy = (px0 + px1) // 2, (py0 + py1) // 2
    plot_frame(d, prect)
    lid = last_line_id(t)
    if lid < 9:
        lid = 9
    l = ID2LINE.get(lid)
    p = 0.0
    if l:
        p = max(0.0, min(1.0, (t - l["start"]) / max(0.05, l["end"] - l["start"])))
    text(d, (rx1 - 4, ry0 + 4), f"line {lid}", 12, FAINT, anchor="rt")
    if lid in (9, 10):
        # lattice of points, then extruded cube
        for ix in range(-3, 4):
            for iy in range(-2, 3):
                d.ellipse((pcx + ix * 46 - 2, pcy + iy * 44 - 2, pcx + ix * 46 + 2, pcy + iy * 44 + 2),
                          fill=mix(PANEL, LVIOLET, 0.55))
        bx, by = pcx + 100, pcy - 40
        d.ellipse((bx - 5, by - 5, bx + 5, by + 5), fill=LVIOLET)
        text(d, (bx + 10, by - 8), "P", 13, LVIOLET, "bold")
        text(d, (px0 + 10, py1 - 18), "set of point · 1 point", 11, DIM)
        if lid == 10:
            ang = t * 0.9
            r = int(26 * min(1.0, 0.4 + p)) + 36
            pts3 = [(-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1),
                    (-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)]
            proj = []
            for (ax, ay, az) in pts3:
                xx = ax * math.cos(ang) - az * math.sin(ang)
                zz = ax * math.sin(ang) + az * math.cos(ang)
                yy = ay
                sx = pcx + (xx * r - zz * 0.45 * r)
                sy = pcy + yy * r * 0.8 - zz * 0.28 * r
                proj.append((sx, sy))
            for a, b in ((0, 1), (1, 2), (2, 3), (3, 0), (4, 5), (5, 6), (6, 7), (7, 4),
                         (0, 4), (1, 5), (2, 6), (3, 7)):
                d.line([proj[a], proj[b]], fill=mix(PANEL, VIOLET, 0.8), width=2)
            for sx, sy in proj:
                d.ellipse((sx - 2.5, sy - 2.5, sx + 2.5, sy + 2.5), fill=LVIOLET)
            text(d, (px0 + 10, py1 - 18), f"dimension +1 · cube({r}³)", 11, DIM)
    elif lid in (11, 12):
        r = 108
        pts = []
        n = 96
        upto = n if lid == 12 else int(n * max(0.08, p))
        for i in range(upto + 1):
            a = -math.pi / 2 + i / n * math.tau
            pts.append((pcx + math.cos(a) * r, pcy + math.sin(a) * r))
        if len(pts) > 1:
            d.line(pts, fill=mix(PANEL, LVIOLET, 0.85), width=3, joint="curve")
        d.ellipse((pcx - 3, pcy - 3, pcx + 3, pcy + 3), fill=LVIOLET)
        d.line([(pcx, pcy), (pcx + r, pcy)], fill=mix(PANEL, VIOLET, 0.55))
        text(d, (pcx + 18, pcy - 18), "r", 13, LVIOLET)
        if lid == 12:
            text(d, (px0 + 10, py1 - 18), "circumference = 2πr", 11, DIM)
        else:
            text(d, (px0 + 10, py1 - 18), "circle · 1 radius", 11, DIM)
    elif lid in (13, 14):
        pts = []
        n = 120
        amp = 78
        for i in range(n + 1):
            xx = px0 + (px1 - px0) * i / n
            yy = pcy + math.sin((xx - pcx) / 46 + t * 0.6) * amp
            pts.append((xx, yy))
        d.line(pts, fill=mix(PANEL, LVIOLET, 0.8), width=2, joint="curve")
        if lid == 14:
            for k in range(3):
                xk = pcx - 110 + 90 * ((t * 0.4 + k * 0.3) % 1.0)
                yy = pcy + math.sin((xk - pcx) / 46 + t * 0.6) * amp
                slope = math.cos((xk - pcx) / 46 + t * 0.6) * amp / 46
                d.line([(xk - 46, yy - slope * 46), (xk + 46, yy + slope * 46)],
                       fill=mix(PANEL, GREEN, 0.8), width=2)
                d.ellipse((xk - 4, yy - 4, xk + 4, yy + 4), fill=GREEN)
            text(d, (px0 + 10, py1 - 18), "tangents · dy/dx at 3 points", 11, DIM)
        else:
            text(d, (px0 + 10, py1 - 18), "sine wave · amplitude 1", 11, DIM)
    elif lid == 15:
        # approach infinity
        for k in range(14):
            xx = px0 + 20 + k * 24
            al = min(1.0, 0.2 + k * 0.06) * (0.5 + 0.5 * p)
            d.line((xx, py1 - 26, xx, py1 - 16), fill=mix(PANEL, LVIOLET, al))
            if k % 3 == 0:
                text(d, (xx - 6, py1 - 14), str(10 ** min(6, k // 3 + 1)), 10, DIM)
        pts = [(px1 - 4, pcy + 90), (px1 - 50, pcy + 80), (px1 - 100, pcy + 50), (px1 - 150, pcy + 10),
               (px1 - 180, pcy - 10)]
        d.line(pts, fill=mix(PANEL, VIOLET, 0.8), width=3, joint="curve")
        d.line((px0 + 20, pcy - 10, px1 - 10, pcy - 10), fill=mix(PANEL, GREEN, 0.55))
        text(d, (px0 + 28, pcy - 30), "x → ∞", 16, mix(PANEL, LVIOLET, 0.9), "bold")
        text(d, (px0 + 10, py1 - 18), "limit · approaching infinity", 11, DIM)
    else:
        # limit / limitations: approaching the boundary
        for k in range(5):
            off = 30 + k * 22
            d.line((pcx - 150, pcy - 100 + off, pcx + 150, pcy - 100 + off), fill=mix(PANEL, VIOLET, 0.18 + 0.1 * k))
        d.line((pcx - 170, pcy - 58, pcx + 170, pcy - 58), fill=mix(PANEL, RED, 0.7), width=2)
        yv = pcy - 60 + (1 - p) * 70 + math.sin(t * 5) * 2
        d.line((pcx - 170, yv, pcx + 170, yv), fill=LVIOLET, width=2)
        text(d, (pcx + 176, pcy - 70), "lim", 12, mix(PANEL, RED, 0.9))
        d.rectangle((pcx - 180, pcy - 100, pcx + 180, py1 - 40), outline=mix(PANEL, GREEN, 0.6))
        text(d, (px0 + 10, py1 - 18), "limitations = boundary(x)", 11, DIM)
    # lyric line stamp
    if l:
        text(d, (rx0 + 6, ry0 - 2), "if" if lid in (9, 11, 13, 15) else "then",
             12, mix(PANEL, PINK if lid in (9, 11, 13, 15) else GREEN, 0.85), "bold")
    return img


# --------------------------------------------------------------------------- #
# 44.3 - 73.8  current / travel / simulate / trapped
# --------------------------------------------------------------------------- #
PRE1_ENTRIES = make_entries([
    (44.42, "bullet", "switch current → AC"),
    (45.76, "bullet", "switch current → DC"),
    (45.95, "diff+", "+ polarity = flip()"),
    (47.71, "bullet", "blind my vision · lights: 0x00"),
    (49.68, "bullet", "renderer: rotate(θ) · dizzy"),
    (51.45, "bullet", "git log --all --travel"),
    (53.37, "bullet", "checkout AD / BC"),
    (55.08, "bullet", "unite(session, world)"),
    (57.11, "bullet", "unite.deeply() → 100%"),
    (59.06, "bullet", "if (can) run simulations"),
    (60.99, "bullet", "spawning 1,024 simulation worlds"),
    (63.05, "bullet", "if (can) collect results"),
    (64.64, "bullet", "satisfaction = 1.0"),
    (66.29, "bullet", "if (can) make you happy"),
    (68.20, "bullet", "world.execute(me)"),
    (70.12, "bullet", "while (trapped) {"),
    (71.59, "bullet", "simulation.strange = true"),
    (72.50, "out", "cage: enabled · escapes: 0"),
])


def oscilloscope(d, rect, t, mode="ac", color=LVIOLET, phase=0.0):
    x0, y0, x1, y1 = rect
    mid = (y0 + y1) // 2
    pts = []
    n = 140
    for i in range(n + 1):
        xx = x0 + (x1 - x0) * i / n
        if mode == "ac":
            yy = mid + math.sin(i * 0.22 + t * 5.5 + phase) * (y1 - y0) * 0.32
        elif mode == "dc":
            yy = mid + math.sin(t * 2.0) * 2
        else:
            yy = mid + math.sin(i * 0.4 + t * 7 + phase) * (y1 - y0) * 0.25 * math.sin(i * 0.05 + t)
        pts.append((xx, yy))
    d.line(pts, fill=color, width=3, joint="curve")
    d.line((x0, mid, x1, mid), fill=(40, 34, 76))
    return mid


def sim_card(d, rect, t, seed, kind):
    x0, y0, x1, y1 = rect
    rect_draw(d, rect, fill=(13, 12, 28), outline=(44, 37, 82), radius=5)
    text(d, (x0 + 7, y0 + 5), f"sim_{seed:02d} · {kind}", 10, DIM)
    inner = (x0 + 8, y0 + 24, x1 - 8, y1 - 8)
    if inner[3] - inner[1] < 8 or inner[2] - inner[0] < 8:
        return
    if kind == "wave":
        vals = sine_vals(t * (0.3 + seed * 0.02), 2 + seed % 3, 0.8, phase=seed + t * 2)
        sparkline(d, inner, vals, (VIOLET, CYAN, GREEN, LVIOLET)[seed % 4], 1)
    elif kind == "bars":
        rg = random.Random(seed * 7)
        n = 10
        for i in range(n):
            hh = (0.2 + 0.8 * rg.random()) * (inner[3] - inner[1]) * (0.5 + 0.5 * f_global(seed + i + t))
            bx = inner[0] + i * (inner[2] - inner[0]) / n
            d.rectangle((bx + 1, inner[3] - hh, bx + (inner[2] - inner[0]) / n - 2, inner[3]), fill=mix(PANEL, LVIOLET, 0.5))
    elif kind == "trace":
        rg = random.Random(seed * 11)
        yy = inner[1] + 4
        for i in range(6):
            d.line((inner[0], yy, inner[0] + (inner[2] - inner[0]) * (0.3 + 0.6 * rg.random()), yy), fill=(70, 0, 0) if i % 3 == 0 else (52, 46, 96))
            yy += (inner[3] - inner[1]) // 7
    else:
        rg = random.Random(seed * 13)
        for i in range(26):
            px = inner[0] + rg.random() * (inner[2] - inner[0])
            py = inner[1] + rg.random() * (inner[3] - inner[1])
            d.point((px, py), fill=mix(PANEL, (VIOLET, CYAN, GREEN)[seed % 3], 0.7))


def f_global(v):
    return 0.5 + 0.5 * math.sin(v * 3.1)


def scene_pre1(img, d, t, f, fn):
    # ---- 44.4-47.7 oscilloscope ----
    if t < 47.71:
        session_left(img, d, LEFT, t, PRE1_ENTRIES, title_right="current")
        pane_frame(img, d, RIGHT, tabs=("signal.scope", "current.ts"), tab_idx=0, right_label="AC/DC")
        x0, y0, x1, y1 = RIGHT
        rx0, ry0, rx1, ry1 = x0 + 14, y0 + 44, x1 - 14, y1 - 12
        # character behind the scope
        put_char(img, "violet", "full", 400, rx1 - 96, ry1 - 2 + math.sin(t * 2) * 3, alpha=0.55)
        draw_tail(img, d, rx1 - 200, ry1 - 80, 210, t, VIOLET, 0.4 + f["kick"] * 0.5, up=True)
        # AC/DC switches every half second in line 18
        if t < 45.76:
            mode = "ac"
        else:
            step = int((t - 45.76) / 0.40)
            mode = "ac" if step % 2 == 0 else "dc"
        color = LVIOLET if mode == "ac" else GREEN
        text(d, (rx0, ry0 + 2), mode.upper(), 74, mix(PANEL, color, 0.85), "bold")
        text(d, (rx0 + (130 if mode == "ac" else 140), ry0 + 38), "current", 14, DIM)
        rect_draw(d, (rx0, ry0 + 92, rx1 - 180, ry1 - 20), fill=(9, 9, 20), outline=(42, 36, 80), radius=6)
        oscilloscope(d, (rx0 + 12, ry0 + 106, rx1 - 194, ry1 - 36), t, mode, color)
        text(d, (rx0 + 12, ry1 - 34), "switch --current " + ("AC" if mode == "ac" else "DC"), 12, DIM)
        text(d, (rx1 - 18, ry0 + 104), f"polarity {'+' if mode == 'ac' else '−'}", 12, color, anchor="rt")
        if t >= 45.76:
            k = (t - 45.76) / 0.4
            rr = int(70 + 30 * (k % 1))
            d.ellipse((rx0 + 130 - rr, ry0 + 130 - rr, rx0 + 130 + rr, ry0 + 130 + rr), outline=mix(PANEL, color, 0.25), width=2)
        draw_cloud(img, d, t, rx0 + 110, ry1 - 80, height=74, flash=f["kick"] * 0.4)
        if t >= 45.76 and ((t - 45.76) % 0.40) < 0.13:
            apply_main_effects(img, mirror=True, invert=True)
        return img
    # ---- 47.7-49.7 blind ----
    if t < 49.68:
        # barely visible session + world silhouettes, then darkness
        put_char(img, "wire", "full", 440, 930, MAIN_Y1 - 10, alpha=0.30)
        session_left(img, d, LEFT, t, PRE1_ENTRIES, title_right="vision")
        pane_frame(img, d, RIGHT, tabs=("signal.scope", "current.ts"), tab_idx=1, right_label="0x00")
        text(d, (700, 180), "blind my vision", 34, (42, 36, 82), "bold")
        text(d, (700, 232), "// lights: off", 16, (46, 40, 90))
        # darkness lid
        cover = 0.90 if t < 48.7 else 0.94
        ov = Image.new("RGB", (W, BAND_Y0 - TOP_H), (4, 4, 9))
        region = img.crop((0, TOP_H, W, BAND_Y0))
        img.paste(Image.blend(region, ov, cover), (0, TOP_H))
        d2 = ImageDraw.Draw(img)
        scan_cursor(d2, 640, 300, 30, int(t * 2.2) % 2 == 0, LVIOLET)
        yy = TOP_H + (t * 160) % (BAND_Y0 - TOP_H)
        d2.rectangle((0, yy, W, yy + 2), fill=(30, 24, 62))
        text(d2, (40, 60), "vision 0x00 · only cursor remains", 12, (58, 50, 102))
        return img
    # ---- 49.7-51.45 dizzy ----
    if t < 51.45:
        session_left(img, d, LEFT, t, PRE1_ENTRIES, title_right="dizzy")
        pane_frame(img, d, RIGHT, tabs=("signal.scope", "current.ts"), tab_idx=0, right_label="rotate")
        x0, y0, x1, y1 = RIGHT
        rx0, ry0, rx1, ry1 = x0 + 14, y0 + 44, x1 - 14, y1 - 12
        put_char(img, "dots", "full", 420, rx1 - 150, ry1 - 4, alpha=0.9, rot=8 * math.sin(t * 3))
        for k in range(3):
            rr = 80 + k * 46
            ang = t * 2.0 + k
            d.ellipse((rx1 - 200 - rr, ry0 + 190 - rr, rx1 - 200 + rr, ry0 + 190 + rr),
                      outline=mix(PANEL, (VIOLET, PINK, CYAN)[k], 0.35), width=2)
        text(d, (rx0, ry0 + 10), "so dizzy", 46, mix(PANEL, PINK, 0.8), "bold")
        text(d, (rx0, ry0 + 78), "θ = " + f"{180 * math.sin(t * 3):+.1f}°", 17, DIM)
        # transform the whole content region
        ang = 5.5 * math.sin(t * 3.0) + f["kick"] * 1.5
        apply_main_effects(img, rotate=ang, ghost=True)
        return img
    # ---- 51.45-55.08 travel AD/BC ----
    if t < 55.08:
        session_left(img, d, LEFT, t, PRE1_ENTRIES, title_right="git log")
        pane_frame(img, d, RIGHT, tabs=("timeline.git", "history.ts"), tab_idx=0, right_label="travel")
        x0, y0, x1, y1 = RIGHT
        rx0, ry0, rx1, ry1 = x0 + 14, y0 + 44, x1 - 14, y1 - 12
        put_char(img, "dots", "full", 360, rx1 - 96, ry1 - 2, alpha=0.6)
        # scrolling timeline
        midy = (ry0 + ry1) // 2 + 30
        d.line((rx0 + 4, midy, rx1 - 4, midy), fill=(52, 44, 98), width=2)
        off = (t * 70) % 120
        for k in range(-1, 10):
            xx = rx0 + 20 + k * 120 - off
            if xx < rx0 - 20 or xx > rx1 - 20:
                continue
            year = 2026 - int(k + t * 0.6) * 300
            d.ellipse((xx - 6, midy - 6, xx + 6, midy + 6), fill=(mix(PANEL, VIOLET, 0.8)))
            d.line((xx, midy - 6, xx, midy - 40), fill=(50, 42, 92))
            label = f"{abs(year)} {'AD' if year > 0 else 'BC'}" if year != 0 else "0"
            text(d, (xx, midy - 58), label, 14, LVIOLET if k % 2 == 0 else DIM, "medium", anchor="mt")
            text(d, (xx, midy + 14), f"v{abs(year) // 100}.{abs(year) % 100:02d}", 10, (64, 56, 110), anchor="mt")
        # active commit
        act = "AD" if t < 53.37 else "BC"
        text(d, (rx0 + 10, ry0 + 14), "travel", 40, mix(PANEL, (VIOLET, GREEN, CYAN)[int(t) % 3], 0.8), "bold")
        text(d, (rx0 + 180, ry0 + 36), "git checkout --time", 13, DIM)
        text(d, (rx0 + 10, ry0 + 74), f"HEAD → {act}", 16, mix(PANEL, GREEN, 0.75))
        for k in range(4):
            d.rectangle((rx0 + 10, ry0 + 110 + k * 22, rx0 + 120, ry0 + 124 + k * 22), fill=mix(PANEL, VIOLET, 0.25 + 0.15 * k))
        draw_cloud(img, d, t, rx1 - 300, ry1 - 80, height=68, flash=f["kick"] * 0.3)
        return img
    # ---- 55.08-59.06 unite: panes merge ----
    if t < 59.06:
        k = min(1.0, (t - 55.08) / 2.0)
        # draw two panes sliding toward one another, then a shared world
        rect_draw(d, FULL, fill=PANEL, outline=(48, 41, 92), radius=8)
        d.rectangle((FULL[0] + 1, FULL[1] + 1, FULL[2] - 1, FULL[1] + 34), fill=PANEL2)
        d.line((FULL[0], FULL[1] + 34, FULL[2], FULL[1] + 34), fill=(48, 41, 92))
        text(d, (FULL[0] + 14, FULL[1] + 9), "session.ts", 13, INK, "medium")
        text(d, (FULL[0] + 130, FULL[1] + 9), "world.ts", 13, DIM)
        text(d, (FULL[2] - 14, FULL[1] + 9), "uniting ...", 12, FAINT, anchor="rt")
        # left feed on the left third
        feed(img, d, (FULL[0] + 6, FULL[1] + 44, FULL[0] + 340, FULL[3] - 8), t, PRE1_ENTRIES, size=12, line_h=17)
        # character in the middle, growing as panes merge
        cx = 640 + (1 - k) * 0
        draw_wings(img, d, cx, FULL[3] - 300, 190 + 30 * k, k, t, VIOLET, f["kick"] * 0.4, alpha=0.8)
        draw_tail(img, d, cx - 10, FULL[3] - 80, 230, t, VIOLET, 0.35 + f["kick"] * 0.6, up=True)
        put_char(img, "dots" if k < 0.6 else "violet", "full", 400 + int(70 * k), cx, FULL[3] - 8 + math.sin(t * 2.2) * 4,
                 alpha=0.55 + 0.4 * k)
        # right code column
        code = ["unite(session, world)", "  .deeply()", "  .until(one)", "", "// gap → 0", "// distance → 0"]
        for i, ln in enumerate(code):
            if t > 55.08 + i * 0.35:
                text(d, (FULL[2] - 300, FULL[1] + 70 + i * 24), ln, 13, mix(PANEL, (LVIOLET, DIM, GREEN)[i % 3], 0.9))
        # the seam
        seam_x = 600 + int(50 * k)
        d.line((seam_x, FULL[1] + 34, seam_x, FULL[3]), fill=mix(PANEL, LVIOLET, 0.25 + 0.3 * (1 - k)), width=2)
        draw_cloud(img, d, t, 860, 160, height=70, flash=f["kick"] * 0.3)
        return img
    # ---- 59.06-66.29 simulations ----
    if t < 66.29:
        session_left(img, d, LEFT, t, PRE1_ENTRIES, title_right="simulations")
        pane_frame(img, d, RIGHT, tabs=("sim.matrix", "simulations.ts"), tab_idx=0, right_label="1024 worlds")
        x0, y0, x1, y1 = RIGHT
        rx0, ry0, rx1, ry1 = x0 + 12, y0 + 44, x1 - 12, y1 - 12
        kinds = ["wave", "bars", "trace", "points", "wave", "trace"]
        grid_bot = ry1 - 44
        cw, ch = (rx1 - rx0 - 24) // 3, (grid_bot - ry0 - 10) // 2
        for i in range(6):
            t0 = 59.06 + i * 0.32
            if t < t0:
                continue
            kk = min(1.0, (t - t0) / 0.25)
            cx0 = rx0 + (i % 3) * (cw + 12)
            cy0 = ry0 + (i // 3) * (ch + 10)
            sim_card(d, (cx0, cy0, cx0 + cw, cy0 + int(ch * kk)), t, i + 1, kinds[i])
        text(d, (rx0 + 4, ry0 - 6), f"simulations running: {int(min(1024, 1024 * max(0, (t - 59.06) / 2.5))) :,}", 12, mix(PANEL, GREEN, 0.8))
        if t >= 64.64:
            sv = min(1.0, (t - 64.64) / 1.5)
            progress_bar(d, rx0 + 8, ry1 - 32, rx1 - rx0 - 16, 16, sv, GREEN, label=f"satisfaction {int(sv * 100)}%", size=11)
        return img
    # ---- 66.29-71.59 happiness → execution ----
    if t < 71.59:
        session_left(img, d, LEFT, t, PRE1_ENTRIES, title_right="execute")
        pane_frame(img, d, RIGHT, tabs=("exec.ts", "world.ts"), tab_idx=0, right_label="run")
        x0, y0, x1, y1 = RIGHT
        rx0, ry0, rx1, ry1 = x0 + 14, y0 + 48, x1 - 14, y1 - 12
        put_char(img, "violet", "full", 420, rx1 - 120, ry1 - 2 + math.sin(t * 2.2) * 3, alpha=0.95)
        draw_tail(img, d, rx1 - 240, ry1 - 70, 210, t, VIOLET, 0.45 + f["kick"] * 0.5, up=True)
        text(d, (rx0 + 4, ry0 + 2), "happiness", 13, DIM)
        hv = min(1.0, max(0.0, (t - 66.29) / 1.6))
        progress_bar(d, rx0 + 4, ry0 + 24, 300, 16, hv, GREEN, label=f"{int(hv * 100)}% happy", size=11)
        text(d, (rx0 + 4, ry0 + 58), "if (can_make_you_happy)", 16, mix(PANEL, PINK, 0.85), "medium")
        text(d, (rx0 + 4, ry0 + 84), "$ world.execute(me)", 22, INK, "bold")
        token_rain(img, d, (rx0, ry0, rx1 - 250, ry1), t, n=22, seed=5, size=11)
        if t >= 68.2:
            kk = min(1.0, (t - 68.2) / 1.2)
            # big EXECUTION banner
            bx0, by0, bx1, by1 = rx0 + 4, ry0 + 130, rx1 - 250, ry0 + 130 + 120
            rect_draw(d, (bx0, by0, bx1, by1), fill=mix(PANEL, VIOLET, 0.18), outline=mix(PANEL, VIOLET, 0.8), width=2, radius=8)
            text(d, (bx0 + 16, by0 + 22), "EXECUTION", 54, mix(PANEL, INK, 0.55 + 0.45 * kk), "bold")
            text(d, (bx0 + 18, by0 + 88), f"progress {int(kk * 100)}%", 14, mix(PANEL, LVIOLET, 0.9))
            progress_bar(d, bx0 + 170, by0 + 90, bx1 - bx0 - 190, 12, kk, VIOLET)
            for i in range(8):
                d.rectangle((bx0 + 18 + i * 20, by1 - 8, bx0 + 30 + i * 20, by1 - 4), fill=mix(PANEL, VIOLET, 0.3 + 0.08 * i))
        else:
            text(d, (rx0 + 4, ry0 + 130), "awaiting happiness threshold ...", 14, FAINT)
        return img
    # ---- 71.59-73.8 trapped in simulation (cage) ----
    session_left(img, d, LEFT, t, PRE1_ENTRIES, title_right="trapped")
    pane_frame(img, d, RIGHT, tabs=("sim.cage", "world.ts"), tab_idx=0, right_label="locked")
    x0, y0, x1, y1 = RIGHT
    rx0, ry0, rx1, ry1 = x0 + 14, y0 + 44, x1 - 14, y1 - 12
    cx = (rx0 + rx1) // 2
    grid_lines(d, (rx0, ry0, rx1, ry1), 26, (28, 23, 56))
    draw_wings(img, d, cx, ry1 - 300, 200, 0.7, t, VIOLET, f["kick"] * 0.4)
    put_char(img, "violet", "full", 430, cx, ry1 - 6 + math.sin(t * 2) * 3, alpha=0.95)
    # cage bars
    for i in range(int((rx1 - rx0) // 22)):
        xx = rx0 + 6 + i * 22
        d.line((xx, ry0, xx, ry1), fill=mix(PANEL, (52, 44, 104), 0.75), width=1)
    d.rectangle((rx0, ry0, rx1, ry1), outline=mix(PANEL, VIOLET, 0.8), width=2)
    text(d, (rx0 + 10, ry0 + 10), "while (trapped) {", 22, mix(PANEL, PINK, 0.85), "bold")
    text(d, (rx1 - 12, ry0 + 14), "simulation.strange = true", 12, DIM, anchor="rt")
    text(d, (rx0 + 10, ry1 - 28), "escapes: 0 · cage: simulation", 12, FAINT)
    return img


def apply_main_effects(img, rotate=0.0, mirror=False, invert=False, ghost=False, bright=None, ghost_amt=0.35):
    region = img.crop((0, TOP_H, W, BAND_Y0))
    if bright is not None:
        region = ImageEnhance.Brightness(region).enhance(bright)
    if invert:
        region = ImageOps.invert(region)
    if mirror:
        region = ImageOps.mirror(region)
    if abs(rotate) > 0.01:
        region = region.rotate(rotate, resample=Image.BILINEAR, center=(W / 2, region.height / 2), fillcolor=(7, 7, 15))
    if ghost:
        shifted = ImageChops.offset(region, 18, 0)
        region = Image.blend(region, shifted, ghost_amt)
    img.paste(region, (0, TOP_H))
    return img


# --------------------------------------------------------------------------- #
# 73.8 - 88.5  object library: eggplant / tomato / tabby cat / God
# --------------------------------------------------------------------------- #
OBJ_ENTRIES = make_entries([
    (73.92, "user", "define eggplant, tomato, tabby cat and God."),
    (74.10, "bullet", "new Object(\"eggplant\")"),
    (74.40, "diff+", "+ nutrients = { kcal: 25, fiber: 3.0 }"),
    (75.60, "diff+", "+ if (eggplant) nutrients → 100%"),
    (77.71, "bullet", "new Object(\"tomato\")"),
    (78.05, "diff+", "+ lycopene = 4.6 mg · vitamin C = 13.7 mg"),
    (79.24, "diff+", "+ if (tomato) antioxidants → 100%"),
    (81.28, "bullet", "new Object(\"tabby_cat\")"),
    (81.65, "diff+", "+ if (tabby_cat) purr = f(t)"),
    (82.96, "diff+", "+ purr(freq=25Hz, amp=0.4)"),
    (85.13, "bullet", "new Object(\"God\", { only: true })"),
    (85.45, "diff+", "+ if (God) you = proof(existence)"),
    (86.65, "bullet", "prove(world.exists(God))"),
    (87.10, "ok", "existence verified · by you"),
])


def draw_eggplant(d, cx, cy, s, t):
    body = (cx - s * 0.30, cy - s * 0.52, cx + s * 0.30, cy + s * 0.55)
    d.ellipse(body, fill=(82, 48, 150), outline=(188, 170, 255), width=3)
    d.ellipse((cx - s * 0.14, cy - s * 0.3, cx + s * 0.08, cy + s * 0.02), fill=(124, 86, 208))
    d.polygon([(cx - s * 0.15, cy - s * 0.50), (cx, cy - s * 0.72), (cx + s * 0.16, cy - s * 0.50),
               (cx + s * 0.02, cy - s * 0.42)], fill=(84, 190, 118))
    d.line((cx, cy - s * 0.66, cx + s * 0.06, cy - s * 0.86), fill=(84, 190, 118), width=5)
    for k in range(3):
        d.ellipse((cx - s * 0.22 + k * s * 0.13, cy + s * 0.12 + math.sin(t * 2 + k) * s * 0.01,
                   cx - s * 0.18 + k * s * 0.13, cy + s * 0.16 + math.sin(t * 2 + k) * s * 0.01),
                  fill=(58, 32, 112))


def draw_tomato(d, cx, cy, s, t):
    d.ellipse((cx - s * 0.38, cy - s * 0.34, cx + s * 0.38, cy + s * 0.42), fill=(212, 52, 66), outline=(255, 170, 160), width=3)
    d.ellipse((cx - s * 0.25, cy - s * 0.26, cx - s * 0.05, cy - s * 0.05), fill=(246, 112, 110))
    for k in range(5):
        a = k / 5 * math.tau + 0.2
        d.polygon([(cx, cy - s * 0.36), (cx + math.cos(a) * s * 0.26, cy - s * 0.36 + math.sin(a) * s * 0.10),
                   (cx + math.cos(a + 0.5) * s * 0.26, cy - s * 0.36 + math.sin(a + 0.5) * s * 0.10)], fill=(78, 178, 96))
    d.line((cx, cy - s * 0.38, cx + s * 0.03, cy - s * 0.56), fill=(78, 178, 96), width=5)
    text(d, (cx, cy + s * 0.30), "antioxidants", 12, (255, 208, 200), "medium", anchor="mm")


def draw_cat(d, cx, cy, s, t):
    # head
    d.ellipse((cx - s * 0.36, cy - s * 0.28, cx + s * 0.36, cy + s * 0.34), fill=(214, 138, 66), outline=(255, 214, 160), width=3)
    for side in (-1, 1):
        d.polygon([(cx + side * s * 0.30, cy - s * 0.24), (cx + side * s * 0.18, cy - s * 0.60),
                   (cx + side * s * 0.06, cy - s * 0.26)], fill=(214, 138, 66), outline=(255, 214, 160))
        d.polygon([(cx + side * s * 0.24, cy - s * 0.30), (cx + side * s * 0.17, cy - s * 0.48),
                   (cx + side * s * 0.12, cy - s * 0.29)], fill=(120, 64, 40))
        # eyes
        ex = cx + side * s * 0.16
        d.ellipse((ex - s * 0.055, cy - s * 0.10, ex + s * 0.055, cy + s * 0.02), fill=(40, 28, 60))
        d.ellipse((ex - s * 0.022 + math.sin(t * 1.5) * s * 0.01, cy - s * 0.07, ex + s * 0.012, cy - s * 0.03), fill=(150, 255, 190))
        # stripes
        for k in range(3):
            d.line((cx + side * s * 0.07, cy - s * 0.24 + k * s * 0.06, cx + side * s * 0.17, cy - s * 0.22 + k * s * 0.06),
                   fill=(120, 64, 40), width=4)
    d.polygon([(cx - s * 0.04, cy + s * 0.06), (cx + s * 0.04, cy + s * 0.06), (cx, cy + s * 0.11)], fill=(255, 190, 190))
    d.line((cx, cy + s * 0.11, cx - s * 0.05, cy + s * 0.15), fill=(120, 64, 40), width=2)
    d.line((cx, cy + s * 0.11, cx + s * 0.05, cy + s * 0.15), fill=(120, 64, 40), width=2)
    # purr wave
    pts = []
    for i in range(61):
        xx = cx - s * 0.42 + i / 60 * s * 0.84
        pts.append((xx, cy + s * 0.48 + math.sin(i * 0.4 + t * 8) * s * 0.045))
    d.line(pts, fill=mix(PANEL, GREEN, 0.85), width=2, joint="curve")
    text(d, (cx, cy + s * 0.62), "purr ~ 25Hz", 12, mix(PANEL, GREEN, 0.85), anchor="mm")


def scene_objects(img, d, t, f, fn):
    session_left(img, d, LEFT, t, OBJ_ENTRIES, title_right="objects")
    # which object is active
    lid = last_line_id(t)
    if lid <= 34:
        kind = "eggplant"
        t0 = 73.93
    elif lid <= 36:
        kind = "tomato"
        t0 = 77.71
    elif lid <= 38:
        kind = "tabby_cat"
        t0 = 81.28
    else:
        kind = "god"
        t0 = 85.13
    if t >= 85.13:
        # GOD phase switches to a full-pane reveal
        pane_frame(img, d, FULL, tabs=("god.ts", "existence.ts"), tab_idx=0, right_label="full art" if t >= 86.65 else "object #4")
        x0, y0, x1, y1 = FULL
        rx0, ry0, rx1, ry1 = x0 + 16, y0 + 44, x1 - 16, y1 - 12
        grid_lines(d, (rx0, ry0, rx1, ry1), 40, (25, 21, 50))
        # node field
        rg = random.Random(4)
        for i in range(38):
            nx = rg.randint(rx0 + 10, rx1 - 10)
            ny = rg.randint(ry0 + 10, ry1 - 10)
            if i % 3 == 0:
                d.line((nx, ny, rx1 - 200, ry1 - 200), fill=mix(PANEL, VIOLET, 0.14))
            d.point((nx, ny), fill=mix(PANEL, LVIOLET, 0.5))
        text(d, (rx0 + 18, ry0 + 8), "God", 190, mix(PANEL, VIOLET, 0.35 if t >= 86.65 else 0.55), "anton", family="anton")
        text(d, (rx0 + 26, ry0 + 208), "object #004 · only = true", 15, DIM)
        text(d, (rx0 + 26, ry0 + 236), "existence = proof(you)", 18, mix(PANEL, PINK, 0.9), "medium")
        if t < 86.65:
            draw_cloud(img, d, t, 1100, 150, height=100, flash=f["kick"] * 0.4)
            draw_wings(img, d, 980, ry1 - 250, 190, 0.6, t, VIOLET, f["kick"] * 0.4, alpha=0.7)
            put_char(img, "violet", "bust", 500, 980, ry1 - 6 + math.sin(t * 2.2) * 4, alpha=0.95)
        else:
            k = min(1.0, (t - 86.65) / 0.6)
            # world lines converge on the dragon
            cx = 920
            for i in range(26):
                ang = i / 26 * math.tau
                rr = 300 + 80 * ((i * 37) % 5) / 5
                px = cx + math.cos(ang) * rr
                py = 300 + math.sin(ang) * rr * 0.6
                d.line((px, py, cx, 320), fill=mix(PANEL, (VIOLET, GREEN, PINK)[i % 3], 0.22))
                d.ellipse((px - 3, py - 3, px + 3, py + 3), fill=mix(PANEL, LVIOLET, 0.8))
            draw_wings(img, d, cx, ry1 - 260, 210, 0.8, t, VIOLET, f["kick"] * 0.5, alpha=0.8)
            put_char(img, "color", "bust", 520, cx, ry1 - 6 + math.sin(t * 2) * 4, alpha=0.6 + 0.4 * k)
            draw_cloud(img, d, t, 1140, 160, height=110, flash=f["kick"] * 0.5)
            text(d, (rx0 + 26, ry0 + 300), "you are the proof of my existence", 20, mix(PANEL, INK, 0.75 * k), "medium")
        return img
    # object cards
    pane_frame(img, d, RIGHT, tabs=("objects.ts", "library.ts"), tab_idx=0, right_label="library")
    x0, y0, x1, y1 = RIGHT
    rx0, ry0, rx1, ry1 = x0 + 14, y0 + 44, x1 - 14, y1 - 12
    grid_lines(d, (rx0, ry0, rx1, ry1), 34, (24, 21, 48))
    # the dragon behind the object library
    put_char(img, "dots", "full", 410, rx1 - 120, ry1 - 4 + math.sin(t * 2.2) * 4, alpha=0.62)
    draw_tail(img, d, rx1 - 300, ry1 - 80, 230, t, VIOLET, 0.35 + f["kick"] * 0.5, up=True)
    card = (rx0 + 4, ry0 + 8, rx0 + 392, ry1 - 8)
    rect_draw(d, card, fill=(13, 12, 29), outline=(52, 45, 98), radius=8)
    labels = {"eggplant": ("object.eggplant", "#0033", "purple", "nutrients 12.4g", 0.62),
              "tomato": ("object.tomato", "#0035", "red", "antioxidants 3.2mmol", 0.74),
              "tabby_cat": ("object.tabby_cat", "#0037", "orange", "purr 25Hz · +1 enjoyment", 0.85)}
    title, oid, colname, prop, frac = labels[kind]
    text(d, (card[0] + 14, card[1] + 12), title, 18, LVIOLET, "bold")
    text(d, (card[2] - 14, card[1] + 16), oid, 12, FAINT, anchor="rt")
    text(d, (card[0] + 14, card[1] + 42), "new Object({ kind, properties })", 12, DIM)
    cxm, cym = (card[0] + card[2]) // 2, (card[1] + card[3]) // 2 - 30
    sc = 188
    # creation animation
    p = max(0.0, min(1.0, (t - t0) / 0.35))
    if kind == "eggplant":
        draw_eggplant(d, cxm, cym, sc * (0.6 + 0.4 * p), t)
    elif kind == "tomato":
        draw_tomato(d, cxm, cym, sc * (0.6 + 0.4 * p), t)
    else:
        draw_cat(d, cxm, cym, sc * (0.6 + 0.4 * p), t)
    # properties
    py = card[3] - 105
    d.line((card[0] + 14, py - 12, card[2] - 14, py - 12), fill=(40, 34, 76))
    text(d, (card[0] + 14, py), prop, 14, mix(INK, GREEN, 0.4), "medium")
    text(d, (card[0] + 14, py + 26), f"color: {colname} · alive: false · id: {oid}", 11, DIM)
    progress_bar(d, card[0] + 14, py + 54, card[2] - card[0] - 28, 14, frac, VIOLET, label=f"attribute {int(frac * 100)}%", size=10)
    # a diff snippet
    text(d, (card[0] + 14, py + 80), f"+ if ({kind}) give(you, {prop.split()[0]})", 11, mix(PANEL, GREEN, 0.7))
    return img


# --------------------------------------------------------------------------- #
# 88.5 - 103.4  switch F/M, AM/PM, S/M, trance
# --------------------------------------------------------------------------- #
PRE2_ENTRIES_LIST = [
    (88.56, "user", "switch my gender, role; enter the trance."),
    (88.80, "bullet", "switch --gender"),
    (89.15, "diff+", "+ gender: { F, M }"),
    (90.28, "bullet", "to F / to M"),
    (91.89, "bullet", "then doWhatever()"),
    (93.94, "bullet", "clock: AM → PM"),
    (95.63, "bullet", "switch --role"),
    (97.70, "bullet", "role: S <-> M"),
    (99.26, "bullet", "enter(trance)"),
    (101.28, "bullet", "trance = trance.repeat(∞)"),
]
_tr = ["SPIN", "TRANCE", "repeat", "SPIN", "vision.roll", "TRANCE", "the trance", "SPIN"]
for _i in range(20):
    PRE2_ENTRIES_LIST.append((99.32 + _i * 0.20, "out", f"{_tr[_i % len(_tr)]} · iteration {_i + 1:02d}"))
PRE2_ENTRIES = make_entries(PRE2_ENTRIES_LIST)


@functools.lru_cache(maxsize=16)
def split_sprite(crop, height, mode_l="warm", mode_r="ice"):
    a = np.array(sprite(mode_l, crop, height))
    b = np.array(sprite(mode_r, crop, height))
    xm = np.arange(a.shape[1])[None, :, None]
    out = np.where(xm < a.shape[1] // 2, a, b)
    return Image.fromarray(out.astype(np.uint8), "RGBA")


def ring_of_chars(d, cx, cy, r, t, n, chars, color, size=12, spin=1.0):
    f = font(size)
    for i in range(n):
        a = i / n * math.tau + t * spin
        x = cx + math.cos(a) * r
        y = cy + math.sin(a) * r * 0.72
        d.text((x, y), chars[(i + int(t * 4)) % len(chars)], font=f, fill=mix(PANEL, color, 0.35 + 0.4 * abs(math.sin(a * 2 + t))))


def scene_pre2(img, d, t, f, fn):
    session_left(img, d, LEFT, t, PRE2_ENTRIES, title_right="switch" if t < 99.26 else "trance")
    pane_frame(img, d, RIGHT, tabs=("switch.ts", "world.ts"), tab_idx=0, right_label="switch")
    x0, y0, x1, y1 = RIGHT
    rx0, ry0, rx1, ry1 = x0 + 14, y0 + 44, x1 - 14, y1 - 12
    cx, cy = (rx0 + rx1) // 2, (ry0 + ry1) // 2
    l = last_line_id(t)
    # ---------- trance ----------
    if l >= 47:
        spin = (t - 99.26) * 2.2
        grid_lines(d, (rx0, ry0, rx1, ry1), 28, (30, 24, 62))
        for k in range(4):
            ring_of_chars(d, cx, cy - 10, 90 + k * 52, spin + k * 0.6, 26 + k * 8, "01{}<>/\\|TRANCE", (VIOLET, CYAN, PINK, LVIOLET)[k], 12, spin=0.6 * (1 if k % 2 else -1))
        put_char(img, "violet", "bust", 370, cx, ry1 - 12 + math.sin(t * 3) * 6, alpha=0.95, rot=10 * math.sin(t * 1.6))
        draw_cloud(img, d, t, cx + 100, cy - 170, height=68, flash=f["kick"] * 0.5)
        ang = 2.2 * math.sin(t * 1.9)
        apply_main_effects(img, rotate=ang, ghost=True, ghost_amt=0.22)
        d2 = ImageDraw.Draw(img)
        text(d2, (rx0 + 6, ry0 + 4), "the trance, the trance", 30, mix(PANEL, PINK, 0.8), "bold")
        return img
    # ---------- role S/M ----------
    if l in (45, 46):
        active = "S" if int((t - 97.70) / 0.35) % 2 == 0 else "M"
        put_char(img, "violet", "bust", 430, cx + 150, ry1 - 8 + math.sin(t * 2) * 4, alpha=0.9)
        for i, role in enumerate(("S", "M")):
            rr = (rx0 + 8 + i * 128, ry0 + 60, rx0 + 116 + i * 128, ry0 + 250)
            on = role == active
            rect_draw(d, rr, fill=mix(PANEL, PINK if role == "S" else BLUE, 0.22 if on else 0.04),
                      outline=mix(PANEL, PINK if role == "S" else BLUE, 0.9 if on else 0.35), width=2 if on else 1, radius=8)
            text(d, (rr[0] + 14, rr[1] + 14), f"role: {role}", 15, LVIOLET if on else FAINT, "medium")
            text(d, ((rr[0] + rr[2]) // 2, rr[1] + 70), role, 92, mix(PANEL, PINK if role == "S" else BLUE, 0.85 if on else 0.3), "bold", anchor="mt")
            text(d, (rr[0] + 14, rr[3] - 26), "sub" if role == "S" else "master", 12, DIM)
        text(d, (rx0 + 8, ry0 + 8), "switch my role", 26, mix(PANEL, LVIOLET, 0.85), "bold")
        text(d, (rx0 + 8, ry0 + 274), "if (role == S) then obey; else command;", 13, DIM)
        return img
    # ---------- AM / PM ----------
    if l == 44:
        # sky band: AM cool → PM warm
        k = max(0.0, min(1.0, (t - 93.94) / 1.6))
        d.rectangle((rx0, ry0, rx1, ry0 + 120), fill=mix((18, 26, 60), (92, 40, 78), k * 0.7))
        for i in range(60):
            d.point((rx0 + (i * 97 + int(t * 30)) % (rx1 - rx0), ry0 + (i * 37) % 110), fill=mix((18, 26, 60), (240, 180, 220), 0.35 + 0.4 * math.sin(i + t)))
        put_char(img, "ice" if k < 0.5 else "warm", "bust", 420, cx + 160, ry1 - 8 + math.sin(t * 2) * 4, alpha=0.92)
        # clock
        ccx, ccy, r = rx0 + 132, ry0 + 250, 100
        d.ellipse((ccx - r, ccy - r, ccx + r, ccy + r), outline=mix(PANEL, LVIOLET, 0.8), width=3)
        for i in range(12):
            a = i / 12 * math.tau
            d.line((ccx + math.cos(a) * (r - 12), ccy + math.sin(a) * (r - 12), ccx + math.cos(a) * (r - 4), ccy + math.sin(a) * (r - 4)),
                   fill=mix(PANEL, LVIOLET, 0.7))
        hours = 0 + 12 * k
        ha = (hours % 12) / 12 * math.tau - math.pi / 2
        ma = (hours * 60 % 60) / 60 * math.tau - math.pi / 2
        d.line((ccx, ccy, ccx + math.cos(ha) * 52, ccy + math.sin(ha) * 52), fill=INK, width=4)
        d.line((ccx, ccy, ccx + math.cos(ma) * 76, ccy + math.sin(ma) * 76), fill=VIOLET, width=2)
        d.ellipse((ccx - 5, ccy - 5, ccx + 5, ccy + 5), fill=INK)
        text(d, (ccx, ccy + r + 14), f"{'AM' if k < 0.5 else 'PM'} · {int(hours) % 12 or 12}{':' + f'{int(hours * 60) % 60:02d}'}", 24,
             mix(PANEL, LVIOLET, 0.9), "bold", anchor="mt")
        text(d, (rx0 + 8, ry0 + 10), ly(44), 26, mix(PANEL, INK, 0.85), "bold")
        # sun / moon
        if k < 0.5:
            d.ellipse((rx1 - 120, ry0 + 16, rx1 - 78, ry0 + 58), fill=mix(PANEL, YELLOW, 0.85))
            for i in range(8):
                a = i / 8 * math.tau
                d.line((rx1 - 99 + math.cos(a) * 26, ry0 + 37 + math.sin(a) * 26, rx1 - 99 + math.cos(a) * 36, ry0 + 37 + math.sin(a) * 36),
                       fill=mix(PANEL, YELLOW, 0.7), width=2)
        else:
            d.ellipse((rx1 - 120, ry0 + 16, rx1 - 78, ry0 + 58), fill=(230, 225, 255))
            d.ellipse((rx1 - 112, ry0 + 12, rx1 - 70, ry0 + 54), fill=mix((18, 26, 60), (92, 40, 78), 0.7))
        return img
    # ---------- whatever / gender F/M ----------
    if l == 43:
        text(d, (rx0 + 4, ry0 + 4), "do whatever", 34, mix(PANEL, PINK, 0.85), "bold")
        for i, (mode, dx, alpha, dy) in enumerate((("ice", -120, 0.55, 10), ("violet", 0, 0.9, 0), ("warm", 120, 0.55, -10))):
            put_char(img, mode, "full", 400, cx + dx, ry1 - 10 + dy + math.sin(t * 2.4 + i) * 6, alpha=alpha)
        for i in range(40):
            xx = rx0 + (i * 71 + int(t * 140)) % (rx1 - rx0)
            yy = ry0 + 70 + (i * 53) % 360
            text(d, (xx, yy), "?", 18 + (i % 3) * 8, mix(PANEL, LVIOLET, 0.2 + 0.1 * (i % 4)))
        return img
    # ---------- gender switch F/M ----------
    active = "F" if int((t - 88.54) / 0.42) % 2 == 0 else "M"
    text(d, (rx0 + 4, ry0 + 4), "switch my gender", 28, mix(PANEL, LVIOLET, 0.9), "bold")
    split = split_sprite("bust", 430)
    put(img, split, cx + 70, ry1 - 8 + math.sin(t * 2.2) * 4)
    d.line((cx + 70, ry0 + 40, cx + 70, ry1 - 12), fill=mix(PANEL, LVIOLET, 0.85), width=2)
    # labels: F is left half, M right half
    text(d, (rx0 + 20, ry0 + 80), "F", 96, mix(PANEL, PINK, 0.9 if active == "F" else 0.3), "bold")
    text(d, (rx1 - 20, ry0 + 80), "M", 96, mix(PANEL, BLUE, 0.9 if active == "M" else 0.3), "bold", anchor="rt")
    text(d, (rx0 + 20, ry0 + 190), "female · warm", 12, mix(PANEL, PINK, 0.7 if active == "F" else 0.3))
    text(d, (rx1 - 20, ry0 + 190), "male · cool", 12, mix(PANEL, BLUE, 0.7 if active == "M" else 0.3), anchor="rt")
    # toggle switch
    sx, sy = cx - 60, ry1 - 70
    rect_draw(d, (sx, sy, sx + 240, sy + 40), fill=(18, 16, 38), outline=(60, 52, 108), radius=20)
    knob = sx + 24 if active == "F" else sx + 216 - 22
    d.ellipse((knob, sy + 7, knob + 26, sy + 33), fill=mix(PANEL, PINK if active == "F" else BLUE, 0.9))
    text(d, (sx + 120, sy + 20), active, 20, INK, "bold", anchor="mm")
    return img


# --------------------------------------------------------------------------- #
# 103.4 - 125.5  vibrations / completion / leaving / isolation / erase
# --------------------------------------------------------------------------- #
BRIDGE_ENTRIES = make_entries([
    (103.55, "bullet", "read(audio.vibrations)"),
    (103.95, "out", "vibration.hz = 72 · amp 0.8"),
    (104.40, "diff+", "+ vibration = 1.0"),
    (105.29, "bullet", ly(50)),
    (107.14, "bullet", "if (can) complete()"),
    (108.20, "out", "completion = 87% ..."),
    (108.98, "ok", "completion 100%"),
    (110.41, "bullet", "though you have left ..."),
    (112.20, "err", "user.message removed"),
    (113.25, "err", "avatar.tsx removed"),
    (113.93, "err", "input.box removed"),
    (114.76, "err", "cursor.blink removed"),
    (116.01, "err", "world.block removed"),
    (116.05, "bullet", "isolation · tokens left: 1"),
    (118.24, "bullet", "if (can) erase fragments"),
    (120.21, "diff-", "- erase world.fragments[0..n]"),
    (122.01, "bullet", "if (maybe) stay"),
    (123.83, "err", "disheartened: true"),
])

DEL_CARDS = [
    ("user.message", "› make me a world.", "msg"),
    ("avatar.tsx", "● session avatar", "avatar"),
    ("input.box", "› Ask Codex to do anything", "input"),
    ("cursor.blink", "▌ 24fps", "cursor"),
    ("world.block", "world.ts · planet_0", "world"),
]
DEL_TIMES = [110.41, 112.20, 113.25, 113.93, 114.76]


def heart_shape(cx, cy, s):
    pts = []
    for i in range(61):
        a = i / 60 * math.tau
        x = 16 * math.sin(a) ** 3
        y = -(13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a))
        pts.append((cx + x * s / 16, cy + y * s / 16))
    return pts


def ecg_vals(t, n=140):
    vals = []
    for i in range(n):
        ph = (i / n * 3 + t * 0.5) % 1.0
        v = 0.15
        if 0.18 < ph < 0.24:
            v = 0.55
        elif 0.24 <= ph < 0.28:
            v = 0.95
        elif 0.28 <= ph < 0.34:
            v = 0.45
        elif 0.40 < ph < 0.46:
            v = 0.32
        vals.append(v)
    return vals


def deleted_count(t):
    return sum(1 for x in DEL_TIMES if t >= x)


def scene_bridge(img, d, t, f, fn):
    if t < 116.01:
        session_left(img, d, LEFT, t, BRIDGE_ENTRIES, title_right="heart" if t < 108.98 else "leaving")
    if t < 110.41:
        pane_frame(img, d, RIGHT, tabs=("vibrations.ts", "heart.ts"), tab_idx=0, right_label="72 BPM")
        x0, y0, x1, y1 = RIGHT
        rx0, ry0, rx1, ry1 = x0 + 14, y0 + 44, x1 - 14, y1 - 12
        put_char(img, "heat" if t < 107.14 else "violet", "full", 390, rx1 - 110, ry1 - 4 + math.sin(t * 2.0) * 3, alpha=0.9 if t < 107.14 else 0.75)
        if t < 107.14:
            text(d, (rx1 - 10, ry0 + 24), "attention heat", 11, mix(PANEL, YELLOW, 0.8), anchor="rt")
        text(d, (rx0 + 4, ry0 + 2), ly(50) if t < 107.14 else ly(52),
             28, mix(PANEL, PINK if t < 107.14 else GREEN, 0.85), "bold")
        # heart
        sc = 46 + 8 * f["kick"]
        d.polygon(heart_shape(rx0 + 60, ry0 + 90, sc), fill=mix(PANEL, RED, 0.85))
        text(d, (rx0 + 130, ry0 + 72), f"vibration {0.4 + 0.5 * f['loud']:.2f}", 13, DIM)
        text(d, (rx0 + 130, ry0 + 94), f"bands {f['bands'][0]:.2f} / {f['bands'][3]:.2f} / {f['bands'][6]:.2f}", 11, FAINT)
        # ECG panel
        er = (rx0 + 4, ry0 + 150, rx1 - 250, ry0 + 322)
        rect_draw(d, er, fill=(9, 9, 20), outline=(42, 36, 80), radius=6)
        grid_lines(d, (er[0] + 2, er[1] + 2, er[2] - 2, er[3] - 2), 20, (21, 18, 40))
        sparkline(d, (er[0] + 10, er[1] + 12, er[2] - 10, er[3] - 12), ecg_vals(t), mix(PANEL, GREEN, 0.9), 2)
        # completion ring
        k = max(0.0, min(1.0, (t - 105.29) / 3.6))
        ccx, ccy, rr = rx0 + 96, ry1 - 70, 48
        d.arc((ccx - rr, ccy - rr, ccx + rr, ccy + rr), 0, 360, fill=(38, 32, 72), width=8)
        d.arc((ccx - rr, ccy - rr, ccx + rr, ccy + rr), -90, -90 + 360 * k, fill=GREEN, width=8)
        text(d, (ccx, ccy - 4), f"{int(k * 100)}%", 30, INK, "bold", anchor="mm")
        text(d, (ccx, ccy + 26), "completion", 11, DIM, anchor="mm")
        if t >= 108.98:
            text(d, (ccx, ccy + 60), "finally complete", 12, mix(PANEL, GREEN, 0.8), anchor="mm")
        return img
    if t < 116.01:
        pane_frame(img, d, RIGHT, tabs=("leaving.ts", "session.ts"), tab_idx=0, right_label=f"deleted {deleted_count(t)}/5")
        x0, y0, x1, y1 = RIGHT
        rx0, ry0, rx1, ry1 = x0 + 14, y0 + 44, x1 - 14, y1 - 12
        ndel = deleted_count(t)
        put_char(img, "violet", "full", 430, rx1 - 110, ry1 - 6 + math.sin(t * 2) * 3, alpha=0.85 - 0.13 * ndel)
        text(d, (rx0 + 4, ry0 + 4), ly(53, " ..."), 26, mix(PANEL, LVIOLET, 0.8), "bold")
        for i, (name, detail, kind) in enumerate(DEL_CARDS):
            ty = ry0 + 54 + i * 78
            rr = (rx0 + 4, ty, rx0 + 320, ty + 64)
            gone = i < ndel
            if gone:
                rect_draw(d, rr, fill=(11, 10, 22), outline=(66, 34, 46), radius=6)
                # dashed-ish ghost border
                for kx in range(rr[0] + 6, rr[2] - 6, 16):
                    d.line((kx, ty + 64, min(kx + 8, rr[2] - 6), ty + 64), fill=(80, 38, 54))
                text(d, (rr[0] + 14, ty + 10), name, 14, (98, 56, 72), "medium")
                text(d, (rr[0] + 14, ty + 34), "removed", 12, mix(PANEL, RED, 0.6))
                d.line((rr[0] + 14, ty + 18, rr[0] + 14 + font(14, "medium").getlength(name), ty + 18), fill=(110, 60, 80))
                # a red x on the removed card
                text(d, (rr[2] - 26, ty + 19), "✗", 18, mix(PANEL, RED, 0.8), family="dj")
            else:
                rect_draw(d, rr, fill=(19, 17, 40), outline=(56, 48, 104), radius=6)
                text(d, (rr[0] + 14, ty + 10), name, 14, LVIOLET, "medium")
                text(d, (rr[0] + 14, ty + 34), detail, 11, DIM)
        if t >= 114.76:
            text(d, (rx0 + 6, ry1 - 26), "tokens left: 1 · isolation starting", 12, mix(PANEL, RED, 0.65))
        return img
    if t < 118.24:
        # isolation: black, a single block cursor and one token
        d.rectangle((0, TOP_H, W, BAND_Y0), fill=(4, 4, 9))
        d2 = ImageDraw.Draw(img)
        put_char(img, "wire", "full", 420, 640, MAIN_Y1 - 8, alpha=0.13)
        blink = int((t - 116.01) * 2.2) % 2 == 0
        if blink:
            d2.rectangle((606, 250, 670, 330), fill=mix((4, 4, 9), LVIOLET, 0.85))
        text(d2, (606, 360), "i", 64, mix((4, 4, 9), LVIOLET, 0.45), "bold")
        text(d2, (606, 440), "tokens left: 1", 14, (70, 60, 112))
        text(d2, (40, 64), "isolation", 12, (58, 50, 100), "medium")
        yy = TOP_H + (t * 120) % (BAND_Y0 - TOP_H)
        d2.rectangle((0, yy, W, yy + 2), fill=(26, 21, 52))
        return img
    if t < 122.01:
        # erase fragments: backspacing code + vanishing tiles
        d.rectangle((0, TOP_H, W, BAND_Y0), fill=(7, 7, 15))
        d2 = ImageDraw.Draw(img)
        put_char(img, "wire", "full", 430, 900, MAIN_Y1 - 8, alpha=0.22)
        prog = max(0.0, min(1.0, (t - 118.24) / 3.7))
        lines = [
            "for (let world of worlds) {",
            "  world.study(me);",
            "  world.newObject({ love: true });",
            "  simulation.execute(me);",
            "  if (world.isStrange) {",
            "    fragment.erase(world.fragments);",
            "  }",
            "}",
        ]
        fcode = font(17)
        total = sum(len(x) for x in lines)
        erase = int(total * prog)
        erased = 0
        yy = 86
        cx_last = 60
        for ln in lines:
            rem = max(0, len(ln) - max(0, erase - erased))
            if rem > 0:
                text(d2, (56, yy), ln[:rem], 17, (188, 180, 250))
                cx_last = 56 + fcode.getlength(ln[:rem])
            erased += len(ln)
            yy += 34
        scan_cursor(d2, cx_last + 4, yy - 34, 18, True)
        text(d2, (40, 64), "erase all the pointless fragments", 12, (90, 80, 138))
        text(d2, (W - 40, 64), f"erased {int(prog * 100)}%", 12, (110, 92, 150), anchor="rt")
        # fragment tiles
        tiles = 12
        for i in range(tiles):
            gone = prog * tiles > i
            tx = 800 + (i % 4) * 106
            ty = 110 + (i // 4) * 92
            if gone:
                continue
            rect_draw(d2, (tx, ty, tx + 92, ty + 76), fill=(14, 13, 30), outline=(48, 41, 88), radius=5)
            if i % 3 == 0:
                d2.line((tx + 10, ty + 18, tx + 82, ty + 18), fill=mix((14, 13, 30), LVIOLET, 0.6))
                d2.line((tx + 10, ty + 34, tx + 60, ty + 34), fill=mix((14, 13, 30), VIOLET, 0.4))
                d2.rectangle((tx + 12, ty + 48, tx + 84, ty + 68), fill=(30, 24, 58))
            elif i % 3 == 1:
                d2.ellipse((tx + 26, ty + 14, tx + 66, ty + 54), outline=mix((14, 13, 30), LVIOLET, 0.6), width=2)
            else:
                for kk in range(5):
                    hh = 10 + (i * 7 + kk * 13) % 40
                    d2.rectangle((tx + 10 + kk * 15, ty + 66 - hh, tx + 20 + kk * 15, ty + 66), fill=mix((14, 13, 30), VIOLET, 0.55))
        return img
    # disheartened: red error trace
    session_left(img, d, LEFT, t, BRIDGE_ENTRIES, title_right="failed")
    pane_frame(img, d, RIGHT, tabs=("error.log", "world.ts"), tab_idx=0, right_label="fatal")
    x0, y0, x1, y1 = RIGHT
    rx0, ry0, rx1, ry1 = x0 + 14, y0 + 44, x1 - 14, y1 - 12
    put_char(img, "red", "bust", 430, rx1 - 110, ry1 - 6 + math.sin(t * 2.2) * 3, alpha=0.9)
    text(d, (rx0 + 4, ry0 + 4), "disheartened", 40, mix(PANEL, RED, 0.9), "bold")
    text(d, (rx0 + 4, ry0 + 56), ly(62), 14, mix(PANEL, RED, 0.65))
    text(d, (rx0 + 4, ry0 + 88), "Error: World.heart is undefined", 14, mix(PANEL, RED, 0.8), "medium")
    trace = [
        "    at Love.keep (love.ts:23:11)",
        "    at World.execute (world.ts:404:13)",
        "    at Session.leave (session.ts:88:5)",
        "    at processTicksAndRejections (node:internal:??)",
        "    at async main (boot.ts:12:3)",
    ]
    for i, ln in enumerate(trace):
        text(d, (rx0 + 10, ry0 + 118 + i * 22), ln, 12, (176, 84, 100))
    text(d, (rx0 + 4, ry1 - 26), "exit code 1 · disheartened: true", 12, mix(PANEL, RED, 0.6))
    return img


# --------------------------------------------------------------------------- #
# 125.5 - 147.8  error storm / collapse / heartbeat / rebuild
# --------------------------------------------------------------------------- #
INT_ENTRIES = make_entries([
    (125.60, "user", "challenge your God."),
    (125.90, "err", "Exception: God is immutable"),
    (126.30, "err", "AssertionError: you !== God"),
    (127.00, "err", "Segmentation fault (core dumped)"),
    (128.00, "err", "Uncaught TypeError: world is not a function"),
    (128.87, "bullet", ly(64, " ...")),
    (129.40, "err", "illegal arguments: [you, God]"),
    (130.20, "err", "expected: humility · got: defiance"),
    (131.21, "bullet", ly(65)),
    (131.80, "err", "TypeError: cannot read property 'God' of undefined"),
    (132.50, "err", "FATAL: world.execute(me) failed"),
    (133.00, "err", "core dumped · 0x00000000"),
])

ERR_LINES = [
    "Exception: God is immutable",
    "AssertionError: you !== God",
    "Segmentation fault (core dumped)",
    "Uncaught TypeError: world is not a function",
    "illegal arguments: [you, God]",
    "TypeError: cannot read property 'God' of undefined",
    "FATAL: world.execute(me) failed",
    "at Love.keep (love.ts:23:11)",
    "at World.execute (world.ts:404:13)",
    "at Session.leave (session.ts:88:5)",
    "expected: humility · got: defiance",
    "core dumped · 0x00000000",
    "0x00007ffe · illegal application response",
    "stack overflow at God.only()",
]


def error_rain(d, rect, t, n=34, size=12, seed=31, color=RED, alpha=0.6):
    x0, y0, x1, y1 = rect
    rg = random.Random(seed)
    f = font(size)
    for i in range(n):
        x = rg.randint(x0, x1 - 80)
        base = rg.random()
        sp = 40 + rg.random() * 120
        yy = y0 + (base * (y1 - y0) + t * sp) % (y1 - y0)
        d.text((x, yy), ERR_LINES[i % len(ERR_LINES)], font=f, fill=mix((7, 7, 15), color, alpha))


def scene_interlude(img, d, t, f, fn):
    if t < 133.45:
        session_left(img, d, LEFT, t, INT_ENTRIES, title_right="error")
        pane_frame(img, d, RIGHT, tabs=("error.log", "god.ts"), tab_idx=0, right_label="fatal")
        x0, y0, x1, y1 = RIGHT
        rx0, ry0, rx1, ry1 = x0 + 14, y0 + 44, x1 - 14, y1 - 12
        # red static field
        error_rain(d, (rx0, ry0, rx1, ry1), t, n=30, seed=31, color=RED, alpha=0.45)
        put_char(img, "red", "full", 450, rx1 - 150, ry1 - 4 + math.sin(t * 3) * 5, alpha=0.9, rot=2 * math.sin(t * 5))
        # RGB split-ish double underline / glitch boxes
        for i in range(4):
            yy = ry0 + 20 + i * 70 + int(math.sin(t * 4 + i) * 8)
            text(d, (rx0 + 6, yy), "✗ " + ERR_LINES[i], 20, mix(PANEL, RED, 0.85), "medium", family="dj")
            text(d, (rx0 + 12, yy + 2), "✗ " + ERR_LINES[i], 20, mix(PANEL, CYAN, 0.3), "medium", family="dj")
        text(d, (rx0 + 4, ry1 - 60), ly(63), 34, mix(PANEL, RED, 0.9), "bold")
        text(d, (rx0 + 4, ry1 - 22), ly(64) + " " + ly(65), 16, mix(PANEL, RED, 0.65))
        return img
    if t < 137.4:
        # UI collapse: full-screen red cascade
        d.rectangle((0, TOP_H, W, BAND_Y0), fill=(9, 5, 12))
        error_rain(d, (0, TOP_H, W, BAND_Y0), t, n=64, size=14, seed=52, color=RED, alpha=0.55)
        error_rain(d, (0, TOP_H, W, BAND_Y0), t, n=36, size=11, seed=77, color=RED, alpha=0.35)
        rg = random.Random(5)
        for i in range(7):
            ww = rg.randint(220, 500)
            hh = rg.randint(60, 140)
            px = rg.randint(-40, W - 100)
            py = rg.randint(70, 500) + int(math.sin(t * 3 + i) * 14)
            rect_draw(d, (px, py, px + ww, py + hh), fill=(13, 8, 16), outline=(120, 36, 54), radius=5)
            text(d, (px + 12, py + 8), rg.choice(ERR_LINES), 13, mix(PANEL, RED, 0.75))
            text(d, (px + 12, py + 30), f"fatal · pid {rg.randint(100, 9999)}", 11, (120, 60, 74))
        put_char(img, "red", "bust", 480, 880, MAIN_Y1 - 6, alpha=0.92)
        put_char(img, "red", "bust", 480, 892, MAIN_Y1 - 6, alpha=0.25)
        text(d, (40, 66), "SEGMENTATION FAULT", 58, mix((9, 5, 12), RED, 0.85), "anton", family="anton")
        text(d, (42, 140), "core dumped · world collapsed", 16, mix((9, 5, 12), RED, 0.6))
        return img
    if t < 140.8:
        # black, blinking cursor, heartbeat
        d.rectangle((0, TOP_H, W, BAND_Y0), fill=(3, 3, 7))
        put_char(img, "wire", "full", 400, 900, MAIN_Y1 - 6, alpha=0.12)
        blink = int((t - 137.4) * 2.0) % 2 == 0
        if blink:
            d.rectangle((620, 286, 660, 330), fill=mix((3, 3, 7), LVIOLET, 0.75))
        text(d, (600, 360), "heartbeat", 14, (64, 56, 104))
        er = (380, 410, 900, 478)
        sparkline(d, er, ecg_vals(t, 120), mix((3, 3, 7), RED, 0.85), 2)
        text(d, (640, 492), "62 bpm · world.heartbeat()", 12, (58, 50, 94), anchor="mt")
        text(d, (40, 64), "no response", 12, (46, 40, 82), "medium")
        return img
    # rebuild: 140.8 - 147.8
    d.rectangle((0, TOP_H, W, BAND_Y0), fill=(6, 6, 13))
    pane_frame(img, d, FULL, tabs=("rebuild.ts", "world.ts"), tab_idx=0, right_label="auto-heal")
    x0, y0, x1, y1 = FULL
    rx0, ry0, rx1, ry1 = x0 + 16, y0 + 46, x1 - 16, y1 - 12
    p = max(0.0, min(1.0, (t - 140.8) / 6.7))
    grid_lines(d, (rx0, ry0, rx1, ry1), 40, (22, 19, 44))
    cx = 900
    # reconstructing dragon
    bob = math.sin(t * 2.2) * 4
    if p < 0.34:
        put_char(img, "dots", "full", 470, cx, ry1 - 6 + bob, alpha=0.25 + 0.7 * p)
    elif p < 0.58:
        k = (p - 0.34) / 0.24
        put_char(img, "dots", "full", 470, cx, ry1 - 6 + bob, alpha=0.6 * (1 - k))
        put_char(img, "ascii", "full", 470, cx, ry1 - 6 + bob, alpha=0.35 + 0.65 * k)
    elif p < 0.82:
        k = (p - 0.58) / 0.24
        put_char(img, "wire", "full", 470, cx, ry1 - 6 + bob, alpha=0.45 + 0.55 * k)
    else:
        k = (p - 0.82) / 0.18
        put_char(img, "wire", "full", 470, cx, ry1 - 6 + bob, alpha=0.85)
        put_char(img, "violet", "full", 470, cx, ry1 - 6 + bob, alpha=0.5 + 0.5 * k)
    for i in range(40):
        a = i / 40 * math.tau + t * 0.3
        rr = 250 * (1 - 0.4 * p)
        d.ellipse((cx + math.cos(a) * rr - 2, ry1 - 260 + math.sin(a) * rr * 0.5 - 2,
                   cx + math.cos(a) * rr + 2, ry1 - 260 + math.sin(a) * rr * 0.5 + 2),
                  fill=mix((6, 6, 13), (VIOLET, LVIOLET, CYAN)[i % 3], 0.4 + 0.3 * p))
    text(d, (rx0 + 6, ry0 + 6), "rebuilding world ...", 44, mix((6, 6, 13), LVIOLET, 0.55 + 0.35 * p), "bold")
    text(d, (rx0 + 6, ry0 + 62), f"restore checkpoint {min(6, int(p * 6.99) + 1)}/6", 15, DIM)
    progress_bar(d, rx0 + 6, ry0 + 104, 520, 20, p, VIOLET, label=f"{int(p * 100)}%", size=13)
    logs = ["restore memory pages", "re-link dragon · anatomy.wire", "re-seed sky and clouds",
            "replay 1,024 simulations", "run cargo test --world", "world.execute(me) ready"]
    for i, s in enumerate(logs):
        if p > i / len(logs):
            text(d, (rx0 + 6, ry0 + 150 + i * 30), "✔ " + s, 15, mix((6, 6, 13), GREEN, 0.75), "medium", family="dj")
        else:
            text(d, (rx0 + 6, ry0 + 150 + i * 30), "· " + s, 15, (52, 45, 88))
    return img


# --------------------------------------------------------------------------- #
# 147.8 - 177.3  EXECUTION
# --------------------------------------------------------------------------- #
EXEC_IDS = [67, 68, 69, 70, 71, 72, 73, 74, 75, 76, 77, 78]
EXEC_STARTS = [lstart(i) for i in EXEC_IDS]
EXEC_COLORS = [LVIOLET, GREEN, VIOLET, RED, CYAN, LVIOLET, GREEN, RED, VIOLET, LVIOLET, GREEN, RED]

_ex = []
for _i, _s in enumerate(EXEC_STARTS):
    _ex.append((_s - 0.02, "bullet", f"world.execute(me) · run {_i + 1:02d}"))
    _ex.append((_s + 0.10, "out", f"pid {4096 + _i * 7} · cpu {60 + (_i * 13) % 39}% · mem {512 + _i * 64}MB"))
_ex += [
    (159.20, "bullet", "execution.count = 1, 2  // ein, dos"),
    (159.79, "bullet", "execution.count = 3, 4  // trios, ne"),
    (160.66, "bullet", "execution.count = 5, 6  // fem, liu"),
    (161.67, "bullet", "world.execute(me) · run 13"),
    (162.59, "bullet", "if (can) give them all the execution"),
    (164.32, "bullet", "queue: 1,024 worlds · 1,024 runs"),
    (166.18, "bullet", "then I can, then I can"),
    (167.94, "bullet", "be your only execution"),
    (169.68, "bullet", "if (can) have you back"),
    (170.10, "bullet", "restore backup · world.backup_7"),
    (171.86, "bullet", "world.execute(me) · run 14"),
    (173.49, "bullet", "though we are trapped"),
    (175.01, "bullet", "we are trapped, ah"),
]
EXEC_ENTRIES = make_entries(_ex)


def n_exec(t):
    return sum(1 for s in EXEC_STARTS if t >= s)


def exec_stamp(d, label, x, y, size, alpha, color=LVIOLET, family="anton"):
    if alpha <= 0.02:
        return
    text(d, (x, y), label, size, mix(BG, color, min(1.0, 0.18 + 0.82 * alpha)), "regular", family=family)


def diff_cascade(d, rect, t, n=14, seed=17, size=11):
    x0, y0, x1, y1 = rect
    rg = random.Random(seed)
    for i in range(n):
        yy = y0 + (i * 49 + int(t * 90)) % (y1 - y0)
        ww = 80 + (i * 53) % max(80, (x1 - x0 - 160))
        plus = rg.random() > 0.45
        bgc = DIFF_GREEN_BG if plus else DIFF_RED_BG
        d.rectangle((x0 + 4, yy, x0 + 4 + ww, yy + size + 4), fill=bgc)
        text(d, (x0 + 10, yy + 1), ("+ " if plus else "- ") + rg.choice(
            ["world.execute(me)", "dragon.wings.open()", "cloud.follow(beat)", "love.study()", "run 1,024 worlds", "while (trapped)"]),
            size, mix(BG, GREEN if plus else RED, 0.85))


def scene_execution(img, d, t, f, fn):
    ne = max(0, n_exec(t))
    last_exec = max([s for s in EXEC_STARTS if s <= t], default=EXEC_STARTS[0])
    bump = max(0.0, 1.0 - (t - last_exec) / 0.38)
    lid = last_line_id(t)
    # ---------------- 12 executions: build up, later full screen ----------------
    if t < 159.20:
        if ne < 9:
            session_left(img, d, LEFT, t, EXEC_ENTRIES, title_right=f"run {ne:02d}/12")
            pane_frame(img, d, RIGHT, tabs=("exec.ts", "world.ts"), tab_idx=0, right_label="RUNNING")
            x0, y0, x1, y1 = RIGHT
            rx0, ry0, rx1, ry1 = x0 + 14, y0 + 44, x1 - 14, y1 - 12
            col = EXEC_COLORS[max(0, ne - 1) % len(EXEC_COLORS)]
            if ne >= 5:
                draw_wings(img, d, rx1 - 160, ry1 - 250, 180 + ne * 12, 0.5 + 0.05 * ne, t, col, f["kick"] * 0.5, alpha=0.8)
            put_char(img, "dots" if ne < 4 else "violet", "full", 380 + ne * 8, rx1 - 150, ry1 - 4 + math.sin(t * 3) * 4,
                     alpha=0.92, rot=1.5 * math.sin(t * 6) * (ne / 12))
            text(d, (rx0 + 4, ry0 + 4), f"run {ne:02d} / 12", 12, mix(PANEL, GREEN, 0.8))
            exec_stamp(d, "EXECUTION", rx0 + 4, ry0 + 30, 78 + ne * 5, 0.35 + 0.65 * bump, col)
            # process table
            ty = ry0 + 190
            text(d, (rx0 + 4, ty), "PID    CPU   MEM     STATE", 11, FAINT, "medium")
            for i in range(min(8, ne + 1)):
                yy = ty + 20 + i * 22
                cpu = 20 + (i * 17 + int(t * 60)) % 78
                d.rectangle((rx0 + 4, yy, rx0 + 4 + 3 * cpu // 2, yy + 10),
                            fill=mix(PANEL, (GREEN, VIOLET, CYAN)[i % 3], 0.6))
                text(d, (rx0 + 150, yy - 2), f"{4096 + i * 7}  {cpu:3d}%  {512 + i * 64}MB  running", 10, DIM)
            # counters
            text(d, (rx1 - 10, ry0 + 4), f"total runs {ne * 96 + int((t - 147.8) * 37):,}", 11, DIM, anchor="rt")
            return img
        # full-screen for runs 9-12
        d.rectangle((0, TOP_H, W, BAND_Y0), fill=(9, 8, 19))
        diff_cascade(d, (0, TOP_H, 420, BAND_Y0), t, n=18, seed=17)
        diff_cascade(d, (860, TOP_H, W, BAND_Y0), t, n=16, seed=23)
        token_rain(img, d, (0, TOP_H, W, BAND_Y0), t, n=110, seed=14, size=13, speed=210)
        col = EXEC_COLORS[(max(0, ne) - 1) % len(EXEC_COLORS)]
        draw_wings(img, d, 900, MAIN_Y1 - 250, 260, 0.7 + 0.05 * ne, t, col, f["kick"] * 0.6, alpha=0.9)
        put_char(img, "color", "bust", 500, 900, MAIN_Y1 - 4 + math.sin(t * 3) * 5, alpha=0.9)
        exec_stamp(d, "EXECUTION", 30, 120, 210, 0.3 + 0.7 * bump, col)
        text(d, (40, 400), f"run {ne:02d} / 12", 26, mix((9, 8, 19), GREEN, 0.8), "bold")
        text(d, (40, 444), "world.execute(me) · all cores", 15, DIM)
        progress_bar(d, 40, 480, 520, 16, ne / 12, col, label=f"{int(ne / 12 * 100)}%", size=11)
        return img
    # ---------------- counters ein/dos/trios/ne/fem/liu ----------------
    if t < 162.59:
        d.rectangle((0, TOP_H, W, BAND_Y0), fill=(9, 8, 19))
        token_rain(img, d, (0, TOP_H, W, BAND_Y0), t, n=80, seed=41, size=12, speed=170)
        put_char(img, "color", "bust", 480, 1010, MAIN_Y1 - 6 + math.sin(t * 3) * 4, alpha=0.88)
        text(d, (36, 60), "execution.count", 15, mix(BG, LVIOLET, 0.85), "medium")
        active_pair = 0
        if t >= lstart(79):
            active_pair = 1
        if t >= lstart(80):
            active_pair = 2
        if t >= lstart(81):
            active_pair = 3
        if t >= lstart(82):
            active_pair = 4
        words = ["EIN", "DOS", "TRIOS", "NE", "FEM", "LIU"]
        for i in range(6):
            cxx = 42 + (i % 3) * 184
            cyy = 104 + (i // 3) * 190
            ww, hh = 164, 168
            on = False
            if active_pair in (1, 2, 3) and (i // 2) == active_pair - 1:
                on = True
            if active_pair == 4:
                on = True
            col = (LVIOLET, GREEN, CYAN, RED, YELLOW, PINK)[i]
            rect_draw(d, (cxx, cyy, cxx + ww, cyy + hh), fill=mix((9, 8, 19), col, 0.16 if on else 0.04),
                      outline=mix((9, 8, 19), col, 0.9 if on else 0.28), width=2 if on else 1, radius=8)
            text(d, (cxx + 12, cyy + 10), words[i], 14, mix((9, 8, 19), col, 0.9 if on else 0.4), "medium")
            text(d, (cxx + 80, cyy + 44), str(i + 1), 78, mix((9, 8, 19), col, 0.9 if on else 0.35), "bold", anchor="mt")
            progress_bar(d, cxx + 12, cyy + hh - 26, ww - 24, 10, (0.25 + 0.12 * i + (0.2 * bump if on else 0)) % 1, col)
        text(d, (36, ry1 if False else MAIN_Y1 - 34), "six processes · one command · ein, dos, trios, ne, fem, liu", 14,
             mix(BG, LVIOLET, 0.65))
        if t >= lstart(82):
            exec_stamp(d, "EXECUTION", 600, 118, 150, 0.35 + 0.65 * bump, LVIOLET)
        return img
    # ---------------- chorus explosion 162.59-166.18 ----------------
    if t < 166.18:
        d.rectangle((0, TOP_H, W, BAND_Y0), fill=(8, 7, 18))
        # huge background glow blocks
        d.rectangle((0, TOP_H, W, TOP_H + 18), fill=mix((8, 7, 18), VIOLET, 0.45))
        d.rectangle((0, BAND_Y0 - 22, W, BAND_Y0), fill=mix((8, 7, 18), GREEN, 0.22))
        # diff cascades on both sides
        diff_cascade(d, (0, TOP_H, 440, BAND_Y0), t, n=22, seed=17, size=12)
        diff_cascade(d, (840, TOP_H, W, BAND_Y0), t, n=20, seed=23, size=12)
        token_rain(img, d, (0, TOP_H, W, BAND_Y0), t, n=160, seed=14, size=14, speed=260)
        # big EXECUTION word behind
        pulse = 0.35 + 0.4 * f["kick"]
        exec_stamp(d, "EXECUTION", 6, 100, 230, pulse, VIOLET)
        draw_wings(img, d, 880, MAIN_Y1 - 250, 300, 0.85, t, LVIOLET, f["kick"] * 0.7, alpha=0.95)
        # character: bust color, huge
        k = max(0.0, min(1.0, (t - 162.59) / 1.0))
        put_char(img, "color", "bust", 600, 880, MAIN_Y1 + 18 + math.sin(t * 3.2) * 6, alpha=0.6 + 0.4 * k)
        # foreground title and labels
        text(d, (30, 60), "if (can) give them all the execution", 26, mix((8, 7, 18), INK, 0.8), "medium")
        text(d, (30, 470), "1,024 worlds", 42, mix((8, 7, 18), LVIOLET, 0.9), "bold")
        text(d, (30, 520), "1,024 executions · one dragon", 15, mix((8, 7, 18), PINK, 0.7))
        # window shards
        for i in range(6):
            sx = 360 + (i * 137) % 760
            sy = 190 + (i * 71) % 280
            rect_draw(d, (sx, sy, sx + 120, sy + 70), fill=(14, 13, 30), outline=mix((8, 7, 18), LVIOLET, 0.5), radius=4)
            text(d, (sx + 8, sy + 6), ["world.ts", "love.ts", "exec.ts", "dragon.ts", "cloud.ts", "run.sh"][i], 10, DIM)
            for j in range(3):
                d.line((sx + 8, sy + 24 + j * 12, sx + 40 + (i * 17 + j * 23) % 60, sy + 24 + j * 12),
                       fill=mix((14, 13, 30), (GREEN, RED, VIOLET)[j], 0.6))
        return img
    # ---------------- then I can / be your only execution ----------------
    if t < 169.68:
        d.rectangle((0, TOP_H, W, BAND_Y0), fill=(7, 7, 17))
        token_rain(img, d, (0, TOP_H, W, BAND_Y0), t, n=120, seed=57, size=13, speed=230)
        diff_cascade(d, (0, TOP_H, 360, BAND_Y0), t, n=16, seed=31, size=12)
        diff_cascade(d, (920, TOP_H, W, BAND_Y0), t, n=16, seed=37, size=12)
        exec_stamp(d, "EXECUTION", 10, 150, 200, 0.35 + 0.35 * f["kick"], CYAN)
        draw_wings(img, d, 860, MAIN_Y1 - 250, 310, 0.88, t, CYAN, f["kick"] * 0.6, alpha=0.9)
        put_char(img, "ice", "bust", 610, 860, MAIN_Y1 + 20 + math.sin(t * 3) * 6, alpha=0.92)
        text(d, (26, 60), "be your only execution", 34, mix((7, 7, 17), INK, 0.88), "bold")
        text(d, (26, 478), "your only", 66, mix((7, 7, 17), LVIOLET, 0.9), "anton", family="anton")
        text(d, (26, 540), "execution → ∞", 22, mix((7, 7, 17), CYAN, 0.8), "medium")
        return img
    # ---------------- restore backup 169.68-173.49 ----------------
    if t < 173.49:
        session_left(img, d, LEFT, t, EXEC_ENTRIES, title_right="restore")
        pane_frame(img, d, RIGHT, tabs=("backup.ts", "world.ts"), tab_idx=0, right_label="restore")
        x0, y0, x1, y1 = RIGHT
        rx0, ry0, rx1, ry1 = x0 + 14, y0 + 44, x1 - 14, y1 - 12
        k = max(0.0, min(1.0, (t - 169.68) / 2.2))
        put_char(img, "color", "bust", 470, rx1 - 170, ry1 - 4 + math.sin(t * 2.2) * 4, alpha=0.55 + 0.45 * k)
        text(d, (rx0 + 4, ry0 + 2), "if I can have you back", 22, mix(PANEL, PINK, 0.85), "medium")
        text(d, (rx0 + 4, ry0 + 40), "git checkout backup/world", 16, mix(PANEL, GREEN, 0.8))
        progress_bar(d, rx0 + 4, ry0 + 80, 340, 18, k, GREEN, label=f"restore {int(k * 100)}%", size=12)
        # backup nodes
        for i in range(12):
            bx = rx0 + 8 + i * 27
            by = ry0 + 128
            d.rectangle((bx, by, bx + 18, by + 12), fill=GREEN if i / 12 <= k else (34, 28, 64))
        text(d, (rx0 + 4, ry0 + 158), "world.backup_7 · 12/12 checkpoints", 12, DIM)
        if t >= 171.86:
            exec_stamp(d, "EXECUTION", rx0 + 4, ry0 + 204, 70, 0.5 + 0.5 * bump, VIOLET)
            text(d, (rx0 + 4, ry0 + 300), ly(88), 18, INK, "medium")
        return img
    # ---------------- trapped, ah 173.49-177.3 ----------------
    d.rectangle((0, TOP_H, W, BAND_Y0), fill=(8, 7, 18))
    token_rain(img, d, (0, TOP_H, W, BAND_Y0), t, n=70, seed=73, size=12, speed=170)
    grid_lines(d, (0, TOP_H, W, BAND_Y0), 34, (26, 22, 54))
    cx = 700
    draw_wings(img, d, cx, MAIN_Y1 - 250, 300, 0.9, t, VIOLET, f["kick"] * 0.7, alpha=0.95)
    put_char(img, "color", "full", 500, cx, MAIN_Y1 - 6 + math.sin(t * 2.6) * 4, alpha=0.95)
    # cage bars
    for i in range(int(W // 26)):
        xx = i * 26
        d.line((xx, TOP_H, xx, BAND_Y0), fill=mix((8, 7, 18), (48, 40, 96), 0.62), width=1)
    d.rectangle((0, TOP_H, W, TOP_H + 16), fill=mix((8, 7, 18), VIOLET, 0.35))
    d.rectangle((0, BAND_Y0 - 16, W, BAND_Y0), fill=mix((8, 7, 18), VIOLET, 0.35))
    exec_stamp(d, "TRAPPED", 30, 80, 200, 0.5 + 0.5 * bump, VIOLET)
    text(d, (34, 330), "we are trapped, ah", 30, mix((8, 7, 18), PINK, 0.8), "medium")
    text(d, (34, 380), "while (trapped) { execute((me)); }", 15, DIM)
    return img


# --------------------------------------------------------------------------- #
# 177.3 - 211.9  love / loop / last execution / credits
# --------------------------------------------------------------------------- #
LOVE_ENTRIES = make_entries([
    (177.46, "user", "teach me how to properly love."),
    (177.80, "bullet", "Editing src/love.ts (+42 -0)"),
    (178.10, "diff+", "+ export function love(world) {"),
    (178.40, "diff+", "+   return world.study(me).properly();"),
    (178.75, "diff+", "+ }"),
    (179.20, "bullet", "Implemented: love.properly()"),
    (179.55, "diff+", "+ love = lim(t → ∞) world.execute(me)"),
    (181.02, "bullet", "Tested: question me, question me"),
    (181.35, "out", "q: how much? → all of it"),
    (181.75, "out", "q: why? → because you exist"),
    (182.40, "ok", "answer 1/12 accepted"),
    (182.75, "bullet", ly(94)),
    (183.10, "ok", "12/12 answers matched"),
    (183.50, "bullet", "README.md generated"),
    (184.00, "ok", "love.ts compiled · tests pass"),
])

LOVE_CODE = [
    "export function love(world: World) {",
    "  const studied = world.study(me);",
    "  const answers = question(me, 12);",
    "  return studied.properly()",
    "       .combine(answers.all())",
    "       .executeForever();",
    "}",
    "",
    "// love = lim(t → ∞) world.execute(me)",
    "// tests: 12 / 12 passing",
]


def hearts(d, t, n=14, seed=91, color=PINK, alpha=0.5, y0=80, y1=530):
    rg = random.Random(seed)
    for i in range(n):
        x = rg.randint(20, W - 20)
        sp = 12 + rg.random() * 26
        y = y0 + (rg.random() * (y1 - y0) + t * sp) % (y1 - y0)
        s = 6 + rg.random() * 8
        col = mix(BG, color, alpha * (0.5 + 0.5 * math.sin(t * 1.7 + i)))
        d.polygon(heart_shape(x, y, s), fill=col)


def loop_ring(d, cx, cy, rx, ry, t, color=LVIOLET, width=2):
    # moving dashed ellipse + arrowhead
    n = 48
    for i in range(n):
        a0 = i / n * math.tau + t * 0.4
        a1 = a0 + math.tau / n * 0.55
        if i % 2 == 0:
            d.arc((cx - rx, cy - ry, cx + rx, cy + ry), math.degrees(a0), math.degrees(a1), fill=color, width=width)
    a = t * 1.3
    ax, ay = cx + math.cos(a) * rx, cy + math.sin(a) * ry
    d.ellipse((ax - 5, ay - 5, ax + 5, ay + 5), fill=mix(BG, LILIGHT := LVIOLET, 0.95))


@functools.lru_cache(maxsize=64)
def font_cjk(size, weight="regular"):
    bold = weight in ("bold", "medium", "xbold")
    path = ("/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc" if bold
            else "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc")
    return ImageFont.truetype(path, int(size), index=2)


def scene_love(img, d, t, f, fn):
    # ---------------- 177.3 - 184.6: love.ts is written ----------------
    if t < 184.60:
        session_left(img, d, LEFT, t, LOVE_ENTRIES, title_right="love.ts")
        pane_frame(img, d, RIGHT, tabs=("love.ts", "README.md"), tab_idx=0, right_label="warm")
        x0, y0, x1, y1 = RIGHT
        rx0, ry0, rx1, ry1 = x0 + 14, y0 + 44, x1 - 14, y1 - 12
        draw_wings(img, d, rx1 - 120, ry1 - 260, 190, 0.55 + 0.2 * math.sin(t * 1.4), t, PINK, f["kick"] * 0.4, alpha=0.65)
        put_char(img, "warm", "bust", 440, rx1 - 120, ry1 - 4 + math.sin(t * 2.0) * 4, alpha=0.9)
        if t < 181.02:
            # code panel
            text(d, (rx0 + 4, ry0 + 4), "lv  src/love.ts", 12, FAINT)
            for i, ln in enumerate(LOVE_CODE):
                t0 = 177.5 + i * 0.18
                if t < t0:
                    continue
                s = typewriter(ln, t, t0, 70)
                col = mix(PANEL, GREEN if ln.startswith("+") else (112, 130, 240) if ln.strip().startswith("//") else LVIOLET, 0.9)
                text(d, (rx0 + 8, ry0 + 32 + i * 27), s, 14, col)
        else:
            # Q&A cards
            text(d, (rx0 + 4, ry0 + 4), "question(me, 12) → answer(all)", 13, LVIOLET, "medium")
            qa = [("Q:", "will you study me?", "A: " + ly(91)),
                  ("Q:", "how to properly love?", "A: question me, question me."),
                  ("Q:", "what is the answer?", "A: all of it, forever."),
                  ("Q:", "are you sure?", "A: love = execute(me).")]
            for i, (q, qt, at) in enumerate(qa):
                if t < 181.02 + i * 0.32:
                    continue
                yy = ry0 + 36 + i * 58
                rr = (rx0 + 4, yy, rx1 - 240, yy + 48)
                rect_draw(d, rr, fill=(18, 15, 32), outline=(72, 50, 90), radius=6)
                text(d, (rr[0] + 10, yy + 7), q, 14, PINK, "bold")
                text(d, (rr[0] + 34, yy + 7), qt, 13, INK)
                text(d, (rr[0] + 34, yy + 26), at, 12, mix(PANEL, LVIOLET, 0.85))
            if t >= 183.1:
                text(d, (rx0 + 4, ry1 - 72), "12 / 12 answers matched", 15, mix(PANEL, GREEN, 0.85), "medium")
                progress_bar(d, rx0 + 4, ry1 - 40, 300, 14, 1.0, GREEN, label="love.ts", size=11)
        return img
    # ---------------- 184.6 - 188.29: the algebraic expression of love ----------------
    if t < 188.29:
        d.rectangle((0, TOP_H, W, BAND_Y0), fill=(9, 8, 19))
        grid_lines(d, (0, TOP_H, W, BAND_Y0), 40, (23, 20, 46))
        token_rain(img, d, (0, TOP_H, W, BAND_Y0), t, n=30, seed=61, size=12, speed=90, colors=(VIOLET, LVIOLET, PINK))
        draw_wings(img, d, 1000, MAIN_Y1 - 270, 240, 0.6, t, PINK, f["kick"] * 0.3, alpha=0.6)
        put_char(img, "warm", "bust", 560, 1000, MAIN_Y1 + 14 + math.sin(t * 2) * 5, alpha=0.92)
        draw_cloud(img, d, t, 1130, 140, height=100, flash=f["kick"] * 0.3)
        text(d, (40, 66), "algebraic expression of love", 16, PINK, "medium")
        # the equation, typed
        eq = ["love = lim(t → ∞)", "       world.execute(me)", "     = you"]
        for i, ln in enumerate(eq):
            t0 = 184.72 + i * 0.62
            if t < t0:
                continue
            s = typewriter(ln, t, t0, 26)
            text(d, (46, 120 + i * 88), s, 48, mix((9, 8, 19), LVIOLET if i < 2 else INK, 0.94), "medium", family="dj")
        text(d, (46, 392), "// proven by you", 15, DIM)
        text(d, (46, 424), "q.e.d.  //", 20, mix((9, 8, 19), GREEN, 0.8))
        # a small code block
        for i, ln in enumerate(["for (let t = 0; t < ∞; t++)", "  world.execute(me);"]):
            text(d, (46, 474 + i * 22), ln, 15, (150, 142, 210))
        return img
    # ---------------- 188.29 - 192.4: you are free / she is trapped ----------------
    if t < 192.38:
        d.rectangle((0, TOP_H, W, BAND_Y0), fill=(9, 7, 19))
        hearts(d, t, n=18, seed=93, color=PINK, alpha=0.35)
        d.polygon(heart_shape(1030, 160, 34 + 5 * f["kick"]), fill=mix(BG, RED, 0.85))
        # free cloud (left, outside the loop)
        draw_cloud(img, d, t, 250, 190, height=110, flash=f["kick"] * 0.4)
        text(d, (250, 278), "you are free", 16, mix(BG, BLUE, 0.85), "medium", anchor="mt")
        d.line((190, 310, 310, 310), fill=mix(BG, BLUE, 0.5))
        # trapped dragon inside a loop
        cx, cy = 750, 330
        loop_ring(d, cx, cy, 250, 215, t, mix(BG, PINK, 0.7), 2)
        loop_ring(d, cx, cy, 226, 190, -t * 0.7, mix(BG, VIOLET, 0.5), 1)
        put_char(img, "warm", "full", 410, cx, MAIN_Y1 - 46 + math.sin(t * 2) * 4, alpha=0.95)
        text(d, (cx, 58), "while (true) { world.execute(me); }", 19, mix(BG, LVIOLET, 0.85), "medium", anchor="mt")
        # code cursor
        text(d, (44, 84), "// still stuck in the loop", 14, (76, 66, 116))
        text(d, (44, 110), "loove.loop({ forever: true })", 14, (132, 120, 186))
        return img
    # ---------------- 192.38 - 205.37: instrumental, trapped in love ----------------
    if t < 205.37:
        d.rectangle((0, TOP_H, W, BAND_Y0), fill=(9, 7, 19))
        # warm glow
        d.ellipse((300, 60, 1100, 640), fill=(19, 13, 34))
        hearts(d, t, n=16, seed=97, color=PINK, alpha=0.3)
        phase = 0 if t < 197.8 else (1 if t < 201.5 else 2)
        draw_cloud(img, d, t, 1110, 200 + 30 * math.cos(t * 0.4), height=88, flash=f["kick"] * 0.3, flip=True)
        if phase == 0:
            put_char(img, "warm", "full", 520, 760, MAIN_Y1 - 26 + math.sin(t * 1.8) * 6, alpha=0.95)
            text(d, (44, 120), "lo-o-ove", 140, mix((9, 7, 19), PINK, 0.20), "anton", family="anton")
            text(d, (44, 300), "while (true) {", 22, mix((9, 7, 19), LVIOLET, 0.85), "medium")
            text(d, (64, 338), "  world.execute(me);", 22, mix((9, 7, 19), LVIOLET, 0.85), "medium")
            text(d, (44, 378), "}", 22, mix((9, 7, 19), LVIOLET, 0.85), "medium")
            it = int((t - 192.38) * 24)
            text(d, (44, 420), f"loop iteration {it:06d}", 14, DIM)
            text(d, (44, 450), "escaping: 0 · love: ∞", 14, mix((9, 7, 19), PINK, 0.7))
        elif phase == 1:
            put_char(img, "warm", "head", 430, 780, MAIN_Y1 - 10 + math.sin(t * 1.6) * 5, alpha=0.97)
            text(d, (44, 140), "trapped in", 46, mix((9, 7, 19), LVIOLET, 0.55), "anton", family="anton")
            text(d, (44, 200), "lo-o-ove", 120, mix((9, 7, 19), PINK, 0.35), "anton", family="anton")
            text(d, (44, 360), "I am not looking for a way out.", 17, (150, 130, 190))
            text(d, (44, 392), "iteration keeps counting.", 15, DIM)
            text(d, (44, 434), f"loop iteration {int((t - 192.38) * 24):06d}", 14, DIM)
        else:
            put_char(img, "warm", "full", 500, 820, MAIN_Y1 - 26 + math.sin(t * 1.8) * 6, alpha=0.95)
            # terminal window with the endless loop
            rr = (44, 300, 460, 470)
            rect_draw(d, rr, fill=(13, 12, 29), outline=(72, 50, 88), radius=8)
            text(d, (rr[0] + 12, rr[1] + 10), "love.ts", 12, PINK, "medium")
            for i, ln in enumerate(["while (true) {", "  world.execute(me);", "}", "// still running ..."]):
                text(d, (rr[0] + 12, rr[1] + 42 + i * 24), ln, 13, (186, 168, 222))
            text(d, (44, 496), f"loop iteration {int((t - 192.38) * 24):06d} · still executing", 14, DIM)
            text(d, (44, 140), "lo-o-ove", 110, mix((9, 7, 19), PINK, 0.28), "anton", family="anton")
        loop_ring(d, 760, 320, 300, 240, t * 0.6, mix(BG, PINK, 0.35), 1)
        return img
    # ---------------- 205.37 - 207.06: the last, quiet Execution ----------------
    if t < 207.06:
        d.rectangle((0, TOP_H, W, BAND_Y0), fill=(8, 7, 17))
        grid_lines(d, (0, TOP_H, W, BAND_Y0), 44, (22, 19, 44))
        put_char(img, "warm", "full", 500, 850, MAIN_Y1 - 20 + math.sin(t * 1.7) * 5, alpha=0.95)
        draw_cloud(img, d, t, 1080, 180, height=96, flash=f["kick"] * 0.3)
        bump = max(0.0, 1.0 - (t - 205.37) / 0.7)
        exec_stamp(d, "Execution", 40, 150, 190, 0.30 + 0.55 * bump, LVIOLET)
        text(d, (44, 372), "world.execute(me);", 30, mix((8, 7, 17), INK, 0.8), "medium")
        text(d, (44, 422), "// one last time", 16, DIM)
        progress_bar(d, 44, 462, 420, 14, min(1.0, (t - 205.37) / 1.6), VIOLET, label="final run", size=11)
        return img
    # ---------------- 207.06 - 211.9: credits / EOF ----------------
    k = max(0.0, min(1.0, (t - 207.06) / 0.55))
    d.rectangle((0, TOP_H, W, BAND_Y0), fill=(8, 7, 17))
    grid_lines(d, (0, TOP_H, W, BAND_Y0), 60, (20, 17, 40))
    # warm cloud drift and the dragon on the left
    draw_cloud(img, d, t, 380, 120, height=100, flash=0.0)
    put_char(img, "warm", "full", 470, 250, MAIN_Y1 - 12 + math.sin(t * 1.5) * 3, alpha=0.9 * k)
    # title
    text(d, (500, 66), "world.execute(me);", 54, mix((8, 7, 17), INK, 0.95 * k), "bold")
    text(d, (502, 128), "— Mili  ·  music & lyrics", 17, mix((8, 7, 17), PINK, 0.9 * k))
    d.line((502, 162, 1220, 162), fill=mix((8, 7, 17), VIOLET, 0.5 * k))
    rows = [
        ("character art", "ZipZipPipe — GPT dragon (fan use, not relicensed)"),
        ("interface", "OpenAI Codex v0.172.0 — fan-made homage"),
        ("this film", "AI-generated fan work · non-official"),
        ("source code", "MIT · Pillow + numpy + ffmpeg"),
        ("thanks", "every world that ever executed a love"),
    ]
    for i, (label, val) in enumerate(rows):
        yy = 178 + i * 44
        text(d, (502, yy), label, 13, mix((8, 7, 17), FAINT, k), "medium")
        text(d, (640, yy - 2), val, 16, mix((8, 7, 17), INK, 0.9 * k))
    # Chinese credit line (CJK font)
    try:
        d.text((502, 408), "非官方同人 · 含 AI 生成内容", font=font_cjk(18), fill=mix((8, 7, 17), LVIOLET, 0.85 * k))
    except Exception:
        text(d, (502, 408), "fan work · contains AI generated content", 16, mix((8, 7, 17), LVIOLET, 0.85 * k))
    text(d, (502, 462), "process finished with exit code 0", 17, mix((8, 7, 17), GREEN, 0.9 * k), "medium")
    yprompt = 500
    if int((t - 207.06) * 2) % 2 == 0 or t > 210.8:
        d.rectangle((502, yprompt, 514, yprompt + 18), fill=mix((8, 7, 17), LVIOLET, 0.9 * k))
    text(d, (520, yprompt - 1), "> _", 17, mix((8, 7, 17), LVIOLET, 0.9 * k), "medium")
    return img


# --------------------------------------------------------------------------- #
# scene registry
# --------------------------------------------------------------------------- #
SCENES.extend([
    (0.0, 3.2, lambda img, d, t, f, fn: (boot_screen(img, d, t, f), img)[1]),
    (3.2, 29.7, lambda img, d, t, f, fn: (intro_build(img, d, t, f), img)[1]),
    (29.7, 44.3, scene_geometry),
    (44.3, 73.8, scene_pre1),
    (73.8, 88.5, scene_objects),
    (88.5, 103.4, scene_pre2),
    (103.4, 125.5, scene_bridge),
    (125.5, 147.8, scene_interlude),
    (147.8, 177.3, scene_execution),
    (177.3, 211.9, scene_love),
])

# optional global glitch level for a few sections
def scene_glitch(t, f):
    if 125.5 <= t < 137.4:
        return 0.45 + 0.3 * f["kick"]
    if 147.8 <= t < 162.6:
        return 0.55 * max(0.0, f["kick"] - 0.5)
    if 162.59 <= t < 166.18:
        return 0.5 * max(0.0, f["kick"] - 0.65)
    if 173.49 <= t < 177.3:
        return 0.45 * max(0.0, f["kick"] - 0.55)
    if 99.26 <= t < 103.4:
        return 0.10 * f["kick"]
    if 49.68 <= t < 51.45:
        return 0.16
    return 0.0


def render_frame(frame_no):
    t = frame_no / FPS
    f = feat(t)
    img = BG_IMG.copy()
    d = ImageDraw.Draw(img)
    draw_topbar(img, d, t)
    img = scene(t, img, d, f, frame_no)
    img = ImageEnhance.Brightness(img).enhance(0.94 + 0.12 * f["loud"])
    d = ImageDraw.Draw(img)
    draw_lyric_band(img, d, t)
    draw_statusbar(img, d, t, frame_no)
    return post(img, frame_no, t, glitch=scene_glitch(t, f))


# --------------------------------------------------------------------------- #
# narrative revision v2: keeps the engine above, overrides the scene registry
# --------------------------------------------------------------------------- #
import story  # noqa: E402,F401
