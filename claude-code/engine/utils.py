"""Small drawing / easing helpers shared by the Marginalia engine."""
from __future__ import annotations

import math
import random
from functools import lru_cache

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from . import config as C

# ----------------------------------------------------------------------------
# Fonts
# ----------------------------------------------------------------------------

@lru_cache(maxsize=256)
def font(path: str, size: int, index: int = 0) -> ImageFont.FreeTypeFont:
    try:
        return ImageFont.truetype(path, size, index=index)
    except Exception:
        return ImageFont.truetype(C.F_SERIF_B, size)


def serif(size, bold=True):
    return font(C.F_SERIF_B if bold else C.F_SERIF, int(size))


def label(size=16):
    return font(C.F_LABEL, int(size))


def mono(size=16, bold=False):
    return font(C.F_MONO_B if bold else C.F_MONO, int(size))


def cjk(size=22, bold=False, sans=False):
    if sans:
        return font(C.F_CJK_SANS, int(size), 2)
    return font(C.F_CJK_B if bold else C.F_CJK, int(size), 2)


# ----------------------------------------------------------------------------
# Math / easing
# ----------------------------------------------------------------------------

def clamp(x, a=0.0, b=1.0):
    return a if x < a else b if x > b else x


def _has_cjk(s):
    return any("\u3400" <= ch <= "\u9fff" for ch in str(s))


def smooth(x, a=0.0, b=1.0):
    if b == a:
        return 0.0 if x < a else 1.0
    p = clamp((x - a) / (b - a))
    return p * p * (3 - 2 * p)


def ease_out(p):
    p = clamp(p)
    return 1 - (1 - p) ** 3


def ease_in(p):
    p = clamp(p)
    return p ** 3


def pulse(t, start, dur):
    """0 -> 1 -> 0 pulse beginning at start."""
    p = (t - start) / dur
    if p <= 0 or p >= 1:
        return 0.0
    return math.sin(math.pi * p)


def decay(t, start, tau):
    if t < start:
        return 0.0
    return math.exp(-(t - start) / tau)


def mix(c1, c2, p):
    p = clamp(p)
    return tuple(int(round(c1[i] + (c2[i] - c1[i]) * p)) for i in range(3))


def mix4(c1, c2, p):
    p = clamp(p)
    return tuple(int(round(c1[i] + (c2[i] - c1[i]) * p)) for i in range(len(c1)))


def wobble(t, speed=0.4, phase=0.0, amp=1.0):
    return amp * math.sin(2 * math.pi * speed * t + phase)


# ----------------------------------------------------------------------------
# Text
# ----------------------------------------------------------------------------

def text(draw, xy, s, fnt, fill, anchor="la", stroke_width=0, stroke_fill=None):
    draw.text(xy, s, font=fnt, fill=fill, anchor=anchor,
              stroke_width=stroke_width, stroke_fill=stroke_fill)


def text_w(s, fnt, stroke=0):
    return fnt.getlength(s) + 2 * stroke


def fit_font(s, path, max_size, min_size, max_width, index=0):
    size = max_size
    while size > min_size:
        f = font(path, size, index)
        if f.getlength(s) <= max_width:
            return f
        size -= 2
    return font(path, max(min_size, 10), index)


def wrap_text(s, fnt, max_width):
    """Greedy word wrap; returns list of strings."""
    words = s.split(" ")
    lines, cur = [], ""
    for w in words:
        trial = w if not cur else cur + " " + w
        if fnt.getlength(trial) <= max_width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def rotated_text_size(s, fnt):
    return fnt.getbbox(s)


def paste_rotated_text(base, xy, s, fnt, fill, angle=0, anchor="mm", alpha=1.0):
    """Draw text rotated around xy onto an RGB base.  Used for marginalia."""
    bbox = fnt.getbbox(s)
    tw, th = bbox[2] - bbox[0] + 12, bbox[3] - bbox[1] + 12
    tmp = Image.new("RGBA", (max(1, tw), max(1, th)), (0, 0, 0, 0))
    d = ImageDraw.Draw(tmp)
    d.text((tw / 2, th / 2), s, font=fnt, fill=fill + (int(255 * alpha),), anchor="mm")
    if angle:
        tmp = tmp.rotate(angle, expand=True, resample=Image.BICUBIC)
    base.paste(tmp, (int(xy[0] - tmp.width / 2), int(xy[1] - tmp.height / 2)), tmp)


# ----------------------------------------------------------------------------
# Alpha compositing helpers
# ----------------------------------------------------------------------------

def paste_rgba(base, im, xy, opacity=1.0, angle=0.0, resample=Image.BICUBIC, anchor="tl"):
    if im is None:
        return
    if opacity <= 0.003:
        return
    if angle:
        im = im.rotate(angle, expand=True, resample=resample)
    if anchor == "mm":
        px = int(xy[0] - im.width / 2)
        py = int(xy[1] - im.height / 2)
    elif anchor == "mb":
        px = int(xy[0] - im.width / 2)
        py = int(xy[1] - im.height)
    else:
        px = int(xy[0])
        py = int(xy[1])
    if opacity < 0.997:
        im = im.copy()
        a = im.getchannel("A").point(lambda v, o=opacity: int(v * o))
        im.putalpha(a)
    base.paste(im, (px, py), im)


def overlay(base, size, xy, draw_fn, opacity=1.0):
    tmp = Image.new("RGBA", size, (0, 0, 0, 0))
    d = ImageDraw.Draw(tmp)
    draw_fn(d)
    paste_rgba(base, tmp, xy, opacity)
    return tmp


def translucent_shape(base, kind, box, color, alpha, **kw):
    x0, y0, x1, y1 = [int(v) for v in box]
    w, h = max(1, x1 - x0), max(1, y1 - y0)
    tmp = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(tmp)
    col = color + (int(alpha * 255),)
    if kind == "ellipse":
        d.ellipse((0, 0, w - 1, h - 1), fill=col, outline=kw.get("outline"))
    elif kind == "rect":
        d.rectangle((0, 0, w - 1, h - 1), fill=col)
    base.paste(tmp, (x0, y0), tmp)


def draw_shadow_ellipse(base, cx, cy, rx, ry, alpha=0.18, color=C.INK):
    tmp = Image.new("RGBA", (int(rx * 2 + 4), int(ry * 2 + 4)), (0, 0, 0, 0))
    d = ImageDraw.Draw(tmp)
    d.ellipse((2, 2, rx * 2, ry * 2), fill=color + (int(alpha * 255),))
    tmp = tmp.filter(ImageFilter.GaussianBlur(max(2, int(ry * 0.35))))
    base.paste(tmp, (int(cx - rx), int(cy - ry)), tmp)


# ----------------------------------------------------------------------------
# Shapes
# ----------------------------------------------------------------------------

def arrow(draw, x1, y1, x2, y2, color, width=2, head=9):
    draw.line((x1, y1, x2, y2), fill=color, width=width)
    ang = math.atan2(y2 - y1, x2 - x1)
    for da in (2.5, -2.5):
        draw.line((x2, y2, x2 - head * math.cos(ang + da), y2 - head * math.sin(ang + da)),
                  fill=color, width=width)


def dashed_line(draw, x1, y1, x2, y2, color, width=2, dash=8, gap=6):
    n = int(math.hypot(x2 - x1, y2 - y1) / (dash + gap)) + 1
    for i in range(n):
        a = i / max(1, n)
        b = min(1.0, a + dash / max(1, math.hypot(x2 - x1, y2 - y1)))
        draw.line((x1 + (x2 - x1) * a, y1 + (y2 - y1) * a,
                   x1 + (x2 - x1) * b, y1 + (y2 - y1) * b), fill=color, width=width)


def star(draw, cx, cy, r, color, points=4, inner=0.38, rot=0.0):
    pts = []
    for i in range(points * 2):
        a = math.pi * i / points + rot - math.pi / 2
        rr = r if i % 2 == 0 else r * inner
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    draw.polygon(pts, fill=color)


@lru_cache(maxsize=512)
def daisy(radius, color, rotation_q=0, petals=12, center=C.ORANGE_D):
    """A simple screen-printed daisy (returns RGBA).  Rotation quantised to 5 deg."""
    r = int(radius)
    S = r * 2 + 6
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    rot = math.radians(rotation_q * 5)
    for i in range(petals):
        a = rot + 2 * math.pi * i / petals
        px = S / 2 + math.cos(a) * r * 0.58
        py = S / 2 + math.sin(a) * r * 0.58
        # petal as a rotated ellipse approximated by a polygon
        pts = []
        for k in range(12):
            th = 2 * math.pi * k / 12
            ex = (r * 0.40) * math.cos(th)
            ey = (r * 0.20) * math.sin(th)
            pts.append((px + ex * math.cos(a) - ey * math.sin(a),
                        py + ex * math.sin(a) + ey * math.cos(a)))
        d.polygon(pts, fill=color + (255,))
    d.ellipse((S / 2 - r * 0.24, S / 2 - r * 0.24, S / 2 + r * 0.24, S / 2 + r * 0.24),
              fill=center + (255,))
    return im


def petal_shape(base, cx, cy, size, angle, color, alpha=1.0):
    tmp = Image.new("RGBA", (int(size * 2.4), int(size * 2.4)), (0, 0, 0, 0))
    d = ImageDraw.Draw(tmp)
    w, h = size * 2, size * 2
    # teardrop petal
    pts = []
    for k in range(20):
        th = 2 * math.pi * k / 20
        ex = math.cos(th) * w * 0.5
        ey = math.sin(th) * h * 0.24
        px = size * 1.2 + ex
        py = size * 1.2 + ey
        pts.append((px, py))
    d.polygon(pts, fill=color + (int(255 * alpha),))
    tmp = tmp.rotate(angle, expand=False, resample=Image.BICUBIC)
    base.paste(tmp, (int(cx - tmp.width / 2), int(cy - tmp.height / 2)), tmp)


def stamp(text_s, w, h, color=C.ORANGE, ink=C.ORANGE, angle_q=0, sub=None, big=None):
    """Cache a rubber stamp; angle quantised to 3 degrees."""
    return _stamp_cached(text_s, w, h, color, ink, angle_q, sub, big)


@lru_cache(maxsize=256)
def _stamp_cached(text_s, w, h, color, ink, angle_q, sub, big):
    im = Image.new("RGBA", (w + 24, h + 24), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((10, 10, w + 14, h + 14), radius=8, outline=ink + (235,), width=5)
    d.rounded_rectangle((19, 19, w + 5, h + 5), radius=4, outline=ink + (180,), width=2)
    if _has_cjk(text_s):
        size = big or min(56, h - 20)
        fnt = cjk(size, True)
        while fnt.getlength(text_s) > w - 40 and size > 12:
            size -= 2
            fnt = cjk(size, True)
    else:
        fnt = fit_font(text_s, C.F_SERIF_B, big or min(56, h - 20), 14, w - 40)
    d.text((w / 2 + 12, h / 2 + 12 + (-8 if sub else 0)), text_s, font=fnt,
           fill=ink + (238,), anchor="mm")
    if sub:
        sf = cjk(max(10, int(h * 0.13))) if _has_cjk(sub) else label(max(10, int(h * 0.13)))
        d.text((w / 2 + 12, h / 2 + 30), sub, font=sf,
               fill=ink + (200,), anchor="mm")
    return im.rotate(angle_q * 3, expand=True, resample=Image.BICUBIC)


def stamp_paste(base, text_s, cx, cy, w, h, angle=0, color=C.ORANGE, ink=None, sub=None,
                opacity=1.0, big=None):
    ink = ink or C.ORANGE_D
    im = stamp(text_s, w, h, color, ink, int(round(angle / 3)), sub, big)
    paste_rgba(base, im, (cx, cy), opacity, anchor="mm")


# ----------------------------------------------------------------------------
# Halftone screens and textures
# ----------------------------------------------------------------------------

@lru_cache(maxsize=64)
def halftone(w, h, color, step=6, radius=2.2, alpha=0.35, offset=0):
    """A halftone dot screen (RGBA) for overlays."""
    tile = int(step)
    yy, xx = np.mgrid[0:tile, 0:tile]
    o = offset % tile
    mask = (((xx - o) - tile / 2) ** 2 + ((yy - o) - tile / 2) ** 2) <= radius ** 2
    a = np.where(mask, int(alpha * 255), 0).astype(np.uint8)
    t = np.zeros((h, w, 4), dtype=np.uint8)
    t[:, :, 0], t[:, :, 1], t[:, :, 2] = color
    reps_y, reps_x = h // tile + 1, w // tile + 1
    t[:, :, 3] = np.tile(a, (reps_y, reps_x))[:h, :w]
    return Image.fromarray(t, "RGBA")


@lru_cache(maxsize=32)
def grain_overlay(seed=0, strength=16):
    rng = np.random.default_rng(seed)
    n = rng.normal(0, strength, (C.H, C.W)).astype(np.int16)
    alpha = np.abs(n).clip(0, 255).astype(np.uint8)
    rgb = np.where(n[..., None] > 0, 255, 0).astype(np.uint8)
    arr = np.zeros((C.H, C.W, 4), dtype=np.uint8)
    arr[:, :, :3] = rgb
    arr[:, :, 3] = alpha
    return Image.fromarray(arr, "RGBA")


@lru_cache(maxsize=64)
def shadow_panel(w, h, radius=10, blur=9, alpha=0.35):
    pad = blur * 2 + 4
    im = Image.new("RGBA", (w + pad * 2, h + pad * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((pad, pad, pad + w, pad + h), radius=radius,
                        fill=(0, 0, 0, int(alpha * 255)))
    return im.filter(ImageFilter.GaussianBlur(blur)), pad


def panel_rect(base, box, fill, radius=10, outline=None, width=2, alpha=1.0):
    x0, y0, x1, y1 = [int(v) for v in box]
    w, h = max(1, x1 - x0), max(1, y1 - y0)
    tmp = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(tmp)
    f = fill + (int(alpha * 255),) if len(fill) == 3 else fill
    if radius:
        d.rounded_rectangle((0, 0, w - 1, h - 1), radius=radius, fill=f,
                            outline=outline, width=width)
    else:
        d.rectangle((0, 0, w - 1, h - 1), fill=f, outline=outline, width=width)
    base.paste(tmp, (x0, y0), tmp)


# ----------------------------------------------------------------------------
# Misc
# ----------------------------------------------------------------------------

def seeded(t, salt=0):
    return random.Random(int(t * 977) * 31 + salt * 131)


def bar_code(draw, x, y, w, h, color, seed=1):
    rng = random.Random(seed)
    cx = x
    while cx < x + w:
        bw = rng.choice([1, 1, 2, 3])
        if cx + bw > x + w:
            break
        if rng.random() < 0.58:
            draw.rectangle((cx, y, cx + bw, y + h), fill=color)
        cx += bw + rng.choice([1, 2])
