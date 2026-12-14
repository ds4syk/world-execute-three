"""Zero-gravity character staging.  The actual ZipZipPipe Gemini art is used
in every mode: original, duotone, warm/cool, hologram, close-up, silhouette,
and a constellation of sampled stars that assembles into the same silhouette.
"""
from __future__ import annotations

import math

import numpy as np
from PIL import Image, ImageDraw

from . import config
from .util import clamp, ease_out, gradient_color, mix

W, H = config.W, config.H
EYE_COLORS = (config.COL["amber"], config.COL["pink"])


def _row_shift(im: Image.Image, dx: np.ndarray) -> Image.Image:
    if not np.any(dx):
        return im
    arr = np.asarray(im)
    h, w = arr.shape[:2]
    cols = np.arange(w, dtype=np.int32)[None, :] - dx.astype(np.int32)[:, None]
    cols = np.clip(cols, 0, w - 1)
    rows = np.arange(h, dtype=np.int32)[:, None]
    out = arr[rows, cols]
    return Image.fromarray(np.ascontiguousarray(out), "RGBA")


def warped(im: Image.Image, t: float, kick: float, amp: float = 1.0, ears: bool = True) -> Image.Image:
    """Sinusoidal row shear: hair / coat tails / skirt sway plus ear jiggle."""
    arr = np.asarray(im)
    h, w = arr.shape[:2]
    if h < 16 or w < 8:
        return im
    ys = np.arange(h, dtype=np.float32)
    yk = np.clip((ys - 0.42 * h) / (0.58 * h), 0.0, 1.0)
    dx_bottom = (amp * 0.011 * h) * (yk ** 1.5) * np.sin(ys / h * math.tau * 2.2 - t * 2.1)
    dx_top = 0.0
    if ears:
        kt = np.clip(1.0 - ys / (0.17 * h), 0.0, 1.0)
        dx_top = (kick * amp * 0.012 * h) * kt * np.sin(ys / h * math.tau * 5.2 + t * 16.0)
    dx = np.rint(dx_bottom + dx_top).astype(np.int32)
    return _row_shift(im, dx)


def _paste_fade(base: Image.Image, img: Image.Image, x: int, y: int, alpha: float):
    if alpha >= 0.999:
        base.paste(img, (int(x), int(y)), img)
    else:
        mask = img.getchannel("A").point([int(v * alpha) for v in range(256)])
        base.paste(img, (int(x), int(y)), mask)


def draw_person(base: Image.Image, store, style: str = "full", cx: float = 640, cy: float = 380,
                height: float = 560, t: float = 0.0, kick: float = 0.0, rot: float = 0.0,
                alpha: float = 1.0, wave: float = 1.0, aura: bool = True,
                aura_alpha: float = 0.85, bob: float = 0.0, amp: float = 1.0,
                flip: bool = False, eye_glow: float = 0.0, ears: bool = True,
                is_close: bool = False) -> dict:
    """Draw the character centred at (cx, cy).  Returns the bounding box."""
    h = max(8, int(round(height)))
    src = store.char[style]
    w = max(4, int(round(src.width * h / src.height)))
    im = store.char_resized(style, h, flip)
    if wave > 0:
        im = warped(im, t, kick, amp=amp * wave, ears=ears)
    if abs(rot) > 0.02:
        im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
    cy2 = cy + bob
    if aura:
        au = store.aura_resized(h)
        if abs(rot) > 0.02:
            au = au.rotate(rot, resample=Image.BICUBIC, expand=True)
        _paste_fade(base, au, int(round(cx - au.width / 2)), int(round(cy2 - au.height / 2)),
                    aura_alpha * alpha * 0.9)
    _paste_fade(base, im, int(round(cx - im.width / 2)), int(round(cy2 - im.height / 2)), alpha)
    box = (cx - im.width / 2, cy2 - im.height / 2, cx + im.width / 2, cy2 + im.height / 2)
    if eye_glow > 0.01 and is_close:
        meta = store.meta
        ex1, ey, ex2, _ = meta["close_eyes"]
        for k, fx in enumerate((ex1, ex2)):
            gx = box[0] + fx * im.width
            gy = box[1] + ey * im.height
            col = EYE_COLORS[k]
            r = max(8, int(h * 0.030))
            g = store.glow(col, r, alpha=min(1.0, 0.35 + eye_glow * 0.55), power=1.6)
            _paste_fade(base, g, int(gx - r), int(gy - r), min(1.0, eye_glow))
            g2 = store.glow((255, 255, 255), max(4, r // 2), alpha=0.8, power=1.4)
            _paste_fade(base, g2, int(gx - g2.width / 2), int(gy - g2.height / 2), min(1.0, eye_glow))
    return {"box": box, "size": (im.width, im.height)}


def draw_constellation(base: Image.Image, store, cx: float, cy: float, height: float,
                       progress: float, t: float, alpha: float = 1.0,
                       line_alpha: float = 0.7, dots_only: bool = False) -> dict:
    """Star points sampled from the cut-out, connected pairwise, revealed top-down."""
    con = store.constellation
    pts = con["points"]
    edges = con["edges"]
    reveal = con["reveal"]
    h = float(height)
    w = h * 900.0 / 1612.0
    left = cx - w / 2
    top = cy - h / 2
    n_show = int(clamp(progress) * len(reveal))
    shown = set(reveal[:n_show])
    local = {}
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    if not dots_only:
        for a, b in edges:
            if a in shown and b in shown:
                x1 = left + pts[a][0] * w
                y1 = top + pts[a][1] * h
                x2 = left + pts[b][0] * w
                y2 = top + pts[b][1] * h
                mx = (pts[a][0] + pts[b][0]) * 0.5
                col = gradient_color([(0, config.COL["cyan"]), (0.5, config.COL["blue"]),
                                      (0.8, config.COL["purple"]), (1.0, config.COL["pink"])], mx)
                tw = 0.65 + 0.35 * math.sin(t * 2.3 + a * 0.7)
                d.line((x1, y1, x2, y2), fill=(*col, int(115 * alpha * line_alpha * tw)), width=1)
                if a % 9 == 0:
                    d.line((x1, y1, x2, y2), fill=(*col, int(35 * alpha)), width=3)
    glows = []
    for rank, i in enumerate(reveal[:n_show]):
        x = left + pts[i][0] * w
        y = top + pts[i][1] * h
        frac = pts[i][1]
        col = gradient_color([(0, (235, 248, 255)), (0.45, config.COL["cyan"]),
                              (0.75, config.COL["purple"]), (1.0, config.COL["pink"])], frac)
        tw = 0.55 + 0.45 * math.sin(t * 3.1 + i * 1.37)
        local[i] = (x, y, col)
        r = 0.9 + 1.5 * tw
        d.ellipse((x - r, y - r, x + r, y + r), fill=(*col, int(235 * alpha)))
        if i % 13 == 0:
            glows.append((x, y, col, 7 + (i % 5)))
    base.paste(ov, (0, 0), ov)
    for x, y, col, r in glows:
        g = store.glow(col, int(r * 2.4), alpha=0.55 * alpha, power=1.7)
        _paste_fade(base, g, int(x - g.width / 2), int(y - g.height / 2), float(alpha))
    return {"box": (left, top, left + w, top + h), "shown": n_show}


def star4(d: ImageDraw.ImageDraw, cx: float, cy: float, r: float, fill, thin: float = 0.28):
    d.polygon([(cx, cy - r), (cx + r * thin, cy - r * thin), (cx + r, cy),
               (cx + r * thin, cy + r * thin), (cx, cy + r),
               (cx - r * thin, cy + r * thin), (cx - r, cy),
               (cx - r * thin, cy - r * thin)], fill=fill)


def draw_person_orbit(base: Image.Image, store, cx: float, cy: float, radius: float,
                      t: float, color=None, tilt: float = 0.32, alpha: float = 0.6,
                      width: int = 1, start: float = 0.0):
    """A perspective orbit ring around the character (drawn on a layer)."""
    color = color or config.COL["cyan"]
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    rx, ry = radius, radius * tilt
    d.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), outline=(*color, int(110 * alpha)), width=width)
    # bright moving arcs
    for k in range(3):
        a0 = (t * 40 + k * 120 + start) % 360
        d.arc((cx - rx, cy - ry, cx + rx, cy + ry), a0, a0 + 55,
              fill=(*mix(color, (255, 255, 255), 0.35), int(220 * alpha)), width=width + 1)
    base.paste(ov, (0, 0), ov)
