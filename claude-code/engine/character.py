"""Load ZipZipPipe's Claude art, cut it out and derive the print / line variants."""
from __future__ import annotations

import math
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from . import config as C
from . import utils as U

BIG_W = 900


def _source_path():
    return C.CHAR_SRC


def _cache_dir():
    d = C.CACHE / "char"
    d.mkdir(parents=True, exist_ok=True)
    return d


def _mask_cutout(rgb: Image.Image):
    """Return an L silhouette for the cream-background character art."""
    w, h = rgb.size
    a = np.asarray(rgb).astype(np.float32) / 255.0
    lum = a.mean(2)
    sat = a.max(2) - a.min(2)
    bg = ((lum > 0.955) & (sat < 0.055)).astype(np.uint8) * 255
    mask = Image.fromarray(bg, "L").copy()
    for x in range(0, w, 24):
        for y in (0, h - 1):
            if mask.getpixel((x, y)) == 255:
                ImageDraw.floodfill(mask, (x, y), 128)
    for y in range(0, h, 24):
        for x in (0, w - 1):
            if mask.getpixel((x, y)) == 255:
                ImageDraw.floodfill(mask, (x, y), 128)
    m = np.asarray(mask)
    fg = (m != 128).astype(np.uint8) * 255
    # remove specks and smooth the outline
    fgi = Image.fromarray(fg, "L").filter(ImageFilter.MinFilter(3)).filter(ImageFilter.MaxFilter(3))
    fgi = fgi.filter(ImageFilter.GaussianBlur(0.7))
    fgi = fgi.point(lambda v: 255 if v > 120 else 0)
    return fgi


def _bayer(n=4):
    if n == 1:
        return np.array([[0.0]])
    b = _bayer(n // 2)
    return np.block([[4 * b + 0, 4 * b + 2], [4 * b + 3, 4 * b + 1]]) / (n * n)


def _variants(rgb: Image.Image, alpha: Image.Image):
    w, h = rgb.size
    a = np.asarray(rgb).astype(np.float32) / 255.0
    lum = a.mean(2)
    mx = a.max(2)
    mn = a.min(2)
    sat = mx - mn
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    orange_mask = (sat > 0.26) & (r > g + 0.015) & (g > b + 0.005)
    cut = np.asarray(alpha) > 120

    # --- warm full-colour art (used for key close-ups / full-art moments)
    warm = np.asarray(rgb).astype(np.float32).copy()
    white = ((lum > 0.955) & (sat < 0.05)) | ((lum > 0.985))
    warm[white] = warm[white] * 0.0 + np.array(C.PAPER_L) * 1.0
    # gentle sepia so it sits on cream stock
    warm = warm * np.array([1.0, 0.955, 0.88]) + np.array([6, 2, 0])
    warm = np.clip(warm, 0, 255).astype(np.uint8)
    warm_im = Image.fromarray(warm, "RGB")

    # --- three-ink screen print on a light paper cut-out
    bayer = _bayer(4)
    yy, xx = np.mgrid[0:h, 0:w]
    cell = 3
    thr = bayer[(yy // cell) % 4, (xx // cell) % 4]
    ink_amt = np.clip((0.63 - lum) / 0.42, 0, 1) ** 0.9
    dither_ink = ink_amt > thr
    ink = (lum < 0.30) | (dither_ink & (lum < 0.66))
    orange = orange_mask & (~ink)
    orange_dark = orange & (lum < 0.58)
    duo = np.zeros((h, w, 3), dtype=np.uint8)
    duo[:, :] = np.array(C.PAPER_L, dtype=np.uint8)
    duo[orange] = np.array(C.ORANGE, dtype=np.uint8)
    duo[orange_dark] = np.array(C.ORANGE_D, dtype=np.uint8)
    duo[ink] = np.array(C.INK, dtype=np.uint8)
    # a little ink dot texture in the paper tones for a printed feel
    grain = (np.random.default_rng(11).random((h, w)) < 0.035) & cut
    duo[grain & ~ink & ~orange] = np.array(C.PAPER_D, dtype=np.uint8)
    duo_im = Image.fromarray(duo, "RGB")

    # --- cut-paper silhouette (for dark backgrounds)
    light = np.zeros((h, w, 3), dtype=np.uint8)
    light[:, :] = np.array(C.PAPER_L, dtype=np.uint8)
    light[orange] = np.array(C.ORANGE, dtype=np.uint8)
    light[ink] = np.array(C.INK, dtype=np.uint8)
    light_im = Image.fromarray(light, "RGB")

    # --- solid ink silhouette
    ink_mask = np.zeros((h, w), dtype=np.uint8)
    ink_mask[cut] = 255
    ink_rgba = Image.new("RGBA", (w, h), C.INK + (255,))
    ink_rgba.putalpha(Image.fromarray(ink_mask, "L"))

    # --- line-art plate
    lf = lum.astype(np.float32)
    gy, gx = np.gradient(lf)
    mag = np.hypot(gx, gy)
    edge = mag > 0.045
    # outer contour
    fmask = Image.fromarray((cut * 255).astype(np.uint8), "L")
    eroded = fmask.filter(ImageFilter.MinFilter(3))
    contour = np.asarray(fmask) > 120
    contour &= ~(np.asarray(eroded) > 120)
    edge = edge | contour
    eimg = Image.fromarray((edge * 255).astype(np.uint8), "L").filter(ImageFilter.MaxFilter(3))
    eimg = eimg.filter(ImageFilter.GaussianBlur(0.5))
    # classify edge colour
    col = np.zeros((h, w, 3), dtype=np.uint8)
    col[:] = np.array(C.INK, dtype=np.uint8)
    col[orange_mask] = np.array(C.ORANGE_D, dtype=np.uint8)
    line_im = Image.fromarray(col, "RGB").convert("RGBA")
    line_im.putalpha(eimg)
    col2 = np.zeros((h, w, 3), dtype=np.uint8)
    col2[:] = np.array(C.TERM_TEXT, dtype=np.uint8)
    col2[orange_mask] = np.array(C.ORANGE, dtype=np.uint8)
    line_light = Image.fromarray(col2, "RGB").convert("RGBA")
    line_light.putalpha(eimg)

    alpha = alpha
    out = {
        "warm": (warm_im.convert("RGBA"), alpha),
        "duo": (duo_im.convert("RGBA"), alpha),
        "light": (light_im.convert("RGBA"), alpha),
        "ink": (ink_rgba, None),
        "line": (line_im, None),
        "line_light": (line_light, None),
    }
    return out


def _build():
    cache = _cache_dir()
    names = ["warm", "duo", "light", "ink", "line", "line_light"]
    needed = [cache / f"{n}.png" for n in names]
    if all(p.exists() for p in needed):
        return
    src = Image.open(_source_path()).convert("RGB")
    w = BIG_W
    h = int(round(src.height * w / src.width))
    rgb = src.resize((w, h), Image.LANCZOS)
    alpha = _mask_cutout(rgb)
    variants = _variants(rgb, alpha)
    for n, (im, a) in variants.items():
        if a is not None:
            im = im.copy()
            im.putalpha(a)
        im.save(cache / f"{n}.png")
    # cache the silhouette too
    alpha.save(cache / "silhouette.png")


def ensure_assets():
    _build()


@lru_cache(maxsize=32)
def _variant(name: str):
    _build()
    im = Image.open(_cache_dir() / f"{name}.png").convert("RGBA")
    return im


# crops in the 900-wide cut-out coordinate space
CROPS = {
    "full": None,
    "eye": (382, 92, 578, 288),
    "bust": (270, 25, 650, 430),
    "book": (195, 300, 470, 660),
    "skirt": (80, 780, 830, 1612),
}


def base_image(name="duo", crop="full"):
    im = _variant(name)
    box = CROPS.get(crop)
    if box:
        im = im.crop(box)
    return im


@lru_cache(maxsize=128)
def char_image(name="duo", height=520, crop="full", flip=False):
    """Character at a given pixel height (width follows aspect), cached."""
    ensure_assets()
    im = base_image(name, crop)
    height = int(max(16, round(height / 4) * 4))
    w = max(1, int(round(im.width * height / im.height)))
    im = im.resize((w, height), Image.LANCZOS)
    if flip:
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
    return im


def char_size(name, height, crop="full"):
    im = char_image(name, height, crop)
    return im.size


def paste_char(base, name, height, cx=None, bottom=None, top=None, left=None,
               angle=0.0, opacity=1.0, crop="full", flip=False, shadow=True,
               shadow_alpha=0.16, kick=0.0, sway=0.0, anchor="mb", layer=None):
    """Paste the character.  Returns the drawn bounding box (x0,y0,x1,y1)."""
    im = char_image(name, height, crop, flip)
    if angle:
        im = im.rotate(angle, expand=True, resample=Image.BICUBIC)
    w, h = im.size
    if left is not None:
        x = left
    else:
        x = int((cx if cx is not None else C.W / 2) - w / 2)
    if bottom is not None:
        y = int(bottom - h)
    elif top is not None:
        y = int(top)
    else:
        y = int(C.H / 2 - h / 2)
    if shadow:
        rx = w * 0.35
        ry = max(6, h * 0.025)
        U.draw_shadow_ellipse(base, x + w / 2, min(C.H - 4, y + h - 6), rx, ry,
                              alpha=shadow_alpha)
    if opacity < 0.997:
        im = im.copy()
        a = im.getchannel("A").point(lambda v: int(v * opacity))
        im.putalpha(a)
    base.paste(im, (x, y), im)
    return (x, y, x + w, y + h)


# ---------------------------------------------------------------------------
# animated decoration tied to the music
# ---------------------------------------------------------------------------

def float_petals(base, t, count=18, area=(60, 60, 1220, 520), color=C.ORANGE,
                 size=8, speed=0.12, alpha=0.7, seed=3, drift=26.0, kick=0.0):
    """Slow paper petals drifting down the page (no particle rain)."""
    def h(k):
        return (math.sin(k * 12.9898 + seed * 78.233) * 43758.5453) % 1.0
    for i in range(count):
        phase = (i * 0.37 + seed * 0.11) % 1.0
        x0 = area[0] + h(i + 1) * (area[2] - area[0])
        y = area[1] + ((phase + t * speed * (0.6 + 0.5 * h(i + 2))) % 1.0) * (area[3] - area[1])
        x = x0 + math.sin(t * 0.5 + i) * drift
        sz = size * (0.55 + 0.8 * h(i + 3))
        ang = (t * 30 + i * 47) % 360
        U.petal_shape(base, x, y, sz, ang, color, alpha=alpha * (0.5 + 0.5 * h(i + 4)))


@lru_cache(maxsize=64)
def char_stipple(name="duo", height=280, crop="full", n=260, seed=0, color=C.ORANGE_D):
    """Claude dissolving into a cloud of points (deterministic)."""
    ensure_assets()
    im = char_image(name, height, crop)
    arr = np.asarray(im)
    ys, xs = np.where(arr[..., 3] > 100)
    if len(xs) == 0:
        return Image.new("RGBA", im.size, (0, 0, 0, 0))
    rng = np.random.default_rng(1000 + seed)
    if len(xs) > n:
        idx = rng.choice(len(xs), n, replace=False)
        xs, ys = xs[idx], ys[idx]
    out = Image.new("RGBA", im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(out)
    for x, y in zip(xs, ys):
        r = 1.5 + (int(x + y) % 3) * 0.6
        d.ellipse((x - r, y - r, x + r, y + r), fill=color + (230,))
    return out
