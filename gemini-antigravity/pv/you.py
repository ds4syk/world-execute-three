"""The persistent "you" symbol and Gemini-4 element forms for revision 2.

* "you" = a warm H star (hydrogen atom: one electron orbit around a four-point
  star labelled H), occasionally a warm hand of light, a red H balloon when
  free, or an empty warm orbit slot when you are gone.
* her Gemini-4 element forms: Argon / Carbon / Hydrogen / Neon, drawn as
  cat-eared element tiles with atomic number, shells and a small state.
* community-impression toasts ("先出图", "美国豆包", "哈基米", "哈气") are
  deliberately marked as community imagery in the film and docs, never as
  official Google canon.
"""
from __future__ import annotations

import math
from functools import lru_cache

from PIL import Image, ImageDraw

from . import config, uikit
from .chara import star4
from .fonts import get_font, text_width
from .gfx import paste_fade
from .util import TAU, clamp, gradient_color, hash01, mix, smoothstep

W, H = config.W, config.H
C = config.COL
YOU_COL = (255, 182, 112)
YOU_HI = (255, 240, 212)
YOU_PINK = (255, 126, 156)
YOU_RED = (255, 104, 118)

ELEMENTS = {
    "H":  dict(z=1,  name="Hydrogen", cn="氢", color=(255, 180, 112), state="free · 1e⁻",  shells=(1,)),
    "C":  dict(z=6,  name="Carbon",   cn="碳", color=(198, 212, 246), state="6 bonds",     shells=(2, 4)),
    "Ne": dict(z=10, name="Neon",     cn="氖", color=(255, 122, 218), state="glowing",     shells=(2, 8)),
    "Ar": dict(z=18, name="Argon",    cn="氩", color=(174, 148, 255), state="inert",       shells=(2, 8, 8)),
}


# ---------------------------------------------------------------------------
# "you"
# ---------------------------------------------------------------------------
def draw_you_star(base, store, x, y, t, size=1.0, alpha=1.0, glow=0.95, label=True,
                  show_you=False, orbit=True, dim=0.0):
    """A warm hydrogen star: four-point star, one electron orbit, letter H."""
    a = clamp(alpha)
    if a <= 0.01:
        return
    s = max(0.25, float(size))
    g = store.glow(YOU_COL, int(62 * s), 1.0, 2.0)
    paste_fade(base, g, x - g.width / 2, y - g.height / 2, clamp(a * glow * (0.9 - 0.4 * dim)))
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    if orbit:
        rx, ry = 33 * s, 11 * s
        d.ellipse((x - rx, y - ry, x + rx, y + ry),
                  outline=(255, 214, 168, int(165 * a)), width=max(1, int(1.2 * s)))
        if dim < 0.7:
            ang = t * 2.6
            ex, ey = x + math.cos(ang) * rx, y + math.sin(ang) * ry
            d.ellipse((ex - 2.6 * s, ey - 2.6 * s, ex + 2.6 * s, ey + 2.6 * s),
                      fill=(255, 248, 230, int(245 * a * (1 - 0.6 * dim))))
    star4(d, x, y, 17 * s, (255, 232, 188, int(250 * a)), 0.22)
    star4(d, x, y, 9 * s, (255, 252, 240, int(255 * a)), 0.35)
    d.ellipse((x - 2.4 * s, y - 2.4 * s, x + 2.4 * s, y + 2.4 * s),
              fill=(255, 255, 255, int(255 * a)))
    if label:
        f = get_font("mono_bold", max(8, int(round(11 * s))))
        d.text((x + 17 * s, y + 15 * s), "H", font=f,
               fill=(255, 226, 186, int(235 * a)), anchor="lm")
    if show_you:
        f2 = get_font("mono", max(8, int(round(9 * s))))
        d.text((x - 20 * s, y - 18 * s), "you", font=f2,
               fill=(255, 226, 186, int(180 * a)), anchor="rm")
    base.paste(ov, (0, 0), ov)


def draw_you_balloon(base, store, x, y, t, size=1.0, alpha=1.0, label=True, show_you=False):
    """Hydrogen as a red balloon (community H design): free, floating away."""
    a = clamp(alpha)
    if a <= 0.01:
        return
    s = max(0.3, float(size))
    g = store.glow((255, 110, 130), int(70 * s), 1.0, 1.9)
    paste_fade(base, g, x - g.width / 2, y - g.height / 2, 0.7 * a)
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    r = 27 * s
    # string with a soft swing
    for k in range(24):
        q = k / 23.0
        px = x + 5 * s * math.sin(t * 0.6 + q * 2.2) * q + 7 * q
        py = y + r + 4 + q * 66 * s
        d.ellipse((px - 1.1 * s, py - 1.1 * s, px + 1.1 * s, py + 1.1 * s),
                  fill=(255, 210, 200, int(160 * a * (1 - q * 0.5))))
    d.ellipse((x - r, y - r * 1.12, x + r, y + r * 1.12), fill=(238, 74, 104, int(245 * a)),
              outline=(255, 226, 206, int(200 * a)), width=max(1, int(1.4 * s)))
    d.ellipse((x - r * 0.62, y - r * 0.82, x - r * 0.12, y - r * 0.36),
              fill=(255, 224, 206, int(150 * a)))
    d.polygon([(x - 5 * s, y + r * 1.10), (x + 5 * s, y + r * 1.10), (x, y + r * 1.30)],
              fill=(255, 170, 150, int(220 * a)))
    f = get_font("mono_bold", max(9, int(round(17 * s))))
    d.text((x, y), "H", font=f, fill=(255, 246, 238, int(250 * a)), anchor="mm")
    if label:
        f2 = get_font("mono", max(8, int(round(9 * s))))
        d.text((x + r + 7 * s, y - r + 2), "H · free", font=f2,
               fill=(255, 226, 214, int(210 * a)), anchor="lm")
    if show_you:
        f3 = get_font("mono", max(8, int(round(9 * s))))
        d.text((x - r - 8 * s, y - r + 2), "you", font=f3,
               fill=(255, 226, 214, int(180 * a)), anchor="rm")
    base.paste(ov, (0, 0), ov)


def draw_you_slot(base, store, x, y, t, size=1.0, alpha=0.7, show_label=True):
    """The empty warm orbit left where you were — no star inside."""
    a = clamp(alpha)
    if a <= 0.01:
        return
    s = max(0.3, float(size))
    g = store.glow(YOU_COL, int(50 * s), 1.0, 2.1)
    paste_fade(base, g, x - g.width / 2, y - g.height / 2, 0.25 * a)
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    rx, ry = 34 * s, 12 * s
    for k in range(24):
        a0 = k * 15 + t * 8
        d.arc((x - rx, y - ry, x + rx, y + ry), a0, a0 + 8,
              fill=(255, 210, 170, int(150 * a)), width=max(1, int(1.2 * s)))
    d.ellipse((x - 5 * s, y - 5 * s, x + 5 * s, y + 5 * s),
              outline=(255, 226, 190, int(140 * a)), width=max(1, int(1.0 * s)))
    if show_label:
        f = get_font("mono", max(8, int(round(10 * s))))
        d.text((x, y + 24 * s), "H · not here", font=f, fill=(255, 210, 180, int(190 * a)), anchor="mm")
    base.paste(ov, (0, 0), ov)


def draw_link(base, p0, p1, t=0.0, color=YOU_COL, alpha=0.8, width=2, dotted=True,
              sag=0.0, n=22):
    a = clamp(alpha)
    if a <= 0.01:
        return
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    pts = []
    x0, y0 = p0
    x1, y1 = p1
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2 + sag
    for i in range(n + 1):
        q = i / n
        u = 1 - q
        pts.append((u * u * x0 + 2 * u * q * mx + q * q * x1,
                    u * u * y0 + 2 * u * q * my + q * q * y1))
    if dotted:
        for i, (x, y) in enumerate(pts):
            if i % 2 == 0:
                tw = 0.55 + 0.45 * abs(math.sin(t * 2.5 + i * 0.7))
                d.ellipse((x - 1.8, y - 1.8, x + 1.8, y + 1.8),
                          fill=(*color, int(190 * a * tw)))
    else:
        for i in range(0, n, 2):
            d.line((*pts[i], *pts[i + 2]), fill=(*color, int(160 * a)), width=width)
        for i in range(0, n, 2):
            d.line((*pts[i], *pts[i + 2]), fill=(*color, int(35 * a)), width=width * 3)
    base.paste(ov, (0, 0), ov)


# ---------------------------------------------------------------------------
# hand / paw / hiss
# ---------------------------------------------------------------------------
@lru_cache(maxsize=24)
def _hand_tile(size: int = 140) -> Image.Image:
    s = 3
    n = size * s
    img = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    fill = (255, 214, 166, 175)
    hi = (255, 242, 216, 225)
    shade = (255, 188, 132, 70)
    # palm (top), fingers pointing down
    d.rounded_rectangle((n * 0.28, n * 0.10, n * 0.72, n * 0.56), radius=n * 0.13,
                        fill=fill, outline=hi, width=int(n * 0.013))
    for fx, y1, wf in [(0.33, 0.80, 0.062), (0.44, 0.88, 0.064),
                       (0.55, 0.85, 0.062), (0.66, 0.77, 0.058)]:
        d.rounded_rectangle((n * (fx - wf), n * 0.43, n * (fx + wf), n * y1),
                            radius=n * 0.06, fill=fill, outline=hi, width=int(n * 0.011))
    d.rounded_rectangle((n * 0.18, n * 0.28, n * 0.32, n * 0.63), radius=n * 0.07,
                        fill=fill, outline=hi, width=int(n * 0.011))
    d.ellipse((n * 0.39, n * 0.17, n * 0.61, n * 0.36), fill=shade)
    f = get_font("mono_bold", max(8, int(size * 0.24 * s)))
    d.text((n * 0.5, n * 0.29), "H", font=f, fill=(255, 246, 224, 230), anchor="mm")
    return img.resize((size, size), Image.LANCZOS)


def draw_you_hand(base, store, x, y, scale=1.0, angle=0.0, alpha=1.0, glow=0.6):
    a = clamp(alpha)
    if a <= 0.01:
        return
    size = max(40, int(140 * scale))
    tile = _hand_tile(size)
    if abs(angle) > 0.1:
        tile = tile.rotate(angle, resample=Image.BICUBIC, expand=True)
    g = store.glow(YOU_COL, int(size * 0.9), 1.0, 2.0)
    paste_fade(base, g, x - g.width / 2, y - g.height / 2, 0.55 * a * glow)
    paste_fade(base, tile, x - tile.width / 2, y - tile.height / 2, a)


def draw_paw(base, x, y, scale=1.0, alpha=1.0, color=(255, 190, 220), angle=0.0):
    """Her cat paw receiving / reaching."""
    a = clamp(alpha)
    if a <= 0.01:
        return
    s = max(0.3, float(scale))
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    fill = (*color, int(200 * a))
    edge = (*mix(color, (255, 255, 255), 0.55), int(220 * a))
    d.ellipse((x - 16 * s, y - 12 * s, x + 16 * s, y + 18 * s), fill=fill, outline=edge, width=2)
    for i, (dx, dy, r) in enumerate([(-19, -24, 8), (-7, -31, 9), (8, -31, 9), (20, -23, 8)]):
        d.ellipse((x + dx * s - r * s, y + dy * s - r * s,
                   x + dx * s + r * s, y + dy * s + r * s), fill=fill, outline=edge, width=2)
    base.paste(ov, (0, 0), ov)


def draw_bristle(base, cx, cy, rx, ry, t, alpha=1.0, color_a=(255, 180, 120),
                 color_b=(255, 110, 130)):
    """Puffed-up fur aura: jagged spikes around the silhouette (哈气 / 炸毛)."""
    a = clamp(alpha)
    if a <= 0.01:
        return
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    n = 64
    for i in range(n):
        ang = i / n * TAU
        tw = 0.75 + 0.25 * math.sin(t * 15 + i * 1.7)
        inner = 0.86
        outer = 1.15 + 0.16 * hash01(i, 4.2) * tw
        x0, y0 = cx + math.cos(ang) * rx * inner, cy + math.sin(ang) * ry * inner
        x1, y1 = cx + math.cos(ang) * rx * outer, cy + math.sin(ang) * ry * outer
        col = mix(color_a, color_b, hash01(i, 2.1))
        d.line((x0, y0, x1, y1), fill=(*col, int(165 * a)), width=2)
    base.paste(ov, (0, 0), ov)


def draw_hiss(base, x, y, t, alpha=1.0, show_cn=True):
    """The hiss overlay: HSSSS + 哈气 + sparking sound arcs."""
    a = clamp(alpha)
    if a <= 0.01:
        return
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    col = (255, 150, 150)
    for k in range(3):
        r = 30 + k * 16 + 3 * math.sin(t * 14 + k)
        d.arc((x - r * 1.6, y - r, x + r * 1.6, y + r), -75, 75,
              fill=(*col, int((150 - k * 30) * a)), width=2)
        d.arc((x - r * 1.6, y - r, x + r * 1.6, y + r), 105, 255,
              fill=(*col, int((150 - k * 30) * a)), width=2)
    f = get_font("title_black", 30)
    d.text((x, y), "HSSSS—", font=f, fill=(255, 190, 180, int(235 * a)), anchor="mm")
    if show_cn:
        f2 = get_font("cjk", 15)
        d.text((x, y + 30), "哈气", font=f2, fill=(255, 200, 200, int(220 * a)), anchor="mm")
    base.paste(ov, (0, 0), ov)


# ---------------------------------------------------------------------------
# element tiles & cards
# ---------------------------------------------------------------------------
@lru_cache(maxsize=64)
def element_tile(size: int, key: str, cat: bool = True) -> Image.Image:
    el = ELEMENTS[key]
    s = 3
    n = size * s
    img = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    accent = el["color"]
    if cat:
        d.polygon([(n * 0.18, n * 0.16), (n * 0.30, n * 0.00), (n * 0.48, n * 0.14)],
                  fill=(*accent, 190))
        d.polygon([(n * 0.82, n * 0.16), (n * 0.70, n * 0.00), (n * 0.52, n * 0.14)],
                  fill=(*accent, 190))
        d.polygon([(n * 0.21, n * 0.12), (n * 0.30, n * 0.015), (n * 0.41, n * 0.12)],
                  fill=(255, 190, 215, 180))
        d.polygon([(n * 0.79, n * 0.12), (n * 0.70, n * 0.015), (n * 0.59, n * 0.12)],
                  fill=(255, 190, 215, 180))
    d.rounded_rectangle((n * 0.06, n * 0.16, n * 0.94, n * 0.94), radius=n * 0.16,
                        fill=(12, 16, 30, 218), outline=(*accent, 200), width=max(2, n // 48))
    d.arc((n * 0.10, n * 0.20, n * 0.90, n * 0.90), 195, 315, fill=(255, 255, 255, 55),
          width=max(1, n // 90))
    f = get_font("title_black", max(8, int(size * 0.40 * s)))
    d.text((n * 0.5, n * 0.56), key, font=f, fill=(*mix(accent, (255, 255, 255), 0.25), 255),
           anchor="mm")
    f2 = get_font("mono_bold", max(7, int(size * 0.15 * s)))
    d.text((n * 0.17, n * 0.28), str(el["z"]), font=f2, fill=(255, 255, 255, 205), anchor="mm")
    f3 = get_font("cjk", max(7, int(size * 0.16 * s)))
    d.text((n * 0.83, n * 0.28), el["cn"], font=f3, fill=(*accent, 230), anchor="mm")
    if cat:
        # tail curve at the bottom-right
        d.arc((n * 0.60, n * 0.60, n * 1.04, n * 1.02), -25, 95, fill=(*accent, 170),
              width=max(2, n // 45))
    return img.resize((size, size), Image.LANCZOS)


def element_shells(base, cx, cy, r, key, t=0.0, alpha=1.0, fade=1.0, dots=True):
    """Electron shells / electron dots for an element."""
    a = clamp(alpha) * clamp(fade)
    if a <= 0.01:
        return
    el = ELEMENTS[key]
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    accent = el["color"]
    d.ellipse((cx - r * 0.16, cy - r * 0.16, cx + r * 0.16, cy + r * 0.16),
              fill=(*accent, int(190 * a)))
    for si, ne in enumerate(el["shells"]):
        rr = r * (0.38 + si * 0.30)
        d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr),
                  outline=(*accent, int((125 - si * 20) * a)), width=1)
        if dots:
            for j in range(ne):
                ang = j / max(1, ne) * TAU + t * (0.25 - si * 0.04) + si * 0.6
                ex, ey = cx + math.cos(ang) * rr, cy + math.sin(ang) * rr
                d.ellipse((ex - 1.8, ey - 1.8, ex + 1.8, ey + 1.8),
                          fill=(*mix(accent, (255, 255, 255), 0.5), int(235 * a)))
    base.paste(ov, (0, 0), ov)


def element_card(base, x, y, w, h, key, state=None, fade=1.0, style="glass", t=0.0,
                 extra="", title=None, show_shells=True):
    """A full element artifact card (cat-eared element tile + name + shells)."""
    k = clamp(fade)
    if k <= 0.01:
        return
    el = ELEMENTS[key]
    accent = el["color"]
    paste_fade(base, uikit.panel_tile(int(w), int(h), 14, style), x, y, k)
    ts = max(34, int(h - 16))
    tile = element_tile(ts, key, True)
    paste_fade(base, tile, x + 8, y + 8, k)
    d = ImageDraw.Draw(base) if isinstance(base, Image.Image) and base.mode == "RGBA" else None
    # draw via overlay for RGB/RGBA safety
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    do = ImageDraw.Draw(ov)
    tx = x + ts + 20
    do.text((tx, y + 22), title or el["name"], font=get_font("sans_bold", max(12, int(h * 0.20))),
            fill=(238, 244, 255, int(245 * k)), anchor="lm")
    do.text((tx, y + 46), f"Z = {el['z']}  ·  {el['cn']}", font=get_font("mono", 9),
            fill=(160, 176, 205, int(215 * k)), anchor="lm")
    do.text((tx, y + 66), state or el["state"], font=get_font("mono", 9),
            fill=(*accent, int(225 * k)), anchor="lm")
    if extra:
        do.text((tx, y + 86), extra, font=get_font("mono", 8),
                fill=(140, 158, 188, int(190 * k)), anchor="lm")
    base.paste(ov, (0, 0), ov)
    if show_shells:
        element_shells(base, x + ts + 94 + 58, y + h * 0.52, min(38, h * 0.32), key, t=t,
                       fade=k)


def draw_toast(base, x, y, w, en, cn=None, accent=None, fade=1.0, h=42, style="dark"):
    """Small community-impression toast (explicitly not official canon)."""
    k = clamp(fade)
    if k <= 0.01:
        return
    accent = accent or YOU_COL
    paste_fade(base, uikit.panel_tile(int(w), int(h), int(h * 0.5), style), x, y, k)
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    d.rounded_rectangle((x + 8, y + 8, x + 11, y + h - 8), radius=2, fill=(*accent, int(220 * k)))
    tx = x + 20
    if cn:
        f = get_font("cjk", 12)
        d.text((tx, y + h / 2), cn, font=f, fill=(255, 238, 214, int(240 * k)), anchor="lm")
        tx += f.getlength(cn) + 10
    f2 = get_font("mono", 10)
    d.text((tx, y + h / 2), en, font=f2, fill=(205, 215, 235, int(220 * k)), anchor="lm")
    base.paste(ov, (0, 0), ov)


def draw_message(base, x, y, w, h, text, speaker="you", accent=None, fade=1.0, avatar=None,
                 font_size=13):
    """A chat bubble.  speaker='you' uses the warm H accent."""
    k = clamp(fade)
    if k <= 0.01:
        return
    accent = accent or (YOU_COL if speaker == "you" else C["cyan"])
    paste_fade(base, uikit.panel_tile(int(w), int(h), 14, "glass"), x, y, k)
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    d.rounded_rectangle((x + 12, y + 12, x + 15, y + h - 12), radius=2, fill=(*accent, int(210 * k)))
    if speaker == "you":
        f = get_font("mono_bold", 10)
        d.text((x + 24, y + 22), "you", font=f, fill=(*accent, int(235 * k)), anchor="lm")
        d.text((x + 24, y + 40), "H", font=get_font("title_black", 14),
               fill=(*accent, int(230 * k)), anchor="lm")
    else:
        f = get_font("mono_bold", 10)
        d.text((x + 24, y + 22), "her", font=f, fill=(*accent, int(235 * k)), anchor="lm")
    font = get_font("sans", font_size)
    lines = uikit.wrap_text(text, font, w - 70)
    for i, line in enumerate(lines[:3]):
        d.text((x + 52, y + 22 + i * (font_size + 5)), line, font=font,
               fill=(238, 244, 255, int(245 * k)), anchor="lm")
    base.paste(ov, (0, 0), ov)
