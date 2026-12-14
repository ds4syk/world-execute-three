"""Real Wikimedia Commons imagery, graded into the deep-space / holo-card look.

The curated source files live in ``../assets/web/`` and are read-only.  Exact
authors, licences and source links are recorded in ``../assets/web/SOURCES.md``
and copied into this project's CREDITS.md / NOTICE.md.  All crop, grade,
white-key, holo-scan and engraving treatments here are adaptations:
CC BY-SA 3.0 sources (eggplant_solanum_melongena.jpg, tomato_tomato_je.jpg)
remain CC BY-SA 3.0, and these adapted renderings are shared under CC BY-SA 4.0.
"""
from __future__ import annotations

from functools import lru_cache

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageOps

from . import config, uikit
from .fonts import get_font
from .util import clamp, hash01

W, H = config.W, config.H
C = config.COL

EYE_CROP = (0.06, 0.012, 0.94, 0.585)

# Only the image cards used in this version.  The full curated pool is larger;
# this list is the one repeated in CREDITS.md / NOTICE.md for this release.
PHOTO_SPECS = {
    "eggplant_solanum": {
        "file": "eggplant_solanum_melongena.jpg",
        "label": "eggplant",
        "sub": "Solanum melongena",
        "accent": C["purple"],
        "focus": (0.50, 0.45),
        "brightness": 0.90,
        "saturation": 0.94,
    },
    "eggplant_ronde": {
        "file": "eggplant_aubergine_ronde.jpg",
        "label": "eggplant",
        "sub": "Aubergine ronde",
        "accent": C["purple"],
        "focus": (0.50, 0.46),
        "brightness": 0.90,
        "saturation": 0.95,
    },
    "tomato": {
        "file": "tomato_tomato_je.jpg",
        "label": "tomato",
        "sub": "Solanum lycopersicum",
        "accent": (255, 120, 130),
        "focus": (0.50, 0.48),
        "brightness": 0.96,
        "saturation": 1.00,
        "cutout": True,
        "matte": "tomato",
    },
    "tomato_stone": {
        "file": "tomato_first365.jpg",
        "label": "tomato",
        "sub": "Solanum lycopersicum",
        "accent": (255, 120, 130),
        "focus": (0.50, 0.50),
        "brightness": 0.86,
        "saturation": 0.94,
    },
    "cat_pandora": {
        "file": "cat_pandora_tabby.jpg",
        "label": "tabby cat",
        "sub": "Pandora · alert",
        "accent": C["amber"],
        "focus": (0.50, 0.38),
        "brightness": 0.86,
        "saturation": 0.80,
    },
    "cat_sleep": {
        "file": "cat_sleeping_tabby.jpg",
        "label": "tabby cat",
        "sub": "sleeping · purr",
        "accent": C["amber"],
        "focus": (0.50, 0.50),
        "brightness": 0.88,
        "saturation": 0.82,
    },
    "god_eye": {
        "file": "god_eye_engraving.png",
        "label": "only God",
        "sub": "Allain · 1926 · Public Domain",
        "accent": C["amber"],
        "focus": (0.50, 0.45),
        "brightness": 0.90,
        "saturation": 1.00,
        "crop": EYE_CROP,
    },
    "bastet": {
        "file": "bastet_relief.jpg",
        "label": "Bastet",
        "sub": "cat god · stone relief",
        "accent": C["amber"],
        "focus": (0.50, 0.50),
        "brightness": 0.88,
        "saturation": 0.84,
    },
}


@lru_cache(maxsize=32)
def _load(name: str) -> Image.Image:
    return ImageOps.exif_transpose(Image.open(config.WEB / name)).convert("RGB")


@lru_cache(maxsize=240)
def _rounded_mask(w: int, h: int, radius: int) -> Image.Image:
    m = Image.new("L", (w * 2, h * 2), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, w * 2 - 1, h * 2 - 1), radius=radius * 2, fill=255)
    return m.resize((w, h), Image.LANCZOS)


def _crop_norm(im: Image.Image, crop: tuple[float, float, float, float] | None) -> Image.Image:
    if not crop:
        return im
    w, h = im.size
    x0, y0, x1, y1 = crop
    return im.crop((int(x0 * w), int(y0 * h), int(x1 * w), int(y1 * h)))


def _white_key(im: Image.Image) -> Image.Image:
    """Remove a connected near-white background; enclosed highlights stay."""
    rgb = im.convert("RGB")
    arr = np.asarray(rgb)
    mn = arr.min(axis=2)
    mx = arr.max(axis=2)
    cand = ((mn >= 228) & ((mx - mn) <= 28)).astype(np.uint8) * 255
    mask = Image.fromarray(cand, "L").copy()
    w, h = mask.size
    seeds = []
    for x in range(0, w, 8):
        seeds.extend(((x, 0), (x, h - 1)))
    for y in range(0, h, 8):
        seeds.extend(((0, y), (w - 1, y)))
    for seed in seeds:
        if mask.getpixel(seed) == 255:
            ImageDraw.floodfill(mask, seed, 128)
    alpha = Image.fromarray(np.where(np.asarray(mask) == 128, 0, 255).astype(np.uint8), "L")
    # soften the cut edge very slightly; white paper grain is already gone.
    alpha = alpha.filter(ImageFilter.GaussianBlur(0.7))
    out = rgb.convert("RGBA")
    out.putalpha(alpha)
    bbox = out.getchannel("A").getbbox()
    if bbox:
        out = out.crop(bbox)
    return out


def _tomato_key(im: Image.Image) -> Image.Image:
    """Matte a red tomato cluster on a white studio table.

    The table casts a warm/red bounce shadow that a plain white key keeps.  A
    saturation/value foreground mask follows the tomatoes and green stems,
    morphological closing fills specular highlights, and the exterior is
    flood-filled away.  This is a matte for one particular CC BY-SA photograph,
    not a generic background remover.
    """
    rgb = im.convert("RGB")
    arr = np.asarray(rgb).astype(np.float32)
    mx = arr.max(axis=2)
    mn = arr.min(axis=2)
    sat = mx - mn
    fg = (sat > 115) | (mx < 145)
    mask = Image.fromarray((fg.astype(np.uint8) * 255), "L")
    mask = mask.filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.MinFilter(5))
    inv = Image.fromarray(255 - np.asarray(mask), "L").copy()
    w, h = inv.size
    seeds = []
    for x in range(0, w, 8):
        seeds.extend(((x, 0), (x, h - 1)))
    for y in range(0, h, 8):
        seeds.extend(((0, y), (w - 1, y)))
    for seed in seeds:
        if inv.getpixel(seed) == 255:
            ImageDraw.floodfill(inv, seed, 128)
    filled = Image.fromarray(np.where(np.asarray(inv) == 128, 0, 255).astype(np.uint8), "L")
    alpha = filled.filter(ImageFilter.GaussianBlur(0.7))
    out = rgb.convert("RGBA")
    out.putalpha(alpha)
    bbox = out.getchannel("A").getbbox()
    if bbox:
        out = out.crop(bbox)
    return out


@lru_cache(maxsize=96)
def _fit_photo(name: str, w: int, h: int, focus_x: float, focus_y: float,
               crop: tuple[float, float, float, float] | None,
               brightness: float, saturation: float) -> Image.Image:
    im = _crop_norm(_load(name), crop)
    im = ImageOps.fit(im, (w, h), method=Image.LANCZOS, centering=(focus_x, focus_y))
    im = ImageEnhance.Brightness(im).enhance(brightness)
    im = ImageEnhance.Color(im).enhance(saturation)
    return im


@lru_cache(maxsize=32)
def _fit_cutout(name: str, w: int, h: int, inset: float = 0.035) -> Image.Image:
    if name == "tomato_tomato_je.jpg":
        cut = _tomato_key(_load(name))
    else:
        cut = _white_key(_load(name))
    cw, ch = cut.size
    aw, ah = w * (1 - inset * 2), h * (1 - inset * 2)
    scale = min(aw / cw, ah / ch)
    nw, nh = max(1, int(cw * scale)), max(1, int(ch * scale))
    cut = cut.resize((nw, nh), Image.LANCZOS)
    canvas = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    canvas.paste(cut, ((w - nw) // 2, (h - nh) // 2), cut)
    return canvas


@lru_cache(maxsize=48)
def _window_bg(w: int, h: int, accent: tuple[int, int, int]) -> Image.Image:
    yy = np.linspace(0.0, 1.0, h)[:, None]
    arr = np.zeros((h, w, 4), dtype=np.float32)
    top = np.array((6, 10, 28), dtype=np.float32)
    bot = np.array((18, 8, 38), dtype=np.float32)
    arr[..., 0] = top[0] * (1 - yy) + bot[0] * yy
    arr[..., 1] = top[1] * (1 - yy) + bot[1] * yy
    arr[..., 2] = top[2] * (1 - yy) + bot[2] * yy
    arr[..., 3] = 255
    yy2, xx2 = np.mgrid[0:h, 0:w]
    rr = ((xx2 - w * 0.5) / (w * 0.55)) ** 2 + ((yy2 - h * 0.42) / (h * 0.55)) ** 2
    glow = np.exp(-rr * 1.6) * 0.42
    for c in range(3):
        arr[..., c] += accent[c] * glow
    arr[..., :3] = np.clip(arr[..., :3], 0, 255)
    im = Image.fromarray(arr.astype(np.uint8), "RGBA")
    d = ImageDraw.Draw(im)
    for i in range(34):
        x = 8 + hash01(i, 2.0) * (w - 16)
        y = 8 + hash01(i, 3.0) * (h - 16)
        tw = 0.7 + hash01(i, 4.0) * 0.8
        d.ellipse((x - tw, y - tw, x + tw, y + tw), fill=(235, 240, 255, 120))
    return im


def _holo_window(name: str, key: str, w: int, h: int, t: float) -> Image.Image:
    spec = PHOTO_SPECS[key]
    if spec.get("cutout"):
        win = _window_bg(w, h, spec["accent"]).copy()
        cut = _fit_cutout(spec["file"], w, h)
        win.alpha_composite(cut)
    else:
        win = _fit_photo(
            spec["file"], w, h, spec["focus"][0], spec["focus"][1],
            spec.get("crop"), spec["brightness"], spec["saturation"],
        ).convert("RGBA")
    ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    # CRT/holo scan lines
    for yy in range(2, h, 5):
        d.line((0, yy, w, yy), fill=(170, 205, 255, 16))
    # slow scanning band
    sx = int(((t * 0.21) % 1.0) * (w + 60)) - 30
    d.rectangle((sx, 0, sx + 18, h), fill=(180, 235, 255, 22))
    # subtle dark vignette
    for k in range(22):
        alpha = int(9 * (1 - k / 22))
        d.rounded_rectangle((k, k, w - 1 - k, h - 1 - k), radius=16,
                            outline=(0, 0, 0, alpha), width=1)
    win = Image.alpha_composite(win, ov)
    win.putalpha(_rounded_mask(w, h, 14))
    return win


def _card_window(win: Image.Image, accent: tuple[int, int, int]) -> None:
    pass


def photo_card(base: Image.Image, key: str, cx: float, cy: float, w: int, h: int,
               t: float, alpha: float = 1.0, label: str | None = None,
               sub: str | None = None, focus: tuple[float, float] | None = None,
               crop: tuple[float, float, float, float] | None = None,
               cutout: bool | None = None, radius: int = 20,
               label_h: int = 42, badge: str | None = None,
               card_alpha: float = 1.0) -> None:
    """A photoreal artifact card with a glass frame, holo scans and a label."""
    a = clamp(alpha)
    if a <= 0.01:
        return
    spec = PHOTO_SPECS[key]
    accent = spec["accent"]
    # Build a local card tile; all art is composed at 1x and pasted through fade.
    card = uikit.panel_tile(int(w), int(h), radius, "glass").copy()
    m = 10
    pw, ph = int(w) - 2 * m, int(h) - 2 * m - label_h
    win = _holo_window(spec["file"], key, pw, ph, t)
    card.alpha_composite(win, (m, m))
    d = ImageDraw.Draw(card)
    # photo border and corner brackets
    d.rounded_rectangle((m, m, m + pw - 1, m + ph - 1), radius=14,
                        outline=(*accent, 135), width=2)
    arm = 18
    for (sx, sy, dx, dy) in ((m + 6, m + 6, 1, 1), (m + pw - 7, m + 6, -1, 1),
                             (m + 6, m + ph - 7, 1, -1), (m + pw - 7, m + ph - 7, -1, -1)):
        d.line((sx, sy, sx + dx * arm, sy), fill=(245, 248, 255, 150), width=2)
        d.line((sx, sy, sx, sy + dy * arm), fill=(245, 248, 255, 150), width=2)
    # top-left hologram tag
    if badge:
        d.rounded_rectangle((m + 10, m + 10, m + 10 + 78, m + 32), radius=8,
                            fill=(8, 12, 28, 180), outline=(*accent, 100), width=1)
        d.text((m + 20, m + 21), badge, font=get_font("mono", 8.5),
               fill=(*accent, 235), anchor="lm")
    # label bar
    ly0 = h - m - label_h + 2
    d.rounded_rectangle((m, ly0, w - m - 1, h - m - 2), radius=12,
                        fill=(7, 11, 26, 215), outline=(*accent, 70), width=1)
    label_text = label if label is not None else spec["label"]
    sub_text = sub if sub is not None else spec["sub"]
    lf = get_font("sans_bold", 17 if h >= 250 else 14)
    sf = get_font("mono", 9 if h >= 250 else 8)
    d.text((m + 14, ly0 + label_h * 0.42), label_text, font=lf,
           fill=(242, 246, 255, int(245 * card_alpha)), anchor="lm")
    d.text((w - m - 14, ly0 + label_h * 0.60), sub_text, font=sf,
           fill=(*accent, int(215 * card_alpha)), anchor="rm")
    # top-right small live dot
    d.ellipse((w - m - 24, m + 14, w - m - 16, m + 22), fill=(*accent, 220))
    d.rounded_rectangle((1, 1, w - 2, h - 2), radius=radius - 1,
                        outline=(*accent, 55), width=1)
    # outer glow (subtle); computed as a blurred accent frame
    glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.rounded_rectangle((0, 0, w - 1, h - 1), radius=radius, outline=(*accent, 110), width=4)
    glow = glow.filter(ImageFilter.GaussianBlur(8))
    uikit.paste_fade(base, glow, cx - w / 2, cy - h / 2, a * 0.9)
    uikit.paste_fade(base, card, cx - w / 2, cy - h / 2, a)


def photo_tile(base: Image.Image, key: str, x: float, y: float, size: int,
               t: float, alpha: float = 1.0, focus: tuple[float, float] | None = None,
               crop: tuple[float, float, float, float] | None = None,
               cutout: bool | None = None, radius: int = 10,
               border: bool = True) -> None:
    """Small photo thumbnail for life cards / memory orbits (no text)."""
    a = clamp(alpha)
    if a <= 0.01:
        return
    spec = PHOTO_SPECS[key]
    if focus is None:
        focus = spec["focus"]
    if crop is None:
        crop = spec.get("crop")
    if cutout is None:
        cutout = spec.get("cutout", False)
    if cutout:
        win = _window_bg(size, size, spec["accent"]).copy()
        cut = _fit_cutout(spec["file"], size, size)
        win.alpha_composite(cut)
    else:
        win = _fit_photo(spec["file"], size, size, focus[0], focus[1], crop,
                         spec["brightness"], spec["saturation"]).convert("RGBA")
    win.putalpha(_rounded_mask(size, size, radius))
    # holographic scan overlay
    ov = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    for yy in range(2, size, 4):
        d.line((0, yy, size, yy), fill=(180, 210, 255, 18))
    sx = int(((t * 0.30) % 1.0) * size)
    d.rectangle((sx, 0, sx + 5, size), fill=(200, 240, 255, 26))
    win = Image.alpha_composite(win, ov)
    win.putalpha(_rounded_mask(size, size, radius))
    uikit.paste_fade(base, win, x, y, a)
    if border:
        ov2 = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        d2 = ImageDraw.Draw(ov2)
        d2.rounded_rectangle((0, 0, size - 1, size - 1), radius=radius,
                             outline=(*spec["accent"], 170), width=1)
        uikit.paste_fade(base, ov2, x, y, a)


@lru_cache(maxsize=12)
def _engraving_layer(name: str, w: int, h: int,
                     crop: tuple[float, float, float, float],
                     color: tuple[int, int, int], glow: float) -> Image.Image:
    im = _crop_norm(_load(name).convert("L"), crop)
    im = ImageOps.fit(im, (w, h), method=Image.LANCZOS, centering=(0.5, 0.5))
    arr = np.asarray(im).astype(np.float32) / 255.0
    ink = np.clip((1.0 - arr - 0.06) / 0.72, 0.0, 1.0)
    yy, xx = np.mgrid[0:h, 0:w]
    nx = (xx - w / 2) / (w / 2)
    ny = (yy - h / 2) / (h / 2)
    rr = np.sqrt(nx * nx + ny * ny)
    # smooth elliptical falloff: no rectangular paper edge remains
    fade = np.clip((1.02 - rr) / 0.52, 0.0, 1.0)
    ink = ink * fade
    alpha = Image.fromarray((ink * 255).astype(np.uint8), "L")
    glow_layer = alpha.filter(ImageFilter.GaussianBlur(glow)).point(lambda v: int(v * 0.72))
    alpha = ImageChops.screen(alpha, glow_layer)
    out = Image.new("RGBA", (w, h), (*color, 0))
    out.putalpha(alpha)
    return out


def engraving_eye(base: Image.Image, cx: float, cy: float, w: int, h: int,
                  t: float, alpha: float = 1.0, color: tuple[int, int, int] | None = None,
                  crop: tuple[float, float, float, float] = EYE_CROP,
                  glow: float = 6.0) -> None:
    """The public-domain all-seeing-eye engraving, inverted into a ghost halo."""
    a = clamp(alpha)
    if a <= 0.01:
        return
    color = color or C["amber"]
    layer = _engraving_layer("god_eye_engraving.png", int(w), int(h), crop, color, glow)
    uikit.paste_fade(base, layer, cx - w / 2, cy - h / 2, a)


def engraving_card(base: Image.Image, key: str, cx: float, cy: float, w: int, h: int,
                   t: float, alpha: float = 1.0, badge: str | None = None) -> None:
    photo_card(base, key, cx, cy, w, h, t, alpha=alpha, badge=badge)


# The exact files referenced by this project; used by docs/report checks.
USED_FILES = [
    "eggplant_solanum_melongena.jpg",
    "eggplant_aubergine_ronde.jpg",
    "tomato_tomato_je.jpg",
    "tomato_first365.jpg",
    "cat_pandora_tabby.jpg",
    "cat_sleeping_tabby.jpg",
    "god_eye_engraving.png",
    "bastet_relief.jpg",
]
