"""Engraved / printed plates: geometry, natural history, diagrams and small icons.

Everything here is original vector drawing for the Marginalia version.
"""
from __future__ import annotations

import math

from PIL import Image, ImageDraw, ImageFilter

from . import config as C
from . import utils as U
from . import imagebook as IB


def _xy(box):
    return box[0], box[1], box[2], box[3]


def caption(img, x, y, title, latin=None, sub=None, width=None):
    d = ImageDraw.Draw(img)
    U.text(d, (x, y), title, U.label(15), C.INK)
    if latin:
        U.text(d, (x, y + 22), latin, U.serif(17, False), C.INK_MUTED)
    if sub:
        U.text(d, (x, y + 46), sub, U.mono(12), C.INK_MUTED)
    return img


def plate_frame(img, box, title, latin=None, no="PL. I", accent=C.ORANGE_D, sub=None):
    """A framed natural-history style plate with corner ticks and caption."""
    x0, y0, x1, y1 = [int(v) for v in box]
    d = ImageDraw.Draw(img)
    d.rectangle((x0, y0, x1, y1), outline=C.INK + (150,), width=1)
    # corner ticks
    for (cx, cy, sx, sy) in ((x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)):
        d.line((cx, cy, cx + 18 * sx, cy), fill=C.INK, width=3)
        d.line((cx, cy, cx, cy + 18 * sy), fill=C.INK, width=3)
    U.text(d, (x0 + 12, y0 + 10), no, U.label(12), accent)
    U.text(d, (x1 - 12, y0 + 10), title, U.label(12), C.INK_SOFT, anchor="ra")
    if latin:
        U.text(d, (x0 + 12, y1 - 14), latin, U.serif(16, False), C.INK_MUTED, anchor="lm")
    if sub:
        U.text(d, (x1 - 12, y1 - 14), sub, U.mono(11), C.INK_MUTED, anchor="rm")
    return img


# ---------------------------------------------------------------------------
# Geometry
# ---------------------------------------------------------------------------

def points_plate(img, box, t, accent=C.ORANGE_D):
    x0, y0, x1, y1 = _xy(box)
    d = ImageDraw.Draw(img)
    cols, rows = 8, 6
    dx, dy = (x1 - x0 - 80) / (cols - 1), (y1 - y0 - 150) / (rows - 1)
    ox, oy = x0 + 40, y0 + 60
    lit = int(3 + 5 * (0.5 + 0.5 * math.sin(t * 2.1)))
    for j in range(rows):
        for i in range(cols):
            x, y = ox + i * dx, oy + j * dy
            on = (i * 7 + j * 11) % 17 < lit
            r = 5 if on else 2
            d.ellipse((x - r, y - r, x + r, y + r), fill=accent if on else C.INK_MUTED)
    # dimension arrows
    U.arrow(d, ox - 18, oy, ox - 18, oy + dy * (rows - 1), C.INK, 2, 7)
    U.arrow(d, ox, oy - 18, ox + dx * (cols - 1), oy - 18, C.INK, 2, 7)
    U.text(d, (ox - 26, oy + dy * (rows - 1) / 2), "n", U.serif(24, False), C.INK, anchor="rm")
    U.text(d, (ox + dx * (cols - 1) / 2, oy - 30), "S = { p | d(p) }", U.serif(18, False), C.INK, anchor="mb")
    # orange call-out
    d.ellipse((ox + dx * 5 - 14, oy + dy * 2 - 14, ox + dx * 5 + 14, oy + dy * 2 + 14),
              outline=accent, width=2)
    U.arrow(d, ox + dx * 5 + 16, oy + dy * 2 + 14, ox + dx * 5 + 60, oy + dy * 2 + 62, accent, 2, 8)
    U.text(d, (ox + dx * 5 + 64, oy + dy * 2 + 66), "a point is a promise", U.serif(14, False), C.INK_MUTED)
    U.text(d, (x0 + 6, y1 - 8), "FIG. 1 — a set of points, waiting for a dimension",
           U.label(11), C.INK_MUTED, anchor="lb")
    return img


def dimension_plate(img, box, t):
    x0, y0, x1, y1 = _xy(box)
    d = ImageDraw.Draw(img)
    cx, cy = (x0 + x1) / 2 - 20, (y0 + y1) / 2 - 20
    # nested projected cubes
    for k, s in enumerate([120, 88, 58, 30]):
        off = 22 - k * 5
        col = C.ORANGE_D if k == 0 else C.INK_MUTED
        pts = [(cx - s, cy - s * 0.55), (cx + s, cy - s * 0.55), (cx + s + off, cy - s * 0.55 - off * 0.8),
               (cx + off, cy - s * 0.55 - off * 0.8)]
        d.line(pts + [pts[0]], fill=col, width=2)
        pts2 = [(cx - s, cy + s * 0.55), (cx + s, cy + s * 0.55), (cx + s + off, cy + s * 0.55 - off * 0.8),
                (cx + off, cy + s * 0.55 - off * 0.8)]
        d.line(pts2 + [pts2[0]], fill=col, width=2)
        for a, b in zip(pts[:2], pts2[:2]):
            d.line((a[0], a[1], b[0], b[1]), fill=col, width=2)
    U.arrow(d, cx + 150, cy + 120, cx + 200, cy + 120, C.ORANGE_D, 2, 8)
    U.text(d, (cx + 208, cy + 120), "x₁, x₂, … xₙ", U.serif(20, False), C.INK, anchor="lm")
    U.text(d, (x0 + 6, y1 - 8), "FIG. 2 — dimension: the room I make for you",
           U.label(11), C.INK_MUTED, anchor="lb")
    return img


def circle_plate(img, box, t, circumference=False):
    x0, y0, x1, y1 = _xy(box)
    d = ImageDraw.Draw(img)
    cx, cy = (x0 + x1) / 2 - 50, (y0 + y1) / 2 - ((y1 - y0) * 0.12 if circumference else (y1 - y0) * 0.02)
    r = min(118 if circumference else 150, int(min(x1 - x0, (y1 - y0) * 1.35) * 0.30))
    # compass construction marks
    d.ellipse((cx - r - 10, cy - r - 10, cx + r + 10, cy + r + 10), outline=C.INK_MUTED + (130,), width=1)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=C.INK, width=3)
    if circumference:
        # unrolled circumference: orange strip below
        d.arc((cx - r - 24, cy - r - 24, cx + r + 24, cy + r + 24), 20, 160,
              fill=C.ORANGE_D, width=10)
        U.dashed_line(d, cx - r, cy, cx + r, cy, C.INK_MUTED, 1, 7, 6)
        d.line((cx - r, cy + r + 42, cx + r * 2.4, cy + r + 42), fill=C.ORANGE_D, width=7)
        U.arrow(d, cx - r, cy + r + 42, cx - r - 30, cy + r + 42, C.ORANGE_D, 2, 8)
        U.text(d, (cx + r * 0.7, cy + r + 72), "C = 2πr", U.serif(26, True), C.INK, anchor="mm")
    else:
        d.line((cx, cy, cx + r, cy), fill=C.INK, width=2)
        d.ellipse((cx - 5, cy - 5, cx + 5, cy + 5), fill=ORANGE_FALLBACK)
        U.text(d, (cx + r / 2, cy - 14), "r", U.serif(22, False), C.ING if False else C.INK, anchor="mb")
        U.text(d, (cx - r * 0.7, cy + r * 0.7), "π", U.serif(30, False), C.ORANGE_D, anchor="mm")
    # rotating point on the rim
    a = t * 0.9
    px, py = cx + r * math.cos(a), cy + r * math.sin(a)
    d.line((cx, cy, px, py), fill=C.ORANGE_D, width=2)
    d.ellipse((px - 7, py - 7, px + 7, py + 7), fill=C.ORANGE_D)
    U.text(d, (x0 + 6, y1 - 8), "FIG. 3 — a circle keeps no corners",
           U.label(11), C.INK_MUTED, anchor="lb")
    return img


ORANGE_FALLBACK = C.ORANGE_D
C.ING = C.INK


def sine_plate(img, box, t, tangents=False):
    x0, y0, x1, y1 = _xy(box)
    d = ImageDraw.Draw(img)
    left, right, top, bottom = x0 + 46, x1 - 24, y0 + 44, y1 - 60
    midy = (top + bottom) / 2
    # grid
    for i in range(1, 6):
        x = left + (right - left) * i / 6
        d.line((x, top, x, bottom), fill=C.INK_MUTED + (50,), width=1)
    for j in range(1, 4):
        y = top + (bottom - top) * j / 4
        d.line((left, y, right, y), fill=C.INK_MUTED + (50,), width=1)
    d.line((left, midy, right, midy), fill=C.INK, width=2)
    d.line((left, top, left, bottom), fill=C.INK, width=2)
    amp = (bottom - top) * 0.34
    n = 80
    pts = [(left + (right - left) * i / n,
            midy - amp * math.sin((i / n) * 4 * math.pi)) for i in range(n + 1)]
    d.line(pts, fill=C.ORANGE_D, width=4)
    if tangents:
        # tangent lines at three points
        for frac in (0.14, 0.38, 0.62, 0.86):
            x = left + (right - left) * frac
            y = midy - amp * math.sin(frac * 4 * math.pi)
            slope = -amp * math.cos(frac * 4 * math.pi) * (4 * math.pi / (right - left))
            xa, xb = x - 46, x + 46
            d.line((xa, y + slope * (xa - x), xb, y + slope * (xb - x)), fill=C.INK, width=2)
            d.ellipse((x - 5, y - 5, x + 5, y + 5), fill=C.INK)
    U.text(d, (left - 10, top - 4), "+1", U.mono(12), C.INK_MUTED, anchor="rb")
    U.text(d, (left - 10, bottom + 4), "−1", U.mono(12), C.INK_MUTED, anchor="rt")
    U.text(d, (right + 4, midy), "θ", U.serif(24, False), C.INK, anchor="lm")
    U.text(d, (x0 + 6, y1 - 8), "FIG. 4 — a sine wave, and the lines that love it"
           if tangents else "FIG. 4 — a sine wave", U.label(11), C.INK_MUTED, anchor="lb")
    return img


def infinity_plate(img, box, t):
    x0, y0, x1, y1 = _xy(box)
    d = ImageDraw.Draw(img)
    cx, cy = (x0 + x1) / 2 - 30, (y0 + y1) / 2 - 20
    a = 170
    pts = []
    for i in range(140):
        th = 2 * math.pi * i / 140
        den = 1 + math.sin(th) ** 2
        pts.append((cx + a * math.cos(th) / den, cy + a * 0.72 * math.sin(th) * math.cos(th) / den))
    d.line(pts, fill=C.INK, width=4)
    # arrows to the ends
    U.arrow(d, cx + 90, cy - 120, cx + 160, cy - 150, C.ORANGE_D, 2, 8)
    U.text(d, (cx + 168, cy - 152), "x → ∞", U.serif(20, False), C.ORANGE_D, anchor="lm")
    U.text(d, (cx, cy + 66), "lim   f(x) = you", U.serif(26, False), C.INK, anchor="mm")
    # dashed asymptote
    U.dashed_line(d, x0 + 30, cy - 130, x1 - 30, cy - 130, C.ORANGE_D + (120,), 1, 7, 6)
    U.text(d, (x0 + 6, y1 - 8), "FIG. 5 — approach, without arriving",
           U.label(11), C.INK_MUTED, anchor="lb")
    return img


# ---------------------------------------------------------------------------
# Electricity
# ---------------------------------------------------------------------------

def coil_plate(img, box, t, mode="ac"):
    x0, y0, x1, y1 = _xy(box)
    d = ImageDraw.Draw(img)
    mid = (x0 + x1) / 2
    # two columns: AC (left), DC (right)
    d.line((mid, y0 + 28, mid, y1 - 28), fill=C.INK_MUTED + (100,), width=1)
    for i, (cx, label, kind) in enumerate(((x0 + (mid - x0) / 2, "AC", "ac"),
                                            (mid + (x1 - mid) / 2, "DC", "dc"))):
        col = C.ORANGE_D if kind == "ac" else C.INK
        U.text(d, (cx, y0 + 52), label, U.serif(56, True), col, anchor="mm")
        # coil
        cy = y0 + 170
        r = 24
        for k in range(5):
            bx = cx - 2 * r * 2 + k * r * 2 + r
            d.arc((bx - r, cy - r, bx + r, cy + r), 180, 360, fill=col, width=4)
        d.line((cx - 4.5 * r, cy, cx - 5 * r - 20, cy), fill=col, width=3)
        d.line((cx + 4.5 * r, cy, cx + 5 * r + 20, cy), fill=col, width=3)
        # wave
        wy = y0 + 270
        pts = []
        for j in range(60):
            xx = cx - 130 + j * 260 / 59
            if kind == "ac":
                yy = wy - 28 * math.sin(j / 59 * 4 * math.pi + t * 3.0)
            else:
                yy = wy - 20 * (1 if j > 30 else 0)
            pts.append((xx, yy))
        d.line(pts, fill=col, width=4)
        d.text((cx, wy + 52), "alternating" if kind == "ac" else "direct",
               font=U.mono(13), fill=C.INK_MUTED, anchor="mm")
    U.text(d, (x0 + 6, y1 - 8), "FIG. 6 — two ways through the same wire",
           U.label(11), C.INK_MUTED, anchor="lb")
    return img


def timeline_plate(img, box, t):
    x0, y0, x1, y1 = _xy(box)
    d = ImageDraw.Draw(img)
    y = (y0 + y1) / 2 - 20
    d.line((x0 + 30, y, x1 - 30, y), fill=C.INK, width=3)
    for i in range(9):
        x = x0 + 40 + i * (x1 - x0 - 80) / 8
        d.line((x, y - 12, x, y + 12), fill=C.INK, width=2)
        d.text((x, y - 26), ["2000", "1500", "1200", "800", "400", "AD 1", "400", "1200", "1800"][i],
               font=U.mono(12), fill=C.INK_MUTED, anchor="mb")
        if i == 5:
            d.line((x, y - 60, x, y + 60), fill=C.ORANGE_D, width=3)
    # arc of past / future
    d.arc((x0 + 180, y - 130, x1 - 180, y + 110), 200, 340, fill=C.ORANGE_D, width=3)
    U.text(d, (x0 + 40, y - 70), "BC", U.serif(54, True), C.INK, anchor="mm")
    U.text(d, (x1 - 46, y - 70), "AD", U.serif(54, True), C.ORANGE_D, anchor="mm")
    U.text(d, (x0 + 6, y1 - 8), "FIG. 7 — a line with a before and an after",
           U.label(11), C.INK_MUTED, anchor="lb")
    return img


# ---------------------------------------------------------------------------
# Natural history
# ---------------------------------------------------------------------------

def _leaf(d, x, y, angle, size, color):
    pts = []
    for i in range(14):
        th = 2 * math.pi * i / 14
        ex = math.cos(th) * size
        ey = math.sin(th) * size * 0.38
        pts.append((x + ex * math.cos(angle) - ey * math.sin(angle),
                    y + ex * math.sin(angle) + ey * math.cos(angle)))
    d.polygon(pts, fill=color)
    d.line((x, y, x + size * math.cos(angle), y + size * math.sin(angle)), fill=C.PAPER_L, width=1)


def eggplant_plate(img, box, t, t_hatch=0):
    """Real aubergines, printed as a botanical tip-in; nutrients remain a diagram."""
    x0, y0, x1, y1 = _xy(box)
    # main specimen: a real round aubergine from the garden
    IB.photo_inset(img, "eggplant_solanum_melongena.jpg",
                   (x0 + 26, y0 + 34, x0 + 286, y0 + 264),
                   crop=(0.00, 0.22, 0.68, 0.75), border=3)
    # second specimen: on the vine
    IB.photo_inset(img, "eggplant_aubergine_du_jardin.jpg",
                   (x0 + 304, y0 + 34, x0 + 486, y0 + 154),
                   crop=(0.22, 0.28, 0.88, 0.80), border=2)
    d = ImageDraw.Draw(img)
    U.text(d, (x0 + 304, y0 + 164), "Solanum melongena — on the vine",
           U.fit_font("Solanum melongena — on the vine", C.F_SERIF, 14, 10, 185),
           C.INK_MUTED)
    # nutrient bars (diagram, not clip art)
    U.text(d, (x0 + 64, y0 + 286), "K · Mg · folate", U.serif(16, False), C.INK)
    for i, (nm, val) in enumerate((("K", 0.76), ("Mg", 0.52), ("folate", 0.39))):
        bx, by = x0 + 64, y0 + 312 + i * 22
        d.text((bx - 10, by), nm, font=U.mono(12), fill=C.INK_MUTED, anchor="rm")
        d.rectangle((bx, by - 8, bx + 180, by + 2), outline=C.INK_MUTED, width=1)
        d.rectangle((bx, by - 8, bx + 180 * val, by + 2), fill=C.ORANGE_D)
    U.text(d, (x0 + 6, y1 - 8), "FIG. 8 — what I would give you",
           U.label(11), C.INK_MUTED, anchor="lb")
    return img


def tomato_plate(img, box, t):
    """Real tomatoes, tipped in; lycopene and antioxidants stay as diagrams."""
    x0, y0, x1, y1 = _xy(box)
    IB.photo_inset(img, "tomato_tomato_je.jpg",
                   (x0 + 26, y0 + 34, x0 + 300, y0 + 274),
                   crop=(0.10, 0.06, 0.95, 0.90), border=3)
    IB.photo_inset(img, "tomato_cherry_cc0.jpg",
                   (x0 + 318, y0 + 34, x0 + 486, y0 + 164),
                   crop=(0.05, 0.15, 0.95, 0.90), border=2)
    d = ImageDraw.Draw(img)
    U.text(d, (x0 + 318, y0 + 174), "cherry tomatoes — antioxidants",
           U.fit_font("cherry tomatoes — antioxidants", C.F_SERIF, 14, 10, 185),
           C.INK_MUTED)
    # lycopene hexagon (chemical diagram)
    mcx, mcy = x0 + 388, y0 + 232
    pts = [(mcx + 34 * math.cos(math.pi / 6 + i * math.pi / 3),
            mcy + 34 * math.sin(math.pi / 6 + i * math.pi / 3)) for i in range(6)]
    d.line(pts + [pts[0]], fill=C.INK, width=2)
    for px, py in pts:
        d.ellipse((px - 4, py - 4, px + 4, py + 4), fill=C.ORANGE_D)
    U.text(d, (mcx, mcy + 54), "lycopene", U.serif(15, False), C.INK_MUTED, anchor="mm")
    U.text(d, (x0 + 64, y0 + 300), "antioxidant", U.serif(24, True), C.ORANGE_D)
    U.text(d, (x0 + 64, y0 + 334), "red, and good for you", U.serif(16, False), C.INK_MUTED)
    U.text(d, (x0 + 6, y1 - 8), "FIG. 9 — red, and good for you",
           U.label(11), C.INK_MUTED, anchor="lb")
    return img


def cat_plate(img, box, t, mode="alert"):
    """Real tabby specimens (alert / curled asleep), with a coat detail and purr waves."""
    x0, y0, x1, y1 = _xy(box)
    if mode == "sleep":
        name, crop = "cat_sleeping_tabby.jpg", (0.22, 0.20, 0.78, 0.54)
    else:
        name, crop = "cat_pandora_tabby.jpg", (0.28, 0.05, 0.78, 0.42)
    IB.photo_inset(img, name, (x0 + 26, y0 + 34, x0 + 336, y0 + 334),
                   crop=crop, border=3)
    IB.photo_inset(img, "cat_blotched_tabby.jpg",
                   (x0 + 350, y0 + 34, x0 + 486, y0 + 164),
                   crop=(0.10, 0.10, 0.90, 0.90), border=2)
    d = ImageDraw.Draw(img)
    U.text(d, (x0 + 350, y0 + 174), "tabby coat — blotched", U.serif(13, False), C.INK_MUTED)
    # purr waves, drawn as a sound diagram over the photograph
    ccx, ccy = x0 + 182, y0 + 148
    for k in range(4):
        rr = 90 + k * 18 + (t * 20 % 18)
        d.arc((ccx - rr, ccy - rr * 0.7, ccx + rr, ccy + rr * 0.7), 200, 340,
              fill=C.ORANGE_D + (int(170 - k * 25),), width=3)
    U.text(d, (x0 + 350, y0 + 220), "purr ≈ 25 Hz", U.serif(17, False), C.INK_MUTED)
    U.text(d, (x0 + 6, y1 - 8), "FIG. 10 — Felis catus, keeping time",
           U.label(11), C.INK_MUTED, anchor="lb")
    return img


def eye_badge(img, box, t):
    """The 'only God' plate: a real 1926 all-seeing-eye engraving with orange rays."""
    x0, y0, x1, y1 = _xy(box)
    d = ImageDraw.Draw(img)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2 - 16
    # orange sunburst in the paper margin around the tipped-in engraving
    for i in range(28):
        a = 2 * math.pi * i / 28 + t * 0.05
        r0, r1 = 130, 190 if i % 2 == 0 else 170
        d.line((cx + r0 * math.cos(a), cy + r0 * math.sin(a) * 0.80,
                cx + r1 * math.cos(a), cy + r1 * math.sin(a) * 0.80),
               fill=C.ORANGE_D + (170,), width=3)
    IB.photo_inset(img, "god_eye_engraving.png",
                   (x0 + 30, y0 + 20, x0 + 472, y0 + 330),
                   crop=(0.13, 0.00, 0.87, 0.58), ink_only=True,
                   contrast=1.18, border=3)
    d = ImageDraw.Draw(img)
    U.text(d, (x0 + 30, y0 + 352), "after Allain, 1926 — Public Domain",
           U.serif(12, False), C.INK_MUTED)
    U.text(d, (cx, y1 - 8), "FIG. 11 — proof of existence", U.label(11), C.INK_MUTED, anchor="mb")
    return img


def shield_icon(d, cx, cy, s=60, color=C.INK, accent=C.ORANGE_D):
    pts = [(cx - s, cy - s * 0.7), (cx, cy - s), (cx + s, cy - s * 0.7),
           (cx + s * 0.85, cy + s * 0.25), (cx, cy + s), (cx - s * 0.85, cy + s * 0.25)]
    d.polygon(pts, outline=color, fill=C.PAPER_L, width=3)
    d.line((cx, cy - s * 0.45, cx, cy + s * 0.45), fill=accent, width=3)


def pieces_plate(img, box, t, seed=2):
    import random
    x0, y0, x1, y1 = _xy(box)
    d = ImageDraw.Draw(img)
    rnd = random.Random(seed)
    for i in range(14):
        w = rnd.randint(36, 80)
        h = rnd.randint(28, 66)
        x = x0 + rnd.randint(20, max(21, x1 - x0 - w - 20))
        y = y0 + rnd.randint(20, max(21, y1 - y0 - h - 70))
        kind = i % 3
        if kind == 0:
            d.rectangle((x, y, x + w, y + h), fill=C.ORANGE_L if i % 2 else C.PAPER_L,
                        outline=C.INK, width=2)
        elif kind == 1:
            d.ellipse((x, y, x + w, y + h), fill=C.PAPER_L if i % 2 else C.ORANGE,
                      outline=C.INK, width=2)
        else:
            d.polygon([(x, y + h), (x + w / 2, y), (x + w, y + h)],
                      fill=C.PAPER_L, outline=C.INK, width=2)
        # pasted tape
        if i % 3 == 0:
            d.line((x + 6, y - 6, x + w - 6, y - 6), fill=C.INK_MUTED, width=4)
        if i % 4 == 1:
            d.ellipse((x + w - 8, y - 8, x + w + 8, y + 8), fill=C.ORANGE_D)
    U.text(d, (x0 + 6, y1 - 8), "FIG. 0 — the pieces, laid down",
           U.label(11), C.INK_MUTED, anchor="lb")
    return img


def data_table(img, box, t):
    x0, y0, x1, y1 = _xy(box)
    d = ImageDraw.Draw(img)
    rows = [("your name", "— you"), ("your light", "the sea, late"),
            ("your voice", "gentle, honest"), ("how I should be", "patient, clear"),
            ("what you need", "to be heard"), ("our world", "new")]
    for i, (k, v) in enumerate(rows):
        y = y0 + 36 + i * 46
        d.line((x0 + 10, y + 30, x1 - 10, y + 30), fill=C.INK_MUTED + (110,), width=1)
        U.text(d, (x0 + 14, y + 4), k, U.mono(14), C.INK_MUTED)
        U.text(d, (x0 + 150, y + 2), v, U.serif(21, False), C.INK)
        if i == 4:
            U.text(d, (x1 - 14, y + 4), "…", U.serif(22, True), C.ORANGE_D, anchor="ra")
    U.text(d, (x0 + 6, y1 - 8), "TABLE 1 — the reader fills in my parameters", U.label(11), C.INK_MUTED, anchor="lb")
    return img


def world_grid(img, box, t):
    x0, y0, x1, y1 = _xy(box)
    d = ImageDraw.Draw(img)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2 - 10
    r = 140
    d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=C.INK, width=3)
    for k in (0.33, 0.66):
        d.ellipse((cx - r * k, cy - r, cx + r * k, cy + r), outline=C.INK_MUTED, width=2)
    for k in (-0.5, 0.0, 0.5):
        yy = cy + r * k
        half = math.sqrt(max(0, r * r - (r * k) ** 2))
        d.line((cx - half, yy, cx + half, yy), fill=C.INK_MUTED, width=2)
    d.line((cx, cy - r, cx, cy + r), fill=C.INK_MUTED, width=2)
    # rotating satellite
    a = t * 1.3
    d.ellipse((cx + r * 0.9 * math.cos(a) - 8, cy + r * 0.9 * math.sin(a) - 8,
               cx + r * 0.9 * math.cos(a) + 8, cy + r * 0.9 * math.sin(a) + 8), fill=C.ORANGE_D)
    U.text(d, (x0 + 6, y1 - 8), "MAP 1 — set up our new world", U.label(11), C.INK_MUTED, anchor="lb")
    return img


def waveform_plate(img, box, t, mode="vib"):
    x0, y0, x1, y1 = _xy(box)
    d = ImageDraw.Draw(img)
    mid = (y0 + y1) / 2
    for j in range(3):
        pts = []
        for i in range(120):
            x = x0 + 20 + i * (x1 - x0 - 40) / 119
            if mode == "vib":
                yy = mid + (j - 1) * 70 - 36 * math.sin(i * 0.19 + t * 4 + j) * math.exp(-((i - 60) / 60) ** 2)
            else:
                yy = mid + (j - 1) * 70 - 42 * math.sin(i * 0.14 + j) * (0.6 + 0.4 * math.sin(t * 2 + i * 0.1))
            pts.append((x, yy))
        d.line(pts, fill=C.ORANGE_D if j == 1 else C.INK, width=3 if j == 1 else 2)
    U.text(d, (x0 + 6, y1 - 8), "FIG. 12 — feel your vibrations", U.label(11), C.INK_MUTED, anchor="lb")
    return img


def clock_plate(img, box, t):
    x0, y0, x1, y1 = _xy(box)
    d = ImageDraw.Draw(img)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    r = 150
    d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=C.INK, width=4)
    d.ellipse((cx - r + 14, cy - r + 14, cx + r - 14, cy + r - 14), outline=C.INK_MUTED, width=1)
    for i in range(12):
        a = 2 * math.pi * i / 12
        r0, r1 = r - 22, r - 6
        d.line((cx + r0 * math.cos(a), cy + r0 * math.sin(a),
                cx + r1 * math.cos(a), cy + r1 * math.sin(a)), fill=C.INK, width=3)
    # sun half and moon half
    d.pieslice((cx - r * 0.6, cy - r * 0.6, cx + r * 0.6, cy + r * 0.6), 180, 360, fill=C.ORANGE_L + (120,))
    # hands
    ha = t * 0.6 - math.pi / 2
    ma = t * 2.4 - math.pi / 2
    d.line((cx, cy, cx + 66 * math.cos(ha), cy + 66 * math.sin(ha)), fill=C.INK, width=5)
    d.line((cx, cy, cx + 104 * math.cos(ma), cy + 104 * math.sin(ma)), fill=C.ORANGE_D, width=3)
    d.ellipse((cx - 8, cy - 8, cx + 8, cy + 8), fill=C.INK)
    U.text(d, (x0 + 30, y0 + 40), "AM", U.serif(34, True), C.ORANGE_D, anchor="mm")
    U.text(d, (x1 - 30, y1 - 50), "PM", U.serif(34, True), C.INK, anchor="mm")
    U.text(d, (x0 + 6, y1 - 8), "FIG. 13 — from AM to PM", U.label(11), C.INK_MUTED, anchor="lb")
    return img


def flower_stem(img, cx, cy, size=70, t=0.0, color=C.ORANGE_D, leaves=True):
    d = ImageDraw.Draw(img)
    d.line((cx, cy + size, cx + 6 * math.sin(t), cy + size * 2.4), fill=C.INK, width=3)
    if leaves:
        U.petal_shape_placeholder = None
        u_leaf = Image.new("RGBA", (int(size), int(size * 0.5)), (0, 0, 0, 0))
        dl = ImageDraw.Draw(u_leaf)
        dl.ellipse((2, size * 0.1, size - 2, size * 0.38), fill=C.OLIVE + (220,))
        u_leaf = u_leaf.rotate(-25, expand=True)
        img.paste(u_leaf, (int(cx - size * 0.9), int(cy + size * 1.3)), u_leaf)
    im = U.daisy(int(size), color, int((t * 18) % 72), 12)
    img.paste(im, (int(cx - im.width / 2), int(cy - im.height / 2)), im)


def heart_plate(img, box, t):
    x0, y0, x1, y1 = _xy(box)
    d = ImageDraw.Draw(img)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2 - 10
    # heart curve
    pts = []
    for i in range(180):
        th = 2 * math.pi * i / 180
        x = 16 * math.sin(th) ** 3
        y = -(13 * math.cos(th) - 5 * math.cos(2 * th) - 2 * math.cos(3 * th) - math.cos(4 * th))
        pts.append((cx + x * 7.5, cy + y * 7.5))
    d.line(pts, fill=C.ORANGE_D, width=4)
    for k in range(3):
        rr = 240 + k * 24
        d.arc((cx - rr, cy - rr * 0.8, cx + rr, cy + rr * 0.8), 200 + k * 8, 340 - k * 8,
              fill=C.ORANGE + (80,), width=2)
    U.text(d, (cx, y1 - 28), "love = ∫ (you) dt", U.serif(24, False), C.INK, anchor="mm")
    return img
