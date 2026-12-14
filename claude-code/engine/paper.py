"""Paper, book chrome, page furniture and page-turn wipes."""
from __future__ import annotations

import math
import random
from functools import lru_cache

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from . import config as C
from . import utils as U

# ----------------------------------------------------------------------------
# Paper stock
# ----------------------------------------------------------------------------

@lru_cache(maxsize=32)
def paper_texture(seed=0, dark=False, plain=False):
    """Cream book paper with fibres, specks, fold and vignette (RGB, 1280x720)."""
    rng = np.random.default_rng(1000 + seed * 37)
    base = np.array(C.PAPER_D if dark else C.PAPER, dtype=np.float32)
    # large soft blotches
    small = rng.normal(0, 1, (int(C.H / 24), int(C.W / 24))).astype(np.float32)
    blot = np.asarray(Image.fromarray(((small - small.min()) * 30).astype(np.uint8))
                      .resize((C.W, C.H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(30)),
                      dtype=np.float32)
    blot = (blot - blot.mean()) * 0.22
    # fine grain
    grain = rng.normal(0, 4.2, (C.H, C.W)).astype(np.float32)
    # subtle vertical laid lines / fibres in the stock
    xs = np.arange(C.W, dtype=np.float32)
    laid = np.sin(xs * 0.47 + seed) * 1.1
    arr = base[None, None, :] + (grain + blot + laid[None, :])[..., None]
    # warm vignette and a slight top-to-bottom shade
    yy, xx = np.mgrid[0:C.H, 0:C.W].astype(np.float32)
    nx = (xx - C.W / 2) / (C.W / 2)
    ny = (yy - C.H / 2) / (C.H / 2)
    rad = np.sqrt(nx * nx * 0.80 + ny * ny)
    vig = 1.0 - 0.16 * np.clip(rad - 0.35, 0, 1) ** 1.5
    arr = arr * vig[..., None]
    # warm the shaded edges slightly
    arr[..., 2] -= 10 * np.clip(rad - 0.5, 0, 1)
    arr = np.clip(arr, 0, 255).astype(np.uint8)
    im = Image.fromarray(arr, "RGB")
    if plain:
        return im
    # fibres
    fib = Image.new("RGBA", (C.W, C.H), (0, 0, 0, 0))
    d = ImageDraw.Draw(fib)
    rnd = random.Random(500 + seed)
    for _ in range(220):
        x = rnd.randint(20, C.W - 20)
        y = rnd.randint(10, C.H - 10)
        ln = rnd.randint(10, 70)
        a = rnd.random() * math.pi
        dx, dy = math.cos(a) * ln, math.sin(a) * ln * 0.55
        v = rnd.choice([-1, 1])
        col = (255, 252, 240, 18) if v > 0 else (110, 90, 65, 16)
        d.line((x, y, x + dx, y + dy), fill=col, width=1)
    # specks
    for _ in range(180):
        x, y = rnd.randint(0, C.W - 1), rnd.randint(0, C.H - 1)
        r = rnd.choice([0, 0, 0, 1])
        d.ellipse((x, y, x + r, y + r), fill=(92, 73, 50, rnd.randint(18, 55)))
    # a faint fold / crease (vertical-ish at a seeded x)
    cx = int(C.W * (0.28 + 0.44 * rnd.random()))
    for i in range(-14, 15):
        xx_ = cx + i + int(2 * math.sin(i * 0.2))
        d.line((xx_, 0, xx_ + i * 0.2, C.H), fill=(95, 76, 52, int(8 + 10 * (1 - abs(i) / 16))), width=1)
    im.paste(fib, (0, 0), fib)
    # occasionally a warm stain bloom
    if seed % 3 == 1:
        st = Image.new("RGBA", (C.W, C.H), (0, 0, 0, 0))
        ds = ImageDraw.Draw(st)
        sx, sy, sr = rnd.randint(100, C.W - 100), rnd.randint(120, C.H - 120), rnd.randint(60, 170)
        ds.ellipse((sx - sr, sy - sr * 0.75, sx + sr, sy + sr * 0.75),
                   fill=(190, 140, 95, 16))
        st = st.filter(ImageFilter.GaussianBlur(26))
        im.paste(st, (0, 0), st)
    return im


@lru_cache(maxsize=64)
def _gutter_overlay(width=110):
    arr = np.zeros((C.H, width, 4), dtype=np.uint8)
    xs = np.arange(width, dtype=np.float32)
    d = np.abs(xs - width / 2) / (width / 2)
    alpha = (1 - d) ** 2.2
    arr[:, :, :3] = (60, 42, 25)
    arr[:, :, 3] = (alpha * 150).astype(np.uint8)
    return Image.fromarray(arr, "RGBA")


@lru_cache(maxsize=64)
def _edge_overlay():
    arr = np.zeros((C.H, C.W, 4), dtype=np.uint8)
    yy, xx = np.mgrid[0:C.H, 0:C.W].astype(np.float32)
    # darken near outer edges, like a page seen in a book
    edge = np.minimum.reduce([xx, C.W - 1 - xx, yy, C.H - 1 - yy])
    a = np.clip(1 - edge / 26.0, 0, 1) ** 1.8 * 120
    arr[:, :, :3] = (60, 42, 25)
    arr[:, :, 3] = a.astype(np.uint8)
    return Image.fromarray(arr, "RGBA")


@lru_cache(maxsize=2)
def turn_page():
    """The blank leaf shown in the middle of a page-turn transition."""
    img = paper_texture(11).copy()
    d = ImageDraw.Draw(img)
    d.line((56, 50, C.W - 56, 50), fill=C.INK + (170,), width=2)
    d.line((56, 684, C.W - 56, 684), fill=C.INK + (150,), width=1)
    U.paste_rgba(img, U.daisy(118, C.ORANGE_D, 0, 16), (C.W // 2, 390), 0.16, anchor="mm")
    U.paste_rotated_text(img, (640, 390), "a page turns", U.serif(56, False), C.INK, -4, alpha=0.14)
    U.paste_rotated_text(img, (640, 470), "页边注", U.cjk(30, False), C.INK, -4, alpha=0.12)
    return img


ROMAN = ["0", "I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI", "XII"]


def get_book(seed=0, page_no=1, header_left="MARGINALIA", header_right="world.execute(me);",
             gutter=True, dark=False, ruled=False):
    """Book spread chrome: paper + header rule + page number + gutter.

    Always returns a fresh copy: cached books must never be mutated by scenes.
    """
    return _book_cached(seed, page_no, header_left, header_right, gutter, dark, ruled).copy()


@lru_cache(maxsize=64)
def _book_cached(seed, page_no, header_left, header_right, gutter, dark, ruled):
    img = paper_texture(seed, dark).copy()
    if ruled:
        ov = Image.new("RGBA", (C.W, C.H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        for y in range(C.STAGE_TOP + 8, C.STAGE_BOTTOM - 6, 32):
            d.line((60, y, C.W - 60, y), fill=(120, 98, 70, 18), width=1)
        # one vertical margin rule
        d.line((64, C.STAGE_TOP, 64, C.STAGE_BOTTOM), fill=(196, 95, 60, 55), width=1)
        img.paste(ov, (0, 0), ov)
    if gutter:
        img.paste(_gutter_overlay(), (C.W // 2 - 55, 0), _gutter_overlay())
    img.paste(_edge_overlay(), (0, 0), _edge_overlay())
    d = ImageDraw.Draw(img)
    # header
    d.line((56, 50, C.W - 56, 50), fill=C.INK, width=2)
    d.line((56, 54, C.W - 56, 54), fill=C.INK + (120,), width=1)
    U.text(d, (58, 26), header_left, U.label(14), C.INK_SOFT)
    U.text(d, (C.W - 58, 26), header_right, U.mono(14), C.INK_SOFT, anchor="ra")
    # footer
    d.line((56, 684, C.W - 56, 684), fill=C.INK + (160,), width=1)
    d.text((C.W / 2, 698), f"— {page_no} —", font=U.serif(18, False), fill=C.INK_MUTED, anchor="mm")
    d.text((58, 698), "Claude Code 版 · 页边注", font=U.cjk(15), fill=C.INK_MUTED, anchor="lm")
    d.text((C.W - 58, 698), "non-official fan work", font=U.mono(12), fill=C.INK_MUTED, anchor="rm")
    # a tiny daisy ornament at the outer corners of the header
    im = U.daisy(7, C.ORANGE_D, 0, 10)
    img.paste(im, (40, 32), im)
    img.paste(im, (C.W - 58, 32), im)
    return img


# ----------------------------------------------------------------------------
# Page-turn wipe / border
# ----------------------------------------------------------------------------

def page_turn_wipe(img, p, direction=1):
    """A narrow turning page-edge sweeping across the frame; p in 0..1.

    Deliberately not an opaque half-sheet: the old/new page cross-fade is
    already underneath, so this only adds the physical edge and its shadow.
    """
    if p <= 0 or p >= 1:
        return img
    if p < 0.5:
        e = U.smooth(p * 2) * 0.5
    else:
        e = 0.5 + U.smooth((p - 0.5) * 2) * 0.5
    x = C.W * (1 - e) if direction > 0 else C.W * e
    sheet = Image.new("RGBA", (C.W, C.H), (0, 0, 0, 0))
    d = ImageDraw.Draw(sheet)
    band = 92
    if direction > 0:
        # soft shadow cast on the page being revealed
        for i in range(1, 130):
            a = int(44 * (1 - i / 130) ** 1.8)
            d.line((x - i, 0, x - i, C.H), fill=(60, 42, 25, a))
        # the visible edge of the turning sheet (a narrow, slightly curved band)
        pts = [(x + 30, 0), (x + band, 0), (x + band - 26, C.H), (x - 4, C.H)]
        d.polygon(pts, fill=(247, 240, 224, 238))
        d.line((x - 4, 0, x - 4, C.H), fill=(196, 95, 60, 170), width=2)
        d.line((x + 30, 0, x - 4, C.H), fill=(60, 42, 25, 90), width=2)
        # faint rules continue on the turning leaf
        for k in range(4):
            xx = x + 46 + k * 12
            d.line((xx, 100, xx - 8, C.H - 140), fill=(27, 23, 19, 28), width=2)
    else:
        for i in range(1, 130):
            a = int(44 * (1 - i / 130) ** 1.8)
            d.line((x + i, 0, x + i, C.H), fill=(60, 42, 25, a))
        pts = [(x - band, 0), (x - 30, 0), (x + 4, C.H), (x - band + 26, C.H)]
        d.polygon(pts, fill=(247, 240, 224, 238))
        d.line((x + 4, 0, x + 4, C.H), fill=(196, 95, 60, 170), width=2)
        d.line((x - 30, 0, x + 4, C.H), fill=(60, 42, 25, 90), width=2)
    img.paste(sheet, (0, 0), sheet)
    return img


def page_corner_curl(img, x, y, size=90, flip=False):
    """A small dog-eared page corner (folded paper triangle)."""
    tmp = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(tmp)
    if flip:
        d.polygon([(0, 0), (size, 0), (0, size)], fill=C.PAPER_L + (240,))
        d.polygon([(0, 0), (size, 0), (size, size)], fill=C.PAPER_SHADOW + (120,))
        d.line((0, size, size, 0), fill=C.INK + (140,), width=2)
        img.paste(tmp, (C.W - x, y), tmp)
    else:
        d.polygon([(0, 0), (size, 0), (0, size)], fill=C.PAPER_SHADOW + (110,))
        d.polygon([(0, 0), (size, 0), (0, size)], fill=C.PAPER_L + (230,))
        d.line((0, size, size, 0), fill=C.INK + (120,), width=2)
        img.paste(tmp, (x, y), tmp)
    return img


# ----------------------------------------------------------------------------
# Marginalia, seals, tape
# ----------------------------------------------------------------------------

def marginalia(img, xy, lines, angle=0, size=18, color=C.INK_SOFT, font_kind="serif",
               opacity=0.9, align="left", underline=False):
    """Handwritten-looking (rotated, slightly grey) note in the margin."""
    f = U.serif(size, False) if font_kind == "serif" else U.cjk(size)
    line_h = int(size * 1.45)
    widths = [f.getlength(s) for s in lines]
    w = int(max(widths) + 24)
    h = int(line_h * len(lines) + 18)
    tmp = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(tmp)
    for i, s in enumerate(lines):
        d.text((12, 8 + i * line_h), s, font=f, fill=color + (255,), anchor="la")
        if underline and i == 0:
            d.line((12, 8 + line_h - 2, 12 + widths[i], 8 + line_h - 2), fill=C.ORANGE_D + (170,), width=2)
    if angle:
        tmp = tmp.rotate(angle, expand=True, resample=Image.BICUBIC)
    paste_alpha = tmp
    if opacity < 1:
        paste_alpha = tmp.copy()
        a = paste_alpha.getchannel("A").point(lambda v: int(v * opacity))
        paste_alpha.putalpha(a)
    img.paste(paste_alpha, (int(xy[0]), int(xy[1])), paste_alpha)
    return img


def tape(img, x, y, w=90, h=24, angle=0, opacity=0.55):
    """A strip of translucent masking tape."""
    tmp = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(tmp)
    d.rectangle((0, 0, w - 1, h - 1), fill=(232, 214, 170, int(255 * opacity)))
    # torn ends
    for i in range(0, h, 4):
        d.rectangle((0, i, 2 + (i % 3), i + 2), fill=(0, 0, 0, 0))
        d.rectangle((w - 3 - (i % 3), i, w - 1, i + 2), fill=(0, 0, 0, 0))
    tmp = tmp.rotate(angle, expand=True, resample=Image.BICUBIC)
    img.paste(tmp, (int(x - tmp.width / 2), int(y - tmp.height / 2)), tmp)


def ink_blot(img, cx, cy, radius, color=C.INK, seed=0, alpha=0.9, roughness=0.35):
    """An irregular ink blot with a few satellite droplets."""
    rnd = random.Random(seed * 91 + 7)
    n = 46
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n
        rr = radius * (1 + roughness * math.sin(a * 5 + seed) * 0.35
                       + roughness * (rnd.random() - 0.5) * 0.6)
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a) * 0.92))
    tmp = Image.new("RGBA", (int(radius * 2.8), int(radius * 2.8)), (0, 0, 0, 0))
    d = ImageDraw.Draw(tmp)
    ox, oy = radius * 1.4, radius * 1.4
    d.polygon([(ox + (px - cx), oy + (py - cy)) for px, py in pts], fill=color + (int(255 * alpha),))
    for _ in range(8):
        a = rnd.random() * 2 * math.pi
        dist = radius * (1.05 + rnd.random() * 0.6)
        r = radius * (0.03 + rnd.random() * 0.07)
        d.ellipse((ox + dist * math.cos(a) - r, oy + dist * math.sin(a) * 0.9 - r,
                   ox + dist * math.cos(a) + r, oy + dist * math.sin(a) * 0.9 + r),
                  fill=color + (int(255 * alpha * 0.8),))
    img.paste(tmp, (int(cx - ox), int(cy - oy)), tmp)


def ribbon(img, x, y, w, h=20, color=C.ORANGE, wave=0.0, angle=0):
    """A flat ribbon / bookmark strip (drawn vectorially)."""
    tmp = Image.new("RGBA", (w + 40, h + 60), (0, 0, 0, 0))
    d = ImageDraw.Draw(tmp)
    pts_top, pts_bot = [], []
    for i in range(21):
        px = 20 + i * w / 20
        py = 30 + math.sin(i / 20 * math.pi * 2 + wave) * 5
        pts_top.append((px, py))
        pts_bot.append((px, py + h))
    d.polygon(pts_top + pts_bot[::-1], fill=color + (240,))
    d.line(pts_top, fill=C.ORANGE_D + (255,), width=2)
    d.line(pts_bot, fill=C.ORANGE_D + (255,), width=2)
    # notch tail
    return tmp


def treble_ornament(draw, cx, cy, size, color):
    """A small engraved-style ornament (loops + dots), purely decorative."""
    for i in range(3):
        draw.arc((cx - size, cy - size + i * 7, cx + size, cy + size - i * 5),
                 200, 340, fill=color, width=2)
    draw.ellipse((cx - 3, cy - 3, cx + 3, cy + 3), fill=color)
    draw.line((cx, cy, cx, cy + size * 1.5), fill=color, width=2)
