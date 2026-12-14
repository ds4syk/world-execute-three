"""Glass panels, the A-arch logo, icons and the Antigravity-style chrome."""
from __future__ import annotations

import math
from functools import lru_cache

from PIL import Image, ImageDraw

from . import config
from .fonts import get_font, text_width
from .util import clamp, gradient_color, mix

W, H = config.W, config.H
C = config.COL

PANEL_STYLES = {
    "dark":  dict(fill=(15, 19, 29, 200), border=(255, 255, 255, 40), hi=(255, 255, 255, 26)),
    "glass": dict(fill=(16, 24, 46, 158), border=(140, 190, 255, 82), hi=(180, 220, 255, 40)),
    "cyan":  dict(fill=(8, 30, 46, 166), border=(92, 225, 255, 130), hi=(160, 240, 255, 50)),
    "pink":  dict(fill=(38, 14, 42, 166), border=(255, 106, 213, 130), hi=(255, 180, 240, 45)),
    "red":   dict(fill=(52, 10, 18, 198), border=(255, 86, 100, 180), hi=(255, 140, 140, 50)),
    "light": dict(fill=(249, 250, 255, 243), border=(255, 255, 255, 0), hi=(255, 255, 255, 0)),
    "clear": dict(fill=(255, 255, 255, 10), border=(255, 255, 255, 55), hi=(255, 255, 255, 20)),
    "amber": dict(fill=(44, 30, 14, 170), border=(255, 184, 107, 130), hi=(255, 220, 170, 45)),
}


def paste_fade(base: Image.Image, tile: Image.Image, x: float, y: float, fade: float = 1.0):
    if fade >= 0.999:
        base.paste(tile, (int(round(x)), int(round(y))), tile)
    else:
        mask = tile.getchannel("A").point([int(v * fade) for v in range(256)])
        base.paste(tile, (int(round(x)), int(round(y))), mask)


def text(d: ImageDraw.ImageDraw, xy, s: str, font, fill=(255, 255, 255, 255),
         anchor: str = "la", shadow: bool = False, shadow_alpha: int = 150):
    if shadow:
        a = fill[3] if len(fill) > 3 else 255
        d.text((xy[0] + 1.5, xy[1] + 1.5), s, font=font, fill=(0, 0, 0, min(255, int(shadow_alpha * a / 255))),
               anchor=anchor)
    d.text(xy, s, font=font, fill=fill, anchor=anchor)


def tracked_text(d: ImageDraw.ImageDraw, x: float, y: float, s: str, font, fill,
                 tracking: float = 2.0, anchor: str = "l") -> float:
    """Draw letter-spaced text.  anchor: l / m (horizontal), vertical is middle."""
    total = text_width(s, font, tracking)
    if anchor == "m":
        x -= total / 2
    for ch in s:
        d.text((x, y), ch, font=font, fill=fill, anchor="lm")
        x += font.getlength(ch) + tracking
    return total


def wrap_text(s: str, font, maxw: float) -> list[str]:
    words = s.split(" ")
    rows, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if font.getlength(trial) <= maxw or not cur:
            cur = trial
        else:
            rows.append(cur)
            cur = w
    if cur:
        rows.append(cur)
    return rows


# --- panels ------------------------------------------------------------------
@lru_cache(maxsize=128)
def panel_tile(w: int, h: int, radius: int = 18, style: str = "dark") -> Image.Image:
    st = PANEL_STYLES[style]
    s = 2
    img = Image.new("RGBA", (w * s, h * s), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    r = radius * s
    d.rounded_rectangle((0, 0, w * s - 1, h * s - 1), radius=r, fill=st["fill"],
                        outline=st["border"], width=max(1, s))
    if st["hi"][3] > 0:
        d.arc((s, s, w * s - 1 - s, h * s - 1 - s), 180, 300, fill=st["hi"], width=max(1, s))
        d.line((r, s + 1, w * s - r, s + 1), fill=st["hi"], width=1)
    img = img.resize((w, h), Image.LANCZOS)
    return img


def panel(base: Image.Image, x: float, y: float, w: int, h: int, style: str = "dark",
          radius: int = 18, fade: float = 1.0):
    paste_fade(base, panel_tile(int(w), int(h), int(radius), style), x, y, fade)


# --- logo --------------------------------------------------------------------
LOGO_STYLES = {
    "white": ((238, 244, 255), (238, 244, 255)),
    "cyan": (C["cyan"], C["cyan"]),
    "pink": (C["pink"], C["pink"]),
    "rainbow": (None, None),
    "dim": ((150, 160, 185), (150, 160, 185)),
    "amber": (C["amber"], C["amber"]),
}
RAINBOW = [(92, 225, 255), (79, 125, 255), (139, 92, 246), (255, 106, 213), (255, 184, 107)]


def _arch_points(n: int = 64):
    """Smooth A-arch path: left foot → rounded apex → right foot."""
    import numpy as _np
    p0 = (0.115, 0.855)
    p1 = (0.30, 0.30)
    p2 = (0.465, 0.185)
    p3 = (0.5, 0.135)
    p4 = (0.535, 0.185)
    p5 = (0.70, 0.30)
    p6 = (0.885, 0.855)

    def quad(a, b, c, k):
        u = 1 - k
        return (u * u * a[0] + 2 * u * k * b[0] + k * k * c[0],
                u * u * a[1] + 2 * u * k * b[1] + k * k * c[1])

    left = [quad(p0, p1, p2, k) for k in _np.linspace(0, 1, n // 3)]
    top = [quad(p2, p3, p4, k) for k in _np.linspace(0, 1, n // 6)]
    right = [quad(p4, p5, p6, k) for k in _np.linspace(0, 1, n // 3)]
    return left + top + right


def logo_color(style: str, frac: float):
    if style == "rainbow":
        return gradient_color([(0.0, RAINBOW[0]), (0.25, RAINBOW[1]), (0.5, RAINBOW[2]),
                               (0.72, RAINBOW[3]), (1.0, RAINBOW[4])], frac)
    return LOGO_STYLES[style][0]


@lru_cache(maxsize=64)
def logo_tile(size: int, style: str = "white") -> Image.Image:
    s = 3
    n = size * s
    img = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    pts = [(x * n, y * n) for x, y in _arch_points()]
    width = max(2, int(round(0.095 * n)))
    r = width / 2
    for i in range(len(pts) - 1):
        col = logo_color(style, pts[i][0] / n)
        d.line((pts[i], pts[i + 1]), fill=(*col, 255), width=width)
        d.ellipse((pts[i][0] - r, pts[i][1] - r, pts[i][0] + r, pts[i][1] + r), fill=(*col, 255))
    col = logo_color(style, pts[-1][0] / n)
    d.ellipse((pts[-1][0] - r, pts[-1][1] - r, pts[-1][0] + r, pts[-1][1] + r), fill=(*col, 255))
    return img.resize((size, size), Image.LANCZOS)


def draw_logo(base: Image.Image, store, cx: float, cy: float, size: int, style: str = "white",
              alpha: float = 1.0, glow: float = 0.6):
    if glow > 0:
        col = C["purple"] if style in ("white", "rainbow", "dim") else LOGO_STYLES[style][0]
        r = int(size * 0.85)
        g = store.glow(col, r, alpha=min(1.0, glow * 0.65), power=2.0)
        paste_fade(base, g, cx - r, cy - r, alpha)
    tile = logo_tile(int(size), style)
    paste_fade(base, tile, cx - size / 2, cy - size / 2, alpha)


# --- icons --------------------------------------------------------------------
@lru_cache(maxsize=128)
def icon_tile(kind: str, size: int = 18, color=(200, 210, 230), alpha: int = 220) -> Image.Image:
    s = 4
    n = size * s
    img = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    col = (*color, alpha)
    w = max(2, int(1.6 * s))
    if kind == "files":
        d.rounded_rectangle((n * 0.28, n * 0.16, n * 0.86, n * 0.84), radius=n * 0.06,
                            outline=col, width=w)
        d.line((n * 0.42, n * 0.16, n * 0.42, n * 0.06, n * 0.66, n * 0.06, n * 0.66, n * 0.16),
               fill=col, width=w)
    elif kind == "search":
        d.ellipse((n * 0.16, n * 0.12, n * 0.68, n * 0.64), outline=col, width=w)
        d.line((n * 0.60, n * 0.58, n * 0.88, n * 0.86), fill=col, width=w)
    elif kind == "branch":
        d.ellipse((n * 0.16, n * 0.1, n * 0.36, n * 0.3), outline=col, width=w)
        d.ellipse((n * 0.16, n * 0.68, n * 0.36, n * 0.88), outline=col, width=w)
        d.ellipse((n * 0.64, n * 0.36, n * 0.84, n * 0.56), outline=col, width=w)
        d.line((n * 0.26, n * 0.3, n * 0.26, n * 0.68), fill=col, width=w)
        d.line((n * 0.26, n * 0.48, n * 0.64, n * 0.46), fill=col, width=w)
    elif kind == "run":
        d.polygon([(n * 0.32, n * 0.18), (n * 0.82, n * 0.5), (n * 0.32, n * 0.82)], outline=col)
        d.line([(n * 0.32, n * 0.18), (n * 0.82, n * 0.5), (n * 0.32, n * 0.82), (n * 0.32, n * 0.18)],
               fill=col, width=w)
    elif kind == "extensions":
        for i in range(2):
            for j in range(2):
                x = n * (0.16 + i * 0.38)
                y = n * (0.16 + j * 0.38)
                d.rounded_rectangle((x, y, x + n * 0.28, y + n * 0.28), radius=n * 0.04,
                                    outline=col, width=w)
    elif kind == "chat":
        d.rounded_rectangle((n * 0.12, n * 0.16, n * 0.88, n * 0.68), radius=n * 0.14,
                            outline=col, width=w)
        d.polygon([(n * 0.28, n * 0.68), (n * 0.28, n * 0.88), (n * 0.5, n * 0.68)], outline=col)
        d.line([(n * 0.28, n * 0.68), (n * 0.28, n * 0.88), (n * 0.5, n * 0.68)], fill=col, width=w)
    elif kind == "gear":
        d.ellipse((n * 0.32, n * 0.32, n * 0.68, n * 0.68), outline=col, width=w)
        d.ellipse((n * 0.44, n * 0.44, n * 0.56, n * 0.56), fill=col)
        for k in range(8):
            a = k * math.pi / 4
            d.line((n * 0.5 + math.cos(a) * n * 0.24, n * 0.5 + math.sin(a) * n * 0.24,
                    n * 0.5 + math.cos(a) * n * 0.40, n * 0.5 + math.sin(a) * n * 0.40),
                   fill=col, width=w)
    elif kind == "plus":
        d.line((n * 0.5, n * 0.2, n * 0.5, n * 0.8), fill=col, width=w)
        d.line((n * 0.2, n * 0.5, n * 0.8, n * 0.5), fill=col, width=w)
    elif kind == "send":
        d.line([(n * 0.18, n * 0.5), (n * 0.82, n * 0.5)], fill=col, width=w)
        d.line([(n * 0.58, n * 0.26), (n * 0.82, n * 0.5), (n * 0.58, n * 0.74)], fill=col, width=w)
    elif kind == "check":
        d.line([(n * 0.18, n * 0.52), (n * 0.42, n * 0.76), (n * 0.84, n * 0.24)], fill=col, width=w + 1)
    elif kind == "warning":
        d.polygon([(n * 0.5, n * 0.12), (n * 0.92, n * 0.86), (n * 0.08, n * 0.86)], outline=col)
        d.line([(n * 0.5, n * 0.12), (n * 0.92, n * 0.86), (n * 0.08, n * 0.86), (n * 0.5, n * 0.12)],
               fill=col, width=w)
        d.line((n * 0.5, n * 0.38, n * 0.5, n * 0.62), fill=col, width=w)
        d.ellipse((n * 0.46, n * 0.7, n * 0.54, n * 0.78), fill=col)
    elif kind == "mic":
        d.rounded_rectangle((n * 0.38, n * 0.12, n * 0.62, n * 0.62), radius=n * 0.12,
                            outline=col, width=w)
        d.arc((n * 0.24, n * 0.34, n * 0.76, n * 0.72), 0, 180, fill=col, width=w)
        d.line((n * 0.5, n * 0.72, n * 0.5, n * 0.88), fill=col, width=w)
    return img.resize((size, size), Image.LANCZOS)


def paste_icon(base: Image.Image, kind: str, x: float, y: float, size: int = 18,
               color=(200, 210, 230), alpha: int = 220, fade: float = 1.0):
    paste_fade(base, icon_tile(kind, size, tuple(color), alpha), x, y, fade)


# --- Antigravity chrome -------------------------------------------------------
def menu_bar(d: ImageDraw.ImageDraw, alpha: float = 1.0, title: str = "world — Antigravity"):
    d.rectangle((0, 0, W, 30), fill=(9, 11, 17, int(214 * alpha)))
    d.line((0, 30, W, 30), fill=(255, 255, 255, int(22 * alpha)), width=1)
    font = get_font("sans", 12)
    x = 46.0
    for item in ["File", "Edit", "Selection", "View", "Go", "Run", "Terminal", "Help"]:
        d.text((x, 15), item, font=font, fill=(205, 212, 228, int(215 * alpha)), anchor="lm")
        x += font.getlength(item) + 19
    d.text((W / 2, 15), title, font=get_font("sans", 12),
           fill=(210, 216, 230, int(190 * alpha)), anchor="mm")
    for i, glyph in enumerate(("–", "□", "×")):
        d.text((W - 66 + i * 22, 15), glyph, font=get_font("sans", 13),
               fill=(190, 198, 214, int(150 * alpha)), anchor="mm")


def chrome(base: Image.Image, alpha: float = 1.0, menu: bool = True, activity: bool = True,
           panel: bool = False, t: float = 0.0, input_text: str | None = None):
    """Draw the persistent Antigravity window chrome onto ``base``."""
    if alpha <= 0.01:
        return
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    if menu:
        menu_bar(d, alpha)
    if activity:
        d.rectangle((0, 30, 40, H), fill=(11, 13, 19, int(185 * alpha)))
        d.line((40, 30, 40, H), fill=(255, 255, 255, int(18 * alpha)), width=1)
        for kind, y, act in [("files", 62, False), ("search", 104, False), ("branch", 146, False),
                             ("run", 188, False), ("extensions", 230, False), ("chat", 272, True)]:
            if act:
                d.rectangle((0, y - 4, 2, y + 24), fill=(*C["cyan"], int(210 * alpha)))
            icon = icon_tile(kind, 20, (170, 182, 205), int(190 * alpha))
            paste_fade(ov, icon, 10, y, alpha)
        icon = icon_tile("gear", 18, (140, 152, 175), 150)
        paste_fade(ov, icon, 11, H - 44, alpha)
    if panel:
        agent_panel(ov, 1006, 44, 258, 380, t=t, input_text=input_text, fade=alpha)
    base.paste(ov, (0, 0), ov)


def agent_panel(ov: Image.Image, x: int, y: int, w: int, h: int, t: float = 0.0,
                input_text: str | None = None, fade: float = 1.0,
                title: str = "Welcome back, Alex.", model: str = "Gemini 4 Argon Medium",
                project: str = "world", status: str | None = None):
    d = ImageDraw.Draw(ov)
    paste_fade(ov, panel_tile(w, h, 18, "dark"), x, y, fade)
    # little top row icons
    for i, kind in enumerate(("files", "search")):
        icon = icon_tile(kind, 14, (150, 160, 182), int(160 * fade))
        paste_fade(ov, icon, x + 16 + i * 22, y + 12, fade)
    icon = icon_tile("plus", 14, (160, 170, 192), int(170 * fade))
    paste_fade(ov, icon, x + w - 62, y + 12, fade)
    # logo
    tile = logo_tile(72, "white")
    paste_fade(ov, tile, x + w / 2 - 36, y + 70, fade)
    d.text((x + w / 2, y + 176), title, font=get_font("sans", 21),
           fill=(236, 240, 250, int(255 * fade)), anchor="mm")
    d.text((x + w / 2, y + 202), "world.execute(me); · zero-g session",
           font=get_font("sans", 10.5), fill=(150, 160, 182, int(210 * fade)), anchor="mm")
    # input box
    bx, by, bw, bh = x + 12, y + h - 150, w - 24, 82
    paste_fade(ov, panel_tile(bw, bh, 12, "clear"), bx, by, fade)
    d.text((bx + 14, by + 20), "Ask anything, @ to mention, / for actions",
           font=get_font("sans", 9.5), fill=(155, 165, 186, int(220 * fade)), anchor="lm")
    typed = input_text or ""
    if typed:
        font = get_font("sans_bold", 13)
        d.text((bx + 14, by + 44), typed, font=font, fill=(238, 244, 255, int(250 * fade)), anchor="lm")
        tw = font.getlength(typed)
        if int(t * 3) % 2 == 0:
            d.rectangle((bx + 16 + tw, by + 34, bx + 18 + tw, by + 54), fill=(*C["cyan"], int(230 * fade)))
    d.text((bx + 38, by + 68), model, font=get_font("sans", 10.5),
           fill=(170, 178, 198, int(220 * fade)), anchor="lm")
    d.text((bx + 14, by + 68), "+", font=get_font("sans", 14), fill=(170, 178, 198, int(220 * fade)),
           anchor="lm")
    d.ellipse((bx + bw - 34, by + 54, bx + bw - 12, by + 76), fill=(42, 46, 58, int(230 * fade)))
    send = icon_tile("send", 14, (225, 232, 245), int(220 * fade))
    paste_fade(ov, send, bx + bw - 30, by + 58, fade)
    # footer row
    d.text((x + 18, y + h - 30), "Code with Agent   Ctrl+L", font=get_font("sans", 10.5),
           fill=(150, 160, 182, int(210 * fade)), anchor="lm")
    if status:
        d.text((x + w - 18, y + h - 30), status, font=get_font("mono", 9.5),
               fill=(*C["cyan"], int(220 * fade)), anchor="rm")


# --- reusable cards -----------------------------------------------------------
def task_card(ov: Image.Image, x: float, y: float, w: int, h: int, title: str, sub: str,
              status: str = "running", accent=None, progress: float = 0.5, t: float = 0.0,
              fade: float = 1.0, card_style: str | None = None, extra: str = "",
              icon: str | None = None):
    accent = accent or C["cyan"]
    style = card_style or ("dark" if status != "error" else "red")
    d = ImageDraw.Draw(ov)
    paste_fade(ov, panel_tile(w, h, 14, style), x, y, fade)
    if icon:
        tile = icon_tile(icon, 18, accent, int(230 * fade))
        paste_fade(ov, tile, x + 14, y + 12, fade)
        tx = x + 40
    else:
        tx = x + 16
    d.text((tx, y + h * 0.30), title, font=get_font("sans_bold", 14),
           fill=(238, 242, 252, int(250 * fade)), anchor="lm")
    # status dot
    dot_col = {"running": C["cyan"], "done": C["green"], "error": C["red"],
               "idle": (130, 140, 160), "offline": (110, 116, 130)}.get(status, accent)
    if status == "running":
        pulse = 0.55 + 0.45 * math.sin(t * 7.0)
        dr = 3.5 + 1.6 * pulse
    else:
        dr = 4
    d.ellipse((x + w - 26 - dr, y + h * 0.30 - dr, x + w - 26 + dr, y + h * 0.30 + dr),
              fill=(*dot_col, int(230 * fade)))
    d.text((x + 16, y + h * 0.55), sub, font=get_font("mono", 9.5),
           fill=(150, 162, 186, int(220 * fade)), anchor="lm")
    if extra:
        d.text((x + w - 16, y + h * 0.55), extra, font=get_font("mono", 9.5),
               fill=(*accent, int(220 * fade)), anchor="rm")
    # progress bar
    by = y + h - 16
    d.rounded_rectangle((x + 16, by, x + w - 16, by + 4), radius=2, fill=(255, 255, 255, int(28 * fade)))
    p = clamp(progress)
    if p > 0.01:
        d.rounded_rectangle((x + 16, by, x + 16 + (w - 32) * p, by + 4), radius=2,
                            fill=(*accent, int(225 * fade)))


def toggle(ov: Image.Image, x: float, y: float, w: float, h: float, on: bool, label_on: str,
           label_off: str, accent=None, fade: float = 1.0, t: float = 0.0):
    accent = accent or C["cyan"]
    d = ImageDraw.Draw(ov)
    d.rounded_rectangle((x, y, x + w, y + h), radius=h / 2,
                        fill=(255, 255, 255, int(18 * fade)), outline=(255, 255, 255, int(80 * fade)), width=1)
    font = get_font("sans_bold", int(h * 0.42))
    left = label_off
    right = label_on
    if on:
        d.rounded_rectangle((x + w / 2, y + 3, x + w - 3, y + h - 3), radius=(h - 6) / 2,
                            fill=(*accent, int(200 * fade)))
    else:
        d.rounded_rectangle((x + 3, y + 3, x + w / 2, y + h - 3), radius=(h - 6) / 2,
                            fill=(*accent, int(160 * fade)))
    d.text((x + w * 0.25, y + h / 2), left, font=font, fill=(240, 244, 255, int(230 * fade)), anchor="mm")
    d.text((x + w * 0.75, y + h / 2), right, font=font, fill=(240, 244, 255, int(230 * fade)), anchor="mm")


def progress_ring(ov: Image.Image, cx: float, cy: float, r: float, value: float,
                  color=None, width: int = 5, bg_alpha: int = 60, fade: float = 1.0,
                  label: str | None = None, label_font_size: int = 22, t: float = 0.0):
    color = color or C["cyan"]
    d = ImageDraw.Draw(ov)
    box = (cx - r, cy - r, cx + r, cy + r)
    d.arc(box, 0, 360, fill=(255, 255, 255, int(bg_alpha * fade)), width=width)
    d.arc(box, -90, -90 + 360 * clamp(value), fill=(*color, int(240 * fade)), width=width + 1)
    a0 = -90 + 360 * clamp(value)
    d.ellipse((cx + (r) * math.cos(math.radians(a0)) - 4, cy + (r) * math.sin(math.radians(a0)) - 4,
               cx + (r) * math.cos(math.radians(a0)) + 4, cy + (r) * math.sin(math.radians(a0)) + 4),
              fill=(*mix(color, (255, 255, 255), 0.6), int(240 * fade)))
    if label is not None:
        d.text((cx, cy), label, font=get_font("sans_bold", label_font_size),
               fill=(240, 244, 255, int(240 * fade)), anchor="mm")


def seg_bar(d: ImageDraw.ImageDraw, x: float, y: float, w: float, h: float, values,
            color_a=None, color_b=None, alpha: float = 1.0, gap: float = 2):
    color_a = color_a or C["cyan"]
    color_b = color_b or C["pink"]
    n = len(values)
    step = (w + gap) / max(1, n)
    for i, v in enumerate(values):
        v = clamp(float(v))
        col = mix(color_a, color_b, i / max(1, n - 1))
        bx = x + i * step
        d.rounded_rectangle((bx, y + h * (1 - v), bx + step - gap, y + h), radius=1.5,
                            fill=(*col, int(210 * alpha)))
