"""Scene choreography for the zero-g Antigravity cut.

Every scene is a pure function of song time ``t`` (plus the shared audio
features sampled at ``t``).  No state is carried between frames.
"""
from __future__ import annotations

import math
from functools import lru_cache

import numpy as np
from PIL import Image, ImageDraw

from . import config, uikit
from . import chara
from .scenes_extra import ExtraScenes
from .scenes_extra2 import ExtraScenes2
from .rev2a import Rev2A
from .rev2b import Rev2B
from .rev2c import Rev2C
from .chara import draw_constellation, draw_person, star4, warped
from .fonts import get_font, text_width
from .util import (TAU, bezier, clamp, ease_back, ease_in_out, ease_out, gradient_color,
                   hash01, lerp, mix, smoothstep)

W, H = config.W, config.H
C = config.COL
GRAD = [(0.0, C["cyan"]), (0.35, C["blue"]), (0.58, C["purple"]), (0.82, C["pink"]), (1.0, C["amber"])]
GRAD2 = [(0.0, C["cyan"]), (0.5, C["purple"]), (1.0, C["pink"])]
STAR_COLS = [(236, 242, 255), (168, 200, 255), (255, 198, 238), (255, 234, 204)]
BLOB_POS = [
    (250, 180, 380, 54, 40, 0.15, 0.11, 0.35),
    (1050, 250, 420, 70, 50, 0.12, 0.10, 2.0),
    (620, 560, 460, 80, 40, 0.09, 0.13, 4.1),
    (840, 520, 320, 46, 36, 0.18, 0.14, 5.2),
]
THEME_BLOB_COLORS = {
    "deep": [C["cyan"], C["blue"], C["purple"], C["pink"]],
    "violet": [C["purple"], C["blue"], C["pink"], C["cyan"]],
    "rose": [C["pink"], C["purple"], C["amber"], C["cyan"]],
    "ember": [C["red"], C["amber"], C["purple"], (255, 120, 90)],
    "mono": [(120, 150, 200), (90, 100, 140), (70, 80, 110), (110, 120, 150)],
    "dawn": [C["amber"], C["pink"], C["purple"], C["cyan"]],
    "teal": [C["cyan"], (60, 180, 200), C["blue"], C["purple"]],
}


# ---------------------------------------------------------------------------
def paste_fade(base, tile, x, y, fade=1.0):
    uikit.paste_fade(base, tile, x, y, fade)


def blackout(base, alpha):
    """Darken an RGB frame by ``alpha`` (0..1)."""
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
    total = text_width(text, font, tracking)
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


class World(Rev2C, Rev2B, Rev2A, ExtraScenes2, ExtraScenes):
    def __init__(self):
        from .assets import AssetStore
        from .lyrics import LyricRenderer
        self.store = AssetStore()
        self.lyrics = LyricRenderer(self.store)
        self.blobs = {k: self._make_blobs(k) for k in THEME_BLOB_COLORS}
        self.timing = self.store.timing
        self._hooks = {}

    @staticmethod
    def _make_blobs(theme):
        cols = THEME_BLOB_COLORS[theme]
        out = []
        for i, (x, y, r, ax, ay, sx, sy, ph) in enumerate(BLOB_POS):
            out.append({"x": x, "y": y, "r": r, "ax": ax, "ay": ay, "sx": sx, "sy": sy,
                        "ph": ph, "color": cols[i % len(cols)], "a": 0.55})
        return out

    # ---- sky --------------------------------------------------------------
    def sky(self, base, t, f, theme="deep", intensity=1.0, aurora=0.65, constellations=0.3,
            zoom=1.0, cam=(0.0, 0.0), blob=1.0, star_density=1.0, bright=True):
        st = self.store
        base.paste(st.sky_bases[theme], (0, 0))
        loud = f.loud
        kick = f.kick_env
        flux = f.flux_env
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        if blob > 0:
            for bl in self.blobs[theme]:
                x = bl["x"] + bl["ax"] * math.sin(t * bl["sx"] + bl["ph"])
                y = bl["y"] + bl["ay"] * math.cos(t * bl["sy"] + bl["ph"] * 1.7)
                a = clamp(bl["a"] * blob * intensity * (0.55 + 0.60 * loud) * (1.0 + 0.18 * kick))
                g = st.glow(bl["color"], bl["r"], 1.0, 1.9)
                paste_fade(ov, g, x - bl["r"], y - bl["r"], a)
        if aurora > 0:
            for i in range(2):
                tile = st.aurora_tiles[i]
                xoff = int(80 * math.sin(t * 0.10 + i * 1.9)) - 60
                yoff = 70 + i * 150 + int(18 * math.sin(t * 0.19 + i))
                paste_fade(ov, tile, xoff, yoff, clamp(aurora * (0.55 + 0.35 * intensity)))
        if bright:
            for (bx, by, r, col, ph) in st.stars["bright"]:
                tw = 0.35 + 0.30 * math.sin(t * 0.9 + ph)
                g = st.glow(col, r, 1.0, 1.8)
                paste_fade(ov, g, bx - r, by - r, clamp((0.30 + tw) * (0.55 + 0.55 * intensity) * (0.8 + 0.35 * flux)))
        if constellations > 0:
            for grp in st.sky_const:
                a = constellations * (0.55 + 0.35 * math.sin(t * 0.6 + grp["phase"]))
                pts = grp["pts"]
                for i, j in grp["edges"]:
                    col = gradient_color(GRAD2, pts[i][0] / W)
                    d = ImageDraw.Draw(ov)
                    d.line((*pts[i], *pts[j]), fill=(*col, int(100 * a)), width=1)
                d = ImageDraw.Draw(ov)
                for i, (px, py) in enumerate(pts):
                    tw = 0.5 + 0.5 * math.sin(t * 2.4 + i * 1.1)
                    d.ellipse((px - 1.4, py - 1.4, px + 1.4, py + 1.4),
                              fill=(240, 246, 255, int(220 * a * tw)))
        # a few deterministic shooting stars
        if star_density > 0.05:
            for i in range(3):
                period = 5.5 + i * 2.1
                local = ((t + i * 1.7) % period) / period
                if local < 0.10:
                    k = local / 0.10
                    x0 = 220 + i * 260 + (t * 80 % 400)
                    y0 = 110 + i * 70
                    x = x0 + k * 190
                    y = y0 + k * 70
                    d = ImageDraw.Draw(ov)
                    for j in range(4):
                        a = (1 - k) * (1 - j / 4) * (90 + 130 * flux)
                        d.line((x - j * 14, y - j * 5.2, x - (j + 1) * 14, y - (j + 1) * 5.2),
                               fill=(240, 248, 255, int(a)), width=2)
        base.paste(ov, (0, 0), ov)
        # crisp multi-layer stars
        d = ImageDraw.Draw(base)
        cx, cy = W / 2, H / 2
        for li, layer in enumerate(st.stars["layers"]):
            parallax = 0.30 + 0.30 * li
            for si, (x0, y0, size, br, ph, rate, ci) in enumerate(layer):
                if star_density < 0.999 and (si * 37 % 100) / 100.0 > star_density:
                    continue
                x = (x0 - cx) * zoom + cx + cam[0] * parallax
                y = (y0 - cy) * zoom + cy + cam[1] * parallax
                if x < -3 or x > W + 3 or y < -3 or y > H + 3:
                    continue
                tw = 0.55 + 0.45 * math.sin(t * rate * 2.1 + ph)
                b = clamp(br * (0.55 + 0.45 * tw) * (0.72 + 0.5 * loud) * (0.55 + 0.45 * intensity))
                col = STAR_COLS[ci]
                fill = (int(col[0] * b), int(col[1] * b), int(col[2] * b))
                s = size * (0.9 + 0.2 * li)
                if s <= 1.05:
                    d.point((x, y), fill=fill)
                else:
                    d.ellipse((x - s, y - s, x + s, y + s), fill=fill)

    # ---- generic drawing helpers -----------------------------------------
    def draw_origin_star(self, base, cx, cy, r, t, alpha=1.0, color=(210, 235, 255)):
        g = self.store.glow(color, int(r * 3.4), 1.0, 2.0)
        paste_fade(base, g, cx - g.width / 2, cy - g.height / 2, 0.8 * alpha)
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        pulse = 0.8 + 0.2 * math.sin(t * 3.0)
        star4(d, cx, cy, r * pulse, (255, 255, 255, int(250 * alpha)), 0.22)
        star4(d, cx, cy, r * 0.45 * pulse, (255, 255, 255, int(255 * alpha)), 0.5)
        base.paste(ov, (0, 0), ov)

    def draw_planet(self, base, t, f, cx, cy, R, accent=None, alpha=1.0, spin=0.8,
                    tilt=0.36, wire=True, marks=True):
        accent = accent or C["cyan"]
        st = self.store
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        g = st.glow(accent, int(R * 1.9), 1.0, 1.9)
        paste_fade(ov, g, cx - g.width / 2, cy - g.height / 2, clamp(0.65 * alpha))
        d = ImageDraw.Draw(ov)
        d.ellipse((cx - R, cy - R, cx + R, cy + R), fill=(7, 13, 30, int(215 * alpha)),
                  outline=(*accent, int(190 * alpha)), width=2)
        d.ellipse((cx - R * 0.86, cy - R * 0.86, cx + R * 0.86, cy + R * 0.86),
                  outline=(*mix(accent, (255, 255, 255), 0.45), int(70 * alpha)), width=1)
        # glass highlight
        g2 = st.glow((220, 240, 255), int(R * 0.55), 1.0, 2.4)
        paste_fade(ov, g2, int(cx - R * 0.60 - g2.width / 2), int(cy - R * 0.62 - g2.height / 2),
                   clamp(0.35 * alpha))
        if wire:
            ct, stt = math.cos(tilt), math.sin(tilt)
            segs = []

            def proj(x, y, z):
                y2 = y * ct - z * stt
                z2 = y * stt + z * ct
                return cx + x * R, cy - y2 * R, z2

            # meridians
            for m in range(8):
                lon = m * math.pi / 8 + t * spin
                prev = None
                for lat in np.linspace(-1.35, 1.35, 19):
                    cl = math.cos(lat)
                    p = proj(cl * math.sin(lon), math.sin(lat), cl * math.cos(lon))
                    if prev is not None and (p[2] > -0.05 or prev[2] > -0.05):
                        segs.append((prev, p))
                    prev = p
            # parallels
            for lat in (-1.0, -0.5, 0.0, 0.5, 1.0):
                cl = math.cos(lat)
                prev = None
                for lon in np.linspace(0, TAU, 33):
                    p = proj(cl * math.sin(lon), math.sin(lat), cl * math.cos(lon))
                    if prev is not None and (p[2] > -0.05 or prev[2] > -0.05):
                        segs.append((prev, p))
                    prev = p
            for p0, p1 in segs:
                zavg = (p0[2] + p1[2]) * 0.5
                a = clamp(0.35 + 0.55 * max(0.0, zavg)) * (0.9 if zavg > 0 else 0.35)
                d.line((p0[0], p0[1], p1[0], p1[1]),
                       fill=(*mix(accent, (255, 255, 255), 0.35), int(135 * a * alpha)), width=1)
        if marks:
            for i in range(7):
                ang = i * 2.1 + t * 0.3
                rr = R * (0.25 + 0.55 * hash01(i, 3.1))
                px = cx + math.cos(ang) * rr
                py = cy + math.sin(ang * 1.3) * rr * 0.9
                tw = 0.5 + 0.5 * math.sin(t * 3.3 + i * 1.9)
                d.ellipse((px - 1.5, py - 1.5, px + 1.5, py + 1.5),
                          fill=(255, 255, 255, int(180 * tw * alpha)))
        base.paste(ov, (0, 0), ov)

    def draw_orbit(self, base, cx, cy, rx, ry, color=None, alpha=0.6, t=0.0, width=1, arcs=3,
                   speed=40.0, dash=False):
        color = color or C["cyan"]
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        box = (cx - rx, cy - ry, cx + rx, cy + ry)
        if dash:
            for k in range(48):
                a0 = k * 7.5
                if (k + int(t * 8)) % 2 == 0:
                    d.arc(box, a0, a0 + 4.5, fill=(*color, int(120 * alpha)), width=width)
        else:
            d.ellipse(box, outline=(*color, int(90 * alpha)), width=width)
        for k in range(arcs):
            a0 = (t * speed + k * 360 / arcs) % 360
            d.arc(box, a0, a0 + 42, fill=(*mix(color, (255, 255, 255), 0.45), int(220 * alpha)),
                  width=width + 1)
        base.paste(ov, (0, 0), ov)

    def draw_warp_streaks(self, base, t, origin=(640, 360), n=70, speed=1.0, alpha=1.0,
                          color_a=None, color_b=None, direction=1.0, inner=60, outer=760,
                          seed=0.0):
        color_a = color_a or C["cyan"]
        color_b = color_b or C["pink"]
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        cx, cy = origin
        for i in range(n):
            ang = hash01(i * 3.1, 4.4 + seed) * TAU
            ph = (hash01(i * 1.7, 9.9 + seed) + t * speed * direction * (0.10 + 0.25 * hash01(i, 2.2))) % 1.0
            r0 = inner + (ph ** 1.6) * outer
            ln = 8 + ph * 90
            r1 = r0 + ln
            ca, sa = math.cos(ang), math.sin(ang)
            col = mix(color_a, color_b, hash01(i, 7.3))
            a = int(clamp(alpha * (0.14 + 0.5 * ph)))
            if a < 4:
                continue
            d.line((cx + ca * r0, cy + sa * r0, cx + ca * r1, cy + sa * r1),
                   fill=(*col, a), width=1 + (ph > 0.75))
        base.paste(ov, (0, 0), ov)

    def draw_dust(self, base, t, n=80, seed=0.0, speed=1.0, color_a=None, color_b=None,
                  alpha=1.0, region=(0, 0, W, H), drift=12.0):
        color_a = color_a or (190, 220, 255)
        color_b = color_b or (255, 190, 240)
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        x0, y0, x1, y1 = region
        for i in range(n):
            bx = x0 + hash01(i * 2.3, 1.0 + seed) * (x1 - x0)
            by = y0 + hash01(i * 4.7, 4.0 + seed) * (y1 - y0)
            x = bx + drift * math.sin(t * 0.4 * speed + i)
            y = (by + t * drift * 0.5 * speed) % max(1.0, (y1 - y0)) + y0
            r = 0.6 + 1.6 * hash01(i, 6.0 + seed)
            col = mix(color_a, color_b, hash01(i, 8.0 + seed))
            tw = 0.4 + 0.6 * abs(math.sin(t * 1.1 + i * 1.7))
            d.ellipse((x - r, y - r, x + r, y + r), fill=(*col, int(clamp(alpha * tw * 160))))
        base.paste(ov, (0, 0), ov)

    def code_panel(self, ov, x, y, w, h, filename="geometry.ts", lines=None, highlight=-1,
                   fade=1.0, t=0.0, style="glass", font_size=11):
        d = ImageDraw.Draw(ov)
        paste_fade(ov, uikit.panel_tile(w, h, 14, style), x, y, fade)
        d.text((x + 14, y + 16), filename, font=get_font("mono_bold", 10),
               fill=(170, 185, 210, int(220 * fade)), anchor="lm")
        for i, kind in enumerate(("files", "search")):
            pass
        lines = lines or []
        lh = font_size + 8
        for i, ln in enumerate(lines):
            if y + 40 + i * lh > y + h - 8:
                break
            col = (140, 155, 180, int(185 * fade))
            if i == highlight:
                d.rounded_rectangle((x + 8, y + 40 + i * lh - lh / 2 + 1, x + w - 8, y + 40 + i * lh + lh / 2 - 1),
                                    radius=4, fill=(*C["cyan"], int(34 * fade)))
                col = (238, 246, 255, int(245 * fade))
            else:
                # naive syntax colouring for a few tokens
                if ln.strip().startswith(("//", "#")):
                    col = (120, 140, 160, int(190 * fade))
                elif "const " in ln or "let " in ln:
                    col = (170, 210, 255, int(215 * fade))
            d.text((x + 18, y + 40 + i * lh), f"{i + 1:>2}", font=get_font("mono", font_size - 2),
                   fill=(95, 110, 135, int(170 * fade)), anchor="lm")
            d.text((x + 42, y + 40 + i * lh), ln, font=get_font("mono", font_size),
                   fill=col, anchor="lm")
        base = None

    # ---- main entry --------------------------------------------------------
    def render(self, t: float) -> Image.Image:
        f = self.store.features.at(t)
        base = Image.new("RGB", (W, H), (0, 0, 0))
        name = config.scene_at(t)
        getattr(self, f"scene_{name}")(base, t, f)
        # global end fade
        if t > config.DURATION - 0.55:
            blackout(base, smoothstep(config.DURATION - 0.55, config.DURATION, t) * 0.92)
        self.lyrics.draw(base, t)
        return base

    # ======================================================================
    # 0 – 16 s : cold boot → light new-chat card → dark IDE → "create a world"
    #            → constellation → full art → title
    # ======================================================================
    def _v1_scene_boot(self, base, t, f):
        st = self.store
        if t < 1.25:
            d = ImageDraw.Draw(base)
            p = smoothstep(0.0, 0.75, t)
            self.draw_origin_star(base, 640, 300, 3.2 + 2.0 * p, t, alpha=p)
            ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            dd = ImageDraw.Draw(ov)
            a = int(200 * smoothstep(0.5, 1.1, t))
            dd.text((640, 470), "COLD BOOT  ·  ZERO-G SESSION", font=get_font("mono", 11),
                    fill=(150, 175, 215, a), anchor="mm")
            dd.text((640, 494), "0.00 s", font=get_font("mono", 10),
                    fill=(120, 140, 175, int(a * 0.7)), anchor="mm")
            base.paste(ov, (0, 0), ov)
            return

        sp = smoothstep(1.25, 5.6, t)
        self.sky(base, t, f, "deep", intensity=0.30 + 0.70 * sp, zoom=1.4 - 0.4 * sp,
                 aurora=0.2 + 0.55 * sp, constellations=0.35 * sp, blob=0.35 + 0.65 * sp)
        if sp < 0.999:
            blackout(base, (1 - sp) * 0.96)

        # ---- logo drawn by star points (1.6 – 3.2 s) ------------------------
        if t < 8.8:
            p = smoothstep(1.6, 3.15, t)
            if t < 5.4:
                size = 280 - 130 * smoothstep(3.4, 5.2, t)
                cy = 300 - 150 * smoothstep(3.4, 5.2, t)
                cx = 640
            else:
                size = 150
                cy = 150
                cx = 640
            if t < 5.4:
                self._logo_from_stars(base, cx, cy, size, p, t, alpha=1.0)
            if p > 0.45:
                tile = uikit.logo_tile(int(size), "rainbow")
                paste_fade(base, tile, cx - size / 2, cy - size / 2,
                           smoothstep(0.45, 1.0, p) * 0.75)
            if t > 3.3:
                ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                dd = ImageDraw.Draw(ov)
                a = smoothstep(3.3, 4.1, t) * (1 - smoothstep(5.2, 5.8, t))
                dd.text((640, cy + size * 0.55 + 16), "ANTIGRAVITY", font=get_font("title", 15),
                        fill=(205, 220, 250, int(210 * a)), anchor="mm")
                base.paste(ov, (0, 0), ov)

        # ---- light new-chat card (5.5 – 9.1 s) -------------------------------
        if 5.4 <= t < 9.15:
            a = smoothstep(5.5, 6.1, t) * (1 - smoothstep(8.55, 9.1, t))
            self._light_card(base, t, a, f)

        # ---- dark IDE / typing "create a world" (8.6 – 12.8) -----------------
        if t >= 8.55:
            chrome_a = smoothstep(8.55, 9.35, t)
            # dim while the character forms, restore after
            chrome_a *= 1.0 - 0.55 * smoothstep(11.1, 12.0, t) * (1 - smoothstep(12.8, 13.4, t))
            typed = ""
            n = int(clamp((t - 9.35) / 1.15) * len("create a world"))
            if t >= 9.35:
                typed = "create a world"[:n]
            uikit.chrome(base, chrome_a, menu=True, activity=True, panel=(t < 12.2), t=t,
                         input_text=typed if t >= 9.35 else None)
            if t < 11.4:
                ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                dd = ImageDraw.Draw(ov)
                wa = smoothstep(8.8, 9.5, t) * (1 - smoothstep(10.9, 11.4, t))
                # workspace: big A logo + Antigravity IDE (reference layout)
                tile = uikit.logo_tile(100, "white")
                paste_fade(ov, tile, 600 - 50 + 16, 250, wa)
                dd.text((616, 386), "Antigravity IDE", font=get_font("sans", 26),
                        fill=(226, 232, 245, int(235 * wa)), anchor="mm")
                dd.text((616, 430), "Code with Agent", font=get_font("sans", 13),
                        fill=(150, 162, 185, int(210 * wa)), anchor="mm")
                dd.text((760, 430), "Ctrl + L", font=get_font("mono", 10),
                        fill=(150, 162, 185, int(200 * wa)), anchor="mm")
                # response log after "create a world"
                la = smoothstep(10.35, 10.75, t) * (1 - smoothstep(10.95, 11.35, t))
                if la > 0.01:
                    paste_fade(ov, uikit.panel_tile(520, 162, 14, "glass"), 356, 480, la)
                    dd.text((376, 502), "> create a world", font=get_font("mono_bold", 12),
                            fill=(*C["cyan"], int(235 * la)), anchor="lm")
                    dd.text((376, 528), "world.execute(me);  // zero-g session", font=get_font("mono", 11),
                            fill=(185, 198, 222, int(220 * la)), anchor="lm")
                    k = clamp((t - 10.5) / 0.5)
                    dd.text((376, 554), "spawning starlight renderer ...", font=get_font("mono", 11),
                            fill=(160, 175, 200, int(220 * la * k)), anchor="lm")
                    dd.text((376, 580), f"agent swarm: {int(2 + 2 * k)} / 4 ready", font=get_font("mono", 11),
                            fill=(160, 175, 200, int(220 * la * k)), anchor="lm")
                    dd.rectangle((376, 606, 376 + 468 * k, 610), fill=(*C["cyan"], int(180 * la)))
                base.paste(ov, (0, 0), ov)

            # brand label while the window dims
            if 11.6 <= t < 12.4:
                ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                dd = ImageDraw.Draw(ov)
                a = smoothstep(11.6, 12.1, t) * (1 - smoothstep(12.1, 12.34, t))
                dd.text((640, 84), "Antigravity  /  zero-g", font=get_font("mono", 11),
                        fill=(165, 185, 220, int(200 * a)), anchor="mm")
                base.paste(ov, (0, 0), ov)

        # ---- constellation → full art (11.2 – 13.6) --------------------------
        if t >= 11.1:
            p = smoothstep(11.1, 12.9, t)
            p2 = smoothstep(12.35, 13.5, t)
            bob = 7 * math.sin(t * 0.9)
            rot = -2.2 + 1.0 * math.sin(t * 0.55)
            if p > 0.01:
                draw_constellation(base, st, 640, 350, 520, p, t,
                                   alpha=(1 - p2) * 1.0 + 0.25, line_alpha=0.85)
            if p2 > 0.01:
                self.draw_orbit(base, 640, 356, 190, 58, C["cyan"], alpha=0.45 * p2, t=t)
                draw_person(base, st, "full", 640, 350 + bob, 520, t, f.kick_env, rot=rot,
                            alpha=p2, bob=bob, amp=1.0)
            # title
            if t >= 12.35:
                ta = smoothstep(12.35, 13.1, t)
                tracked_gradient(base, "world.execute(me);", get_font("title_black", 38),
                                 640, 68, GRAD2, tracking=2.2, alpha=ta, glow=0.8)
                ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                dd = ImageDraw.Draw(ov)
                dd.text((1238, 46), "ZERO-G  ·  GEMINI / ANTIGRAVITY", font=get_font("mono", 9),
                        fill=(175, 195, 230, int(180 * ta)), anchor="rm")
                base.paste(ov, (0, 0), ov)

            # floating task log card
            if 13.3 <= t:
                a = smoothstep(13.3, 13.9, t) * (1 - smoothstep(15.6, 16.0, t))
                if a > 0.01:
                    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                    dd = ImageDraw.Draw(ov)
                    paste_fade(ov, uikit.panel_tile(276, 176, 14, "glass"), 56, 120, a)
                    dd.text((72, 140), "TASK", font=get_font("mono", 9),
                            fill=(120, 145, 180, int(220 * a)), anchor="lm")
                    dd.text((72, 164), "> create a world", font=get_font("mono_bold", 12),
                            fill=(*C["cyan"], int(240 * a)), anchor="lm")
                    dd.text((72, 190), "session: zero-g", font=get_font("mono", 10),
                            fill=(170, 188, 215, int(220 * a)), anchor="lm")
                    dd.text((72, 212), "mode: deep space", font=get_font("mono", 10),
                            fill=(170, 188, 215, int(220 * a)), anchor="lm")
                    dd.text((72, 234), "swarm: 4 agents idle", font=get_font("mono", 10),
                            fill=(170, 188, 215, int(220 * a)), anchor="lm")
                    dd.text((72, 262), "starlight renderer: online", font=get_font("mono", 10),
                            fill=(*C["green"], int(220 * a)), anchor="lm")
                    base.paste(ov, (0, 0), ov)

    def _logo_from_stars(self, base, cx, cy, size, p, t, alpha=1.0):
        pts = [(x * size, y * size) for x, y in uikit._arch_points(48)]
        n = len(pts)
        shown = max(1, int(clamp(p) * n))
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        for i in range(min(shown, n - 1)):
            a0, a1 = pts[i], pts[i + 1]
            col = gradient_color([(0, C["cyan"]), (0.35, C["blue"]), (0.6, C["purple"]),
                                  (0.82, C["pink"]), (1.0, C["amber"])], i / max(1, n - 1))
            d.line((cx - size / 2 + a0[0], cy - size / 2 + a0[1],
                    cx - size / 2 + a1[0], cy - size / 2 + a1[1]),
                   fill=(*col, int(230 * alpha)), width=2)
        step = 6
        for i in range(0, shown, step):
            px = cx - size / 2 + pts[i][0]
            py = cy - size / 2 + pts[i][1]
            tw = 0.55 + 0.45 * math.sin(t * 4.0 + i * 1.3)
            d.ellipse((px - 2.2, py - 2.2, px + 2.2, py + 2.2),
                      fill=(240, 248, 255, int(240 * alpha * tw)))
            if i % 12 == 0 and p < 0.999:
                g = self.store.glow(C["cyan"], 14, 1.0, 1.7)
                paste_fade(ov, g, px - 14, py - 14, 0.6 * alpha)
        base.paste(ov, (0, 0), ov)
        # the first point blooms
        if shown > 0:
            px = cx - size / 2 + pts[0][0]
            py = cy - size / 2 + pts[0][1]
            g = self.store.glow((255, 240, 220), 60, 1.0, 2.1)
            paste_fade(base, g, px - 60, py - 60, 0.55 * alpha)

    def _light_card(self, base, t, a, f):
        st = self.store
        # pastel aurora wash behind the card (echo of the Antigravity new-chat)
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        for i, (col, x, y, r) in enumerate([
                ((120, 190, 255), 360, 250, 360), ((255, 170, 220), 900, 210, 330),
                ((255, 214, 150), 930, 520, 300), ((130, 240, 210), 340, 560, 320)]):
            g = st.glow(col, r, 1.0, 2.2)
            paste_fade(ov, g, x - r + 30 * math.sin(t * 0.4 + i), y - r, 0.55 * a)
        base.paste(ov, (0, 0), ov)

        x, y, w, h = 380, 178, 520, 312
        yoff = int(18 * (1 - ease_out((t - 5.5) / 0.6)))
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        paste_fade(ov, uikit.panel_tile(w, h, 34, "light"), x, y + yoff, a)
        d = ImageDraw.Draw(ov)
        # header row: folder + new-project
        canvas = uikit.icon_tile("files", 18, (60, 66, 80), int(240 * a))
        paste_fade(ov, canvas, x + 44, y + yoff + 52, a)
        d.text((x + 72, y + yoff + 62), "new-project", font=get_font("sans", 20),
               fill=(38, 42, 52, int(245 * a)), anchor="lm")
        d.text((x + 200, y + yoff + 62), "⌄", font=get_font("sans", 18),
               fill=(90, 96, 110, int(230 * a)), anchor="lm")
        # input box
        bx, by, bw, bh = x + 44, y + yoff + 92, w - 88, 98
        d.rounded_rectangle((bx, by, bx + bw, by + bh), radius=16,
                            fill=(248, 249, 252, int(245 * a)), outline=(220, 224, 232, int(255 * a)), width=1)
        d.text((bx + 18, by + 26), "Ask anything, @ to mention, / for actions",
               font=get_font("sans", 14), fill=(150, 156, 170, int(240 * a)), anchor="lm")
        # typed prompt
        n = int(clamp((t - 6.6) / 1.1) * len("create a world"))
        if t >= 6.6:
            typed = "create a world"[:n]
            d.text((bx + 18, by + 52), typed, font=get_font("sans_bold", 14),
                   fill=(60, 70, 90, int(250 * a)), anchor="lm")
            if int(t * 3) % 2 == 0:
                d.rectangle((bx + 20 + get_font("sans_bold", 14).getlength(typed), by + 42,
                             bx + 22 + get_font("sans_bold", 14).getlength(typed), by + 62),
                            fill=(70, 110, 220, int(230 * a)))
        plus = uikit.icon_tile("plus", 16, (90, 96, 112), int(230 * a))
        paste_fade(ov, plus, bx + 14, by + 66, a)
        d.text((bx + 40, by + 74), "Gemini 4 Argon", font=get_font("sans", 13),
               fill=(70, 76, 92, int(230 * a)), anchor="lm")
        d.ellipse((bx + bw - 38, by + 60, bx + bw - 12, by + 86), fill=(232, 234, 240, int(255 * a)))
        mic = uikit.icon_tile("mic", 15, (80, 86, 100), int(230 * a))
        paste_fade(ov, mic, bx + bw - 33, by + 65, a)
        # worktree row
        d.text((x + 48, y + yoff + 224), "⌥  New Worktree", font=get_font("sans", 13),
               fill=(90, 96, 110, int(235 * a)), anchor="lm")
        d.text((x + 260, y + yoff + 224), "⑂  main", font=get_font("sans", 13),
               fill=(90, 96, 110, int(235 * a)), anchor="lm")
        d.text((x + 44, y + yoff + 268), "Google Antigravity  ·  new session", font=get_font("sans", 10.5),
               fill=(130, 138, 154, int(220 * a)), anchor="lm")
        base.paste(ov, (0, 0), ov)

    # ======================================================================
    # 16 – 29.7 s : Agent Manager, parallel tasks, glass planet, checkpoint
    # ======================================================================
    def _v1_scene_mission(self, base, t, f):
        st = self.store
        self.sky(base, t, f, "violet", intensity=1.0, aurora=0.78, constellations=0.55,
                 cam=(8 * math.sin(t * 0.18), 4 * math.cos(t * 0.15)), blob=1.05)
        uikit.chrome(base, 1.0, menu=True, activity=True, panel=False)
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        d.text((68, 62), "Agent Manager", font=get_font("sans_bold", 25),
               fill=(236, 241, 252, 250), anchor="lm")
        d.text((68, 86), "world  /  swarm  ·  4 parallel agents  ·  zero-g", font=get_font("mono", 10),
               fill=(150, 168, 198, 215), anchor="lm")
        base.paste(ov, (0, 0), ov)

        # task cards (staggered in)
        cards = [
            ("Plan", "agent/plan · Implementation plan", 16.15, "plan", "Implementation plan"),
            ("Build", "agent/build · world.execute", 17.0, "build", "world.execute(me);"),
            ("Simulate", "agent/simulate · zero-g physics", 17.85, "run", "simulate(v = 0)"),
            ("Verify", "agent/verify · checkpoint", 18.7, "check", "verify(starlight)"),
        ]
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        for i, (title, sub, ta, icon, extra) in enumerate(cards):
            cy = 108 + i * 88
            k = clamp((t - ta) / 0.45)
            if k <= 0:
                continue
            x = 58 - int(34 * (1 - ease_out(k)))
            prog = clamp((t - ta - 0.4) / 2.8)
            status = "done" if prog >= 1 else "running"
            accent = [C["cyan"], C["pink"], C["purple"], C["amber"]][i]
            uikit.task_card(ov, x, cy, 262, 78, title, sub, status=status, accent=accent,
                            progress=0.08 + 0.92 * prog if status == "running" else 1.0,
                            t=t, fade=ease_out(k), icon=icon)
        # swarm arcs between the cards and the planet
        p_planet = smoothstep(16.0, 18.6, t)
        for i in range(4):
            if t > cards[i][2] + 0.6:
                k = smoothstep(cards[i][2] + 0.6, cards[i][2] + 1.9, t)
                sy = 146 + i * 88
                ex, ey = 596 + 14 * math.sin(t * 1.3 + i), 270 + 20 * math.cos(t * 1.1 + i)
                pts = []
                steps = 18
                for j in range(steps + 1):
                    q = ease_in_out(j / steps)
                    x = lerp(320, ex, q)
                    y = lerp(sy, ey, q) + 34 * math.sin(math.pi * q) * (1 if i % 2 == 0 else -1)
                    pts.append((x, y))
                for j in range(0, int(len(pts) * k) - 1, 2):
                    col = mix([C["cyan"], C["pink"], C["purple"], C["amber"]][i], (255, 255, 255), 0.3)
                    d.line((*pts[j], *pts[j + 1]), fill=(*col, 95), width=1)
                # travelling spark
                if k >= 1:
                    q = (t * 0.55 + i * 0.21) % 1.0
                    px = lerp(320, ex, q)
                    py = lerp(sy, ey, q) + 34 * math.sin(math.pi * q) * (1 if i % 2 == 0 else -1)
                    d.ellipse((px - 2.5, py - 2.5, px + 2.5, py + 2.5), fill=(240, 250, 255, 235))
        base.paste(ov, (0, 0), ov)

        # world generation
        R = 84 + 38 * smoothstep(16.0, 20.5, t) + 3 * f.kick_env
        pcx, pcy = 596, 270
        self.draw_orbit(base, pcx, pcy, R * 1.55, R * 0.55, C["cyan"], alpha=0.55, t=t, width=1,
                        arcs=2, speed=26)
        self.draw_planet(base, t, f, pcx, pcy, R, C["cyan"], alpha=1.0,
                         spin=0.8 + 0.2 * math.sin(t * 0.3))
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        gen = smoothstep(16.2, 22.5, t)
        d.text((pcx, pcy + R + 32), "generating world" if gen < 1 else "world: stable",
               font=get_font("mono", 11), fill=(170, 195, 230, 225), anchor="mm")
        d.text((pcx, pcy + R + 52), f"starlight  {int(gen * 100):>3d}%", font=get_font("mono", 10),
               fill=(*C["cyan"], 210), anchor="mm")
        # checkpoint ring
        ck = clamp((t - 16.0) / 13.4) * 0.9
        uikit.progress_ring(ov, pcx, 526, 34, ck, C["pink"], width=4, bg_alpha=50,
                            label=f"{int(ck * 100)}%", label_font_size=15, t=t)
        d.text((pcx, 482), "Checkpoint", font=get_font("mono", 9.5),
               fill=(170, 185, 205, 215), anchor="mm")
        # floating label for Swarm
        d.text((330, 480), "swarm · 4 agents", font=get_font("mono", 10),
               fill=(150, 170, 200, 200), anchor="lm")
        d.text((330, 502), "Artifacts  ·  checkpoint / walkthrough", font=get_font("mono", 10),
               fill=(150, 170, 200, 200), anchor="lm")
        base.paste(ov, (0, 0), ov)

        # character floating on the right, with orbit
        bob = 8 * math.sin(t * 0.85)
        self.draw_orbit(base, 946, 350, 152, 48, C["pink"], alpha=0.38, t=t, width=1, arcs=2, speed=30)
        # glass capsule: the Gemini navigator sleeps inside a zero-g stasis tube
        cap = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        paste_fade(cap, uikit.panel_tile(340, 566, 170, "glass"), 776, 54, 0.52)
        cd = ImageDraw.Draw(cap)
        for k in range(2):
            yy = 300 + k * 130
            cd.arc((776, 54, 1116, 620), 128, 205, fill=(190, 228, 255, 70), width=2)
        cd.line((806, 84, 806, 588), fill=(210, 235, 255, 38), width=2)
        cd.text((946, 640 - 26), "stasis capsule  ·  zero-g", font=get_font("mono", 9),
                fill=(160, 190, 225, 175), anchor="mm")
        base.paste(cap, (0, 0), cap)
        draw_person(base, st, "full", 946, 344 + bob, 492, t, f.kick_env,
                    rot=-2.0 + 1.2 * math.sin(t * 0.5), bob=bob)
        # a soft horizon line / zero-g cue
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        for i in range(6):
            yy = 600 + i * 6
            d.line((60, yy, 1220, yy), fill=(120, 160, 220, max(0, 26 - i * 4)))
        base.paste(ov, (0, 0), ov)
