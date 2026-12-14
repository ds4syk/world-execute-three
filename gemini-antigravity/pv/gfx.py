"""Reusable vector/graphics helpers: geometry, heart, eye, cracks, fireworks."""
from __future__ import annotations

import math
from functools import lru_cache

import numpy as np
from PIL import Image, ImageDraw

from . import config, uikit
from .fonts import get_font
from .util import TAU, clamp, ease_out, gradient_color, hash01, mix

W, H = config.W, config.H
C = config.COL
GRAD = [(0.0, C["cyan"]), (0.35, C["blue"]), (0.58, C["purple"]), (0.82, C["pink"]), (1.0, C["amber"])]
GRAD2 = [(0.0, C["cyan"]), (0.5, C["purple"]), (1.0, C["pink"])]
STAR_COLS = [(236, 242, 255), (168, 200, 255), (255, 198, 238), (255, 234, 204)]


def paste_fade(base, tile, x, y, fade=1.0):
    uikit.paste_fade(base, tile, x, y, fade)


def blackout(base, alpha):
    if alpha <= 0.002:
        return
    ov = Image.new("RGBA", (W, H), (0, 0, 0, int(clamp(alpha) * 255)))
    base.paste(ov, (0, 0), ov)


def white_flash(base, alpha, color=(255, 255, 255)):
    if alpha <= 0.002:
        return
    ov = Image.new("RGBA", (W, H), (*color, int(clamp(alpha) * 255)))
    base.paste(ov, (0, 0), ov)


def tracked_gradient(base, text, font, cx, y, stops=GRAD, tracking=2.0, alpha=1.0,
                     shadow=True, glow=0.0):
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    total = sum(font.getlength(ch) for ch in text) + tracking * max(0, len(text) - 1)
    x = cx - total / 2.0
    for ch in text:
        adv = font.getlength(ch)
        frac = (x + adv / 2 - (cx - total / 2)) / max(1.0, total)
        col = gradient_color(stops, frac)
        if glow > 0:
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                d.text((x + dx, y + dy), ch, font=font, fill=(*col, int(80 * alpha * glow)), anchor="lm")
        if shadow:
            d.text((x + 2, y + 3), ch, font=font, fill=(0, 0, 0, int(150 * alpha)), anchor="lm")
        d.text((x, y), ch, font=font, fill=(*col, int(255 * alpha)), anchor="lm")
        x += adv + tracking
    base.paste(ov, (0, 0), ov)
    return total


# --- 4-D tesseract / cube ---------------------------------------------------
_VERTS4 = np.array([[x, y, z, w] for x in (-1, 1) for y in (-1, 1) for z in (-1, 1) for w in (-1, 1)],
                   dtype=np.float64)
_EDGES4 = []
for i in range(16):
    for j in range(i + 1, 16):
        if bin(i ^ j).count("1") == 1:
            _EDGES4.append((i, j))


def _rot(v, i, j, a):
    c, s = math.cos(a), math.sin(a)
    vi = v[:, i].copy()
    vj = v[:, j].copy()
    v[:, i] = vi * c - vj * s
    v[:, j] = vi * s + vj * c


def draw_tesseract(base, cx, cy, size, t, alpha=1.0, spin=1.0, tint=None):
    v = _VERTS4.copy()
    _rot(v, 0, 3, t * 0.33 * spin)
    _rot(v, 1, 3, t * 0.27 * spin)
    _rot(v, 0, 2, t * 0.21 * spin)
    _rot(v, 1, 2, t * 0.15 * spin)
    k = 1.75 / (2.9 - v[:, 3])
    p = v[:, :3] * k[:, None]
    _rot(p, 0, 1, 0.35 + 0.2 * math.sin(t * 0.3))
    _rot(p, 1, 2, 0.5 * math.sin(t * 0.22))
    persp = 2.7 / (3.1 - p[:, 2])
    xs = cx + p[:, 0] * persp * size
    ys = cy + p[:, 1] * persp * size
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    for i, j in _EDGES4:
        z = (v[i, 3] + v[j, 3]) * 0.5
        frac = 0.5 + 0.5 * max(-1.0, min(1.0, z))
        col = gradient_color(GRAD, frac)
        if tint is not None:
            col = mix(col, tint, 0.45)
        a = clamp(0.25 + 0.75 * (persp[i] + persp[j]) * 0.37) * alpha
        d.line((xs[i], ys[i], xs[j], ys[j]), fill=(*col, int(210 * a)), width=2 if z > 0.2 else 1)
        if z > 0.3:
            d.line((xs[i], ys[i], xs[j], ys[j]), fill=(*col, int(50 * a)), width=5)
    for i in range(16):
        a = clamp(0.3 + 0.7 * persp[i] * 0.37) * alpha
        if v[i, 3] > -0.2:
            d.ellipse((xs[i] - 2, ys[i] - 2, xs[i] + 2, ys[i] + 2),
                      fill=(245, 250, 255, int(230 * a)))
    base.paste(ov, (0, 0), ov)


_VERTS3 = np.array([[x, y, z] for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)], dtype=np.float64)
_EDGES3 = [(i, j) for i in range(8) for j in range(i + 1, 8) if bin(i ^ j).count("1") == 1]


def draw_cube(base, cx, cy, size, t, alpha=1.0, tint=None, fill=False):
    p = _VERTS3.copy()
    _rot(p, 0, 1, t * 0.5)
    _rot(p, 1, 2, 0.35 + 0.25 * math.sin(t * 0.4))
    _rot(p, 0, 2, 0.2 * math.sin(t * 0.3))
    persp = 2.8 / (3.4 - p[:, 2])
    xs = cx + p[:, 0] * persp * size
    ys = cy + p[:, 1] * persp * size
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    # back/front faces, shade by depth
    faces = [(0, 2, 6, 4), (1, 3, 7, 5), (0, 1, 5, 4), (2, 3, 7, 6), (0, 1, 3, 2), (4, 5, 7, 6)]
    if fill:
        for f in faces:
            z = sum(p[k, 2] for k in f) / 4
            col = gradient_color(GRAD, 0.5 + 0.4 * z)
            if tint is not None:
                col = mix(col, tint, 0.4)
            d.polygon([(xs[k], ys[k]) for k in f], fill=(*col, int(24 * alpha * (0.6 + 0.4 * z))))
    for i, j in _EDGES3:
        z = (p[i, 2] + p[j, 2]) * 0.5
        col = gradient_color(GRAD, 0.5 + 0.45 * z)
        if tint is not None:
            col = mix(col, tint, 0.4)
        a = clamp(0.35 + 0.65 * (persp[i] + persp[j]) * 0.36) * alpha
        d.line((xs[i], ys[i], xs[j], ys[j]), fill=(*col, int(215 * a)), width=2)
    for i in range(8):
        if p[i, 2] > -0.4:
            d.ellipse((xs[i] - 2.2, ys[i] - 2.2, xs[i] + 2.2, ys[i] + 2.2),
                      fill=(245, 250, 255, int(220 * alpha)))
    base.paste(ov, (0, 0), ov)


def draw_sine(base, cx, cy, width, amp, t, alpha=1.0, k=2.2, color=None, particles=True,
              tangents=False):
    color = color or C["cyan"]
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    x0, x1 = cx - width / 2, cx + width / 2
    pts = []
    for i in range(121):
        x = x0 + (x1 - x0) * i / 120
        y = cy + amp * math.sin(k * (x - x0) / 90.0 + t * 2.2)
        pts.append((x, y))
    d.line(pts, fill=(*color, int(120 * alpha)), width=5)
    d.line(pts, fill=(*mix(color, (255, 255, 255), 0.55), int(235 * alpha)), width=2)
    if particles:
        for i in range(18):
            q = ((i / 18.0 + t * 0.12) % 1.0)
            x = x0 + (x1 - x0) * q
            y = cy + amp * math.sin(k * (x - x0) / 90.0 + t * 2.2)
            col = gradient_color(GRAD2, q)
            d.ellipse((x - 2.4, y - 2.4, x + 2.4, y + 2.4), fill=(*col, int(240 * alpha)))
    if tangents:
        for i in range(3):
            q = (i + 0.5) / 3.0
            x = x0 + (x1 - x0) * q
            phase = k * (x - x0) / 90.0 + t * 2.2
            y = cy + amp * math.sin(phase)
            slope = amp * k / 90.0 * math.cos(phase)
            dx = 46
            d.line((x - dx, y - slope * dx, x + dx, y + slope * dx),
                   fill=(*C["pink"], int(200 * alpha)), width=2)
            d.ellipse((x - 4, y - 4, x + 4, y + 4), fill=(255, 255, 255, int(240 * alpha)))
            d.text((x + dx + 4, y + slope * dx), "tangent", font=get_font("mono", 9),
                   fill=(*C["pink"], int(210 * alpha)), anchor="lm")
    base.paste(ov, (0, 0), ov)


def draw_lemniscate(base, cx, cy, a, b, t, alpha=1.0, color=None):
    color = color or C["cyan"]
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    pts = []
    for i in range(201):
        u = i / 200 * TAU
        den = 1 + math.sin(u) ** 2
        x = cx + a * math.cos(u) / den
        y = cy + b * math.sin(u) * math.cos(u) / den
        pts.append((x, y))
    d.line(pts, fill=(*color, int(110 * alpha)), width=6)
    d.line(pts, fill=(*mix(color, (255, 255, 255), 0.5), int(225 * alpha)), width=2)
    for k in range(3):
        col = gradient_color(GRAD2, k / 2)
        u = t * (1.1 + 0.2 * k) + k * 2.1
        den = 1 + math.sin(u) ** 2
        x = cx + a * math.cos(u) / den
        y = cy + b * math.sin(u) * math.cos(u) / den
        d.ellipse((x - 5, y - 5, x + 5, y + 5), fill=(*col, int(250 * alpha)))
        d.ellipse((x - 10, y - 10, x + 10, y + 10), outline=(*col, int(70 * alpha)), width=1)
    base.paste(ov, (0, 0), ov)


def draw_horizon(base, store, cx, cy, r, t, alpha=1.0, color=None):
    color = color or C["amber"]
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(3, 5, 12, int(150 * alpha)))
    d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=(*color, int(190 * alpha)), width=2)
    d.ellipse((cx - r * 0.93, cy - r * 0.93, cx + r * 0.93, cy + r * 0.93),
              outline=(*mix(color, (255, 255, 255), 0.5), int(70 * alpha)), width=1)
    for i in range(4):
        rr = r * (1.06 + i * 0.12)
        d.arc((cx - rr, cy - rr, cx + rr, cy + rr), (t * 35 + i * 80) % 360,
              (t * 35 + i * 80 + 30) % 360, fill=(*color, int(150 * alpha)), width=2)
    for k in range(30):
        ang = k * 0.83 + t * 0.2
        rr = r * (0.25 + 0.6 * hash01(k, 2.4))
        x = cx + math.cos(ang) * rr
        y = cy + math.sin(ang) * rr
        d.ellipse((x - 1.5, y - 1.5, x + 1.5, y + 1.5), fill=(255, 240, 210, int(200 * alpha)))
    base.paste(ov, (0, 0), ov)
    g = store.glow(color, int(r * 1.5), 1.0, 2.0)
    paste_fade(base, g, cx - g.width / 2, cy - g.height / 2, 0.22 * alpha)


def draw_swirl(base, cx, cy, rmax, t, alpha=1.0, arms=5, turns=1.4):
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    for arm in range(arms):
        base_a = arm * TAU / arms + t * 0.5
        for j in range(70):
            q = j / 69.0
            r = 18 + rmax * q ** 1.25
            ang = base_a + q * TAU * turns
            x = cx + math.cos(ang) * r
            y = cy + math.sin(ang) * r * 0.72
            col = gradient_color(GRAD, q)
            tw = 0.4 + 0.6 * abs(math.sin(t * 2.2 - j * 0.2 + arm))
            rr = 1.0 + 4.0 * q
            d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=(*col, int(clamp(alpha * (150 - 80 * q) * tw))))
    base.paste(ov, (0, 0), ov)


def draw_firework(base, cx, cy, radius, local, t, color_a=None, color_b=None, n=20, alpha=1.0):
    """One burst. local in [0,1] (0 = just fired)."""
    color_a = color_a or C["cyan"]
    color_b = color_b or C["pink"]
    if local < 0 or local > 1:
        return
    ease = ease_out(local)
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    fade = (1 - local) ** 1.4 * alpha
    r = radius * (0.15 + 0.85 * ease)
    for i in range(n):
        ang = i * TAU / n + hash01(i, 0.3) * 0.25
        col = mix(color_a, color_b, hash01(i, 1.1))
        r0 = r * (0.55 + 0.15 * hash01(i, 2.0))
        r1 = r
        d.line((cx + math.cos(ang) * r0, cy + math.sin(ang) * r0,
                cx + math.cos(ang) * r1, cy + math.sin(ang) * r1),
               fill=(*col, int(220 * fade)), width=2)
        d.ellipse((cx + math.cos(ang) * r1 - 2, cy + math.sin(ang) * r1 - 2,
                   cx + math.cos(ang) * r1 + 2, cy + math.sin(ang) * r1 + 2),
                  fill=(255, 255, 255, int(230 * fade)))
    d.ellipse((cx - 6, cy - 6, cx + 6, cy + 6), fill=(255, 255, 255, int(200 * fade)))
    base.paste(ov, (0, 0), ov)
    g = base  # noqa


HEART_PTS = []
for _i in range(121):
    _u = _i / 120 * TAU
    _x = 16 * math.sin(_u) ** 3
    _y = -(13 * math.cos(_u) - 5 * math.cos(2 * _u) - 2 * math.cos(3 * _u) - math.cos(4 * _u))
    HEART_PTS.append((_x / 16.0, _y / 16.0))


def draw_heart(base, cx, cy, size, t, alpha=1.0, color_a=None, color_b=None, width=3,
               particles=True):
    color_a = color_a or C["pink"]
    color_b = color_b or C["amber"]
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    pts = [(cx + x * size, cy + y * size) for x, y in HEART_PTS]
    d.line(pts + [pts[0]], fill=(*color_a, int(80 * alpha)), width=width * 3)
    for i in range(len(pts) - 1):
        col = gradient_color([(0, color_a), (0.5, C["purple"]), (1, color_b)], i / len(pts))
        d.line((*pts[i], *pts[i + 1]), fill=(*col, int(235 * alpha)), width=width)
    if particles:
        for k in range(26):
            q = (k / 26.0 + t * 0.04) % 1.0
            idx = int(q * (len(pts) - 1))
            x, y = pts[idx]
            col = gradient_color([(0, color_a), (0.5, C["purple"]), (1, color_b)], q)
            rr = 1.2 + 1.8 * abs(math.sin(t * 2 + k))
            d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=(*col, int(220 * alpha)))
    base.paste(ov, (0, 0), ov)


def draw_eye(base, store, cx, cy, w, h, t, alpha=1.0, color=None):
    color = color or C["amber"]
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    # almond lids (two arcs)
    d.arc((cx - w / 2, cy - h * 0.75, cx + w / 2, cy + h * 0.75), 200, 340,
          fill=(*color, int(200 * alpha)), width=3)
    d.arc((cx - w / 2, cy - h * 0.75, cx + w / 2, cy + h * 0.75), 20, 160,
          fill=(*color, int(200 * alpha)), width=3)
    d.ellipse((cx - h * 0.42, cy - h * 0.42, cx + h * 0.42, cy + h * 0.42),
              fill=(10, 14, 30, int(160 * alpha)), outline=(*color, int(220 * alpha)), width=2)
    for rr, a in ((0.34, 170), (0.26, 120), (0.18, 90)):
        d.ellipse((cx - h * rr, cy - h * rr, cx + h * rr, cy + h * rr),
                  outline=(*mix(color, (255, 255, 255), 0.4), int(a * alpha)), width=2)
    d.ellipse((cx - h * 0.10, cy - h * 0.10, cx + h * 0.10, cy + h * 0.10),
              fill=(*mix(color, (255, 255, 255), 0.6), int(230 * alpha)))
    for k in range(24):
        ang = k * TAU / 24 + t * 0.1
        r0 = h * 0.55
        r1 = h * (0.72 + 0.1 * math.sin(t * 2 + k))
        d.line((cx + math.cos(ang) * r0, cy + math.sin(ang) * r0 * 0.75,
                cx + math.cos(ang) * r1, cy + math.sin(ang) * r1 * 0.75),
               fill=(*color, int(70 * alpha)), width=2)
    base.paste(ov, (0, 0), ov)
    g = store.glow(color, int(h * 0.9), 1.0, 1.9)
    paste_fade(base, g, cx - g.width / 2, cy - g.height / 2, 0.35 * alpha)


def _make_cracks():
    rng = np.random.default_rng(4242)
    paths = []
    for i in range(18):
        ang = i / 18 * TAU + rng.normal(0, 0.16)
        x = y = 0.0
        pts = [(0.0, 0.0)]
        for seg in range(6):
            ang += rng.normal(0, 0.28)
            step = 34 + rng.uniform(0, 40)
            x += math.cos(ang) * step
            y += math.sin(ang) * step
            pts.append((x, y))
            if rng.random() < 0.4:
                bx, by = x, y
                ba = ang + rng.choice((-1, 1)) * rng.uniform(0.5, 1.0)
                bp = [(bx, by)]
                for _ in range(3):
                    ba += rng.normal(0, 0.3)
                    bx += math.cos(ba) * (26 + rng.uniform(0, 22))
                    by += math.sin(ba) * (26 + rng.uniform(0, 22))
                    bp.append((bx, by))
                paths.append((bp, 1))
        paths.append((pts, 0))
    return paths


CRACKS = _make_cracks()


def draw_cracks(base, cx, cy, frac, alpha, color=(255, 235, 235)):
    if alpha <= 0.01:
        return
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    for pts, level in CRACKS:
        n = max(1, int(len(pts) * clamp(frac * 1.5)))
        seg = pts[:n]
        if len(seg) < 2:
            continue
        d.line([(cx + x, cy + y) for x, y in seg], fill=(*color, int(alpha * (170 - 60 * level))),
               width=2 if level == 0 else 1)
        d.line([(cx + x, cy + y) for x, y in seg], fill=(*color, int(alpha * 40)), width=5)
    base.paste(ov, (0, 0), ov)


# --- artifact icons ---------------------------------------------------------
@lru_cache(maxsize=32)
def artifact_icon(kind: str, size: int = 72) -> Image.Image:
    s = 4
    n = size * s
    img = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    if kind == "eggplant":
        d.ellipse((n * 0.30, n * 0.20, n * 0.70, n * 0.92), fill=(86, 48, 160, 255))
        d.ellipse((n * 0.20, n * 0.42, n * 0.74, n * 0.94), fill=(126, 74, 212, 255))
        d.ellipse((n * 0.33, n * 0.38, n * 0.46, n * 0.84), fill=(176, 130, 240, 255))
        d.ellipse((n * 0.40, n * 0.50, n * 0.47, n * 0.70), fill=(226, 200, 255, 200))
        # calyx leaves
        for ang in (-0.9, -0.3, 0.3, 0.9):
            d.line((n * 0.5, n * 0.22, n * 0.5 + math.sin(ang) * n * 0.20, n * 0.22 - math.cos(ang) * n * 0.18),
                   fill=(96, 190, 120, 255), width=int(n * 0.07))
        d.line((n * 0.5, n * 0.08, n * 0.5, n * 0.24), fill=(80, 170, 100, 255), width=int(n * 0.06))
    elif kind == "tomato":
        d.ellipse((n * 0.14, n * 0.20, n * 0.86, n * 0.92), fill=(226, 60, 68, 255))
        d.ellipse((n * 0.22, n * 0.24, n * 0.68, n * 0.70), fill=(255, 100, 100, 255))
        d.ellipse((n * 0.28, n * 0.32, n * 0.50, n * 0.56), fill=(255, 180, 170, 200))
        d.line((n * 0.5, n * 0.10, n * 0.5, n * 0.28), fill=(74, 160, 96, 255), width=int(n * 0.07))
        for ang in range(5):
            a = -math.pi / 2 + (ang - 2) * 0.6
            d.line((n * 0.5, n * 0.28, n * 0.5 + math.cos(a) * n * 0.18, n * 0.28 + math.sin(a) * n * 0.18),
                   fill=(90, 190, 120, 255), width=int(n * 0.06))
    elif kind == "cat":
        # tabby cat head
        d.polygon([(n * 0.20, n * 0.42), (n * 0.30, n * 0.10), (n * 0.48, n * 0.30)], fill=(242, 158, 80, 255))
        d.polygon([(n * 0.80, n * 0.42), (n * 0.70, n * 0.10), (n * 0.52, n * 0.30)], fill=(242, 158, 80, 255))
        d.polygon([(n * 0.28, n * 0.36), (n * 0.33, n * 0.19), (n * 0.43, n * 0.30)], fill=(255, 170, 190, 255))
        d.polygon([(n * 0.72, n * 0.36), (n * 0.67, n * 0.19), (n * 0.57, n * 0.30)], fill=(255, 170, 190, 255))
        d.ellipse((n * 0.17, n * 0.26, n * 0.83, n * 0.92), fill=(250, 176, 96, 255))
        d.ellipse((n * 0.27, n * 0.36, n * 0.73, n * 0.94), fill=(255, 206, 140, 255))
        for yy in (0.45, 0.56):
            d.line((n * 0.22, n * yy, n * 0.38, n * (yy + 0.03)), fill=(196, 110, 44, 255), width=int(n * 0.045))
            d.line((n * 0.62, n * (yy + 0.03), n * 0.78, n * yy), fill=(196, 110, 44, 255), width=int(n * 0.045))
        for ex in (0.38, 0.62):
            d.ellipse((n * (ex - 0.08), n * 0.52, n * (ex + 0.08), n * 0.66), fill=(34, 255, 210, 255))
            d.ellipse((n * (ex - 0.025), n * 0.56, n * (ex + 0.025), n * 0.63), fill=(10, 20, 26, 255))
        d.polygon([(n * 0.46, n * 0.72), (n * 0.54, n * 0.72), (n * 0.5, n * 0.78)], fill=(255, 130, 150, 255))
        for wy in (0.70, 0.78):
            d.line((n * 0.34, n * wy, n * 0.08, n * (wy - 0.05)), fill=(255, 255, 255, 220), width=int(n * 0.025))
            d.line((n * 0.66, n * wy, n * 0.92, n * (wy - 0.05)), fill=(255, 255, 255, 220), width=int(n * 0.025))
    elif kind == "god":
        for k in range(18):
            a = k * TAU / 18
            d.line((n * 0.5 + math.cos(a) * n * 0.34, n * 0.5 + math.sin(a) * n * 0.34,
                    n * 0.5 + math.cos(a) * n * 0.49, n * 0.5 + math.sin(a) * n * 0.49),
                   fill=(255, 205, 120, 200), width=int(n * 0.035))
        d.ellipse((n * 0.18, n * 0.30, n * 0.82, n * 0.70), fill=(60, 40, 20, 220),
                  outline=(255, 220, 150, 255), width=int(n * 0.03))
        d.ellipse((n * 0.34, n * 0.32, n * 0.66, n * 0.68), fill=(255, 190, 80, 255))
        d.ellipse((n * 0.43, n * 0.36, n * 0.57, n * 0.64), fill=(50, 30, 20, 255))
        d.ellipse((n * 0.46, n * 0.42, n * 0.52, n * 0.52), fill=(255, 255, 255, 255))
    elif kind == "heart":
        pts = []
        for _i in range(81):
            _u = _i / 80 * TAU
            x = 16 * math.sin(_u) ** 3
            y = -(13 * math.cos(_u) - 5 * math.cos(2 * _u) - 2 * math.cos(3 * _u) - math.cos(4 * _u))
            pts.append((n * 0.5 + x * n * 0.026, n * 0.5 + y * n * 0.026))
        d.line(pts, fill=(255, 120, 210, 255), width=int(n * 0.09))
        d.ellipse((n * 0.30, n * 0.28, n * 0.52, n * 0.50), fill=(255, 210, 240, 150))
    elif kind == "star":
        uikit.star4(d, n * 0.5, n * 0.5, n * 0.42, (255, 225, 160, 255), 0.25)
    elif kind == "chat":
        d.rounded_rectangle((n * 0.12, n * 0.18, n * 0.88, n * 0.70), radius=n * 0.16,
                            fill=(80, 140, 255, 255))
        d.polygon([(n * 0.28, n * 0.68), (n * 0.30, n * 0.90), (n * 0.50, n * 0.68)], fill=(80, 140, 255, 255))
        for k in range(3):
            d.ellipse((n * (0.28 + k * 0.16), n * 0.42, n * (0.36 + k * 0.16), n * 0.50), fill=(240, 245, 255, 255))
    elif kind == "check":
        d.ellipse((n * 0.10, n * 0.10, n * 0.90, n * 0.90), fill=(20, 90, 70, 230),
                  outline=(96, 230, 170, 255), width=int(n * 0.04))
        d.line([(n * 0.28, n * 0.52), (n * 0.44, n * 0.70), (n * 0.74, n * 0.32)],
               fill=(200, 255, 230, 255), width=int(n * 0.09))
    return img.resize((size, size), Image.LANCZOS)
