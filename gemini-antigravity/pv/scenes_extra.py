"""Scenes 29.7 s → end of the film (geometry, energy, objects, switches,
leaving, conflict, execution, love).  Mixed into ``scenes.World``.
"""
from __future__ import annotations

import math

import numpy as np
from PIL import Image, ImageDraw

from . import config, gfx, uikit
from . import chara
from .chara import draw_constellation, draw_person, star4
from .fonts import get_font, text_width
from .util import (TAU, bezier, clamp, ease_back, ease_in_out, ease_out, gradient_color,
                   hash01, lerp, mix, smoothstep)
from .gfx import (artifact_icon, blackout, draw_cracks, draw_cube, draw_eye, draw_firework,
                  draw_heart, draw_horizon, draw_lemniscate, draw_sine, draw_swirl,
                  draw_tesseract, paste_fade, tracked_gradient, white_flash)

W, H = config.W, config.H
C = config.COL
GRAD = gfx.GRAD
GRAD2 = gfx.GRAD2

GEOMETRY_BEATS = [
    ("point", 29.70, 31.293, "point", 1, "p = (x, y)"),
    ("dimension", 31.293, 33.453, "dimension", 2, "dim = 4  →  (x, y, z, w)"),
    ("circle", 33.453, 34.989, "circle", 3, "x² + y² = r²"),
    ("circumference", 34.989, 37.102, "circumference", 4, "C = 2πr"),
    ("sine", 37.102, 38.685, "sine wave", 5, "y = A · sin(kx + φ)"),
    ("tangents", 38.685, 40.817, "tangents", 6, "dy/dx = A·k·cos(kx + φ)"),
    ("infinity", 40.817, 42.256, "infinity", 7, "lim   x → ∞"),
    ("limitations", 42.256, 44.412, "limitations", 8, "you = my limitation"),
]
GEOMETRY_CODE = [
    "// world.execute(me); // geometry",
    "const me = new Point(0, 0);",
    "const dim = me.dimension(4);",
    "const circle = me.toCircle();",
    "const circumference = circle.length();",
    "const wave = me.toSine(amp = 0.4);",
    "wave.tangents.forEach(t => you.sit(t));",
    "const limit = me.approach(Infinity);",
    "you.be(limit);  // limitations",
]


class ExtraScenes:
    # ======================================================================
    # 29.7 – 44.3 s : geometry as constellation diagrams
    # ======================================================================
    def scene_geometry(self, base, t, f):
        st = self.store
        self.sky(base, t, f, "deep", intensity=1.0, aurora=0.70, constellations=0.55, blob=1.0)
        uikit.chrome(base, 1.0, menu=True, activity=True, panel=False)

        beat = None
        for b in GEOMETRY_BEATS:
            if b[1] <= t < b[2]:
                beat = b
                break
        if beat is None:
            beat = GEOMETRY_BEATS[-1]
        key, b0, b1, label, hl, eq = beat
        local = clamp((t - b0) / max(0.2, min(1.0, b1 - b0)))
        cx, cy = 600, 318

        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        self.code_panel(ov, 56, 96, 282, 252, "geometry.ts", GEOMETRY_CODE, highlight=hl,
                        t=t, style="glass", font_size=10.0)
        base.paste(ov, (0, 0), ov)

        # section title / equation
        tracked_gradient(base, label, get_font("title", 26), cx, 112, GRAD2, tracking=3.2,
                         alpha=0.95, glow=0.5)
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        d.text((cx, 478), eq, font=get_font("sans", 17), fill=(226, 236, 255, 235), anchor="mm")
        d.text((cx, 506), f"dimension {['point', 'hypercube', 'circle', 'circle', 'wave', 'wave', 'loop', 'boundary'][GEOMETRY_BEATS.index(beat)]}  ·  {GEOMETRY_BEATS.index(beat) + 1}/8",
               font=get_font("mono", 10), fill=(140, 165, 200, 215), anchor="mm")
        base.paste(ov, (0, 0), ov)

        fade = smoothstep(0.0, 0.18, local) * 0.35 + 0.65
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        if key == "point":
            r = 26 + 110 * ease_out(local)
            rr = 30 + 150 * local
            d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), outline=(*C["cyan"], int(90 * (1 - local))), width=1)
            d.ellipse((cx - rr * 0.6, cy - rr * 0.6, cx + rr * 0.6, cy + rr * 0.6),
                      outline=(*C["pink"], int(70 * (1 - local))), width=1)
            d.ellipse((cx - 5, cy - 5, cx + 5, cy + 5), fill=(255, 255, 255, 255))
            g = st.glow((190, 230, 255), 90, 1.0, 1.8)
            paste_fade(ov, g, cx - 90, cy - 90, 0.8)
            d.text((cx + 24, cy - 22), "p", font=get_font("mono_bold", 15),
                   fill=(*C["cyan"], 235), anchor="lm")
            base.paste(ov, (0, 0), ov)
            self.draw_origin_star(base, cx, cy, 7 + 3 * f.kick_env, t, alpha=1.0)
        elif key == "dimension":
            base.paste(ov, (0, 0), ov)
            draw_tesseract(base, cx, cy, 135, t, alpha=1.0, spin=1.0)
            ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            d = ImageDraw.Draw(ov)
            d.text((cx, 472), "4D · tesseract", font=get_font("mono", 10),
                   fill=(150, 170, 205, 210), anchor="mm")
            base.paste(ov, (0, 0), ov)
        elif key in ("circle", "circumference"):
            base.paste(ov, (0, 0), ov)
            R = 148
            ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            d = ImageDraw.Draw(ov)
            d.ellipse((cx - R, cy - R, cx + R, cy + R), outline=(*C["cyan"], 90), width=1)
            d.ellipse((cx - R * 0.62, cy - R * 0.62, cx + R * 0.62, cy + R * 0.62),
                      outline=(*C["blue"], 50), width=1)
            # radius spoke
            ang = (t * 0.7) % TAU
            d.line((cx, cy, cx + math.cos(ang) * R, cy + math.sin(ang) * R),
                   fill=(*C["pink"], 200), width=2)
            d.ellipse((cx - 4, cy - 4, cx + 4, cy + 4), fill=(255, 255, 255, 255))
            d.text((cx + math.cos(ang) * R + 6 * (1 if math.cos(ang) > 0 else -1),
                    cy + math.sin(ang) * R - 12), "r", font=get_font("mono_bold", 13),
                   fill=(*C["pink"], 230), anchor="mm")
            if key == "circumference":
                prog = clamp((t - b0) / (b1 - b0))
                d.arc((cx - R, cy - R, cx + R, cy + R), -90, -90 + 360 * prog,
                      fill=(*C["cyan"], 240), width=5)
                d.arc((cx - R, cy - R, cx + R, cy + R), -90, -90 + 360 * prog,
                      fill=(*C["pink"], 90), width=11)
                # travelling bead
                a2 = math.radians(-90 + 360 * prog)
                bx, by = cx + math.cos(a2) * R, cy + math.sin(a2) * R
                d.ellipse((bx - 6, by - 6, bx + 6, by + 6), fill=(255, 255, 255, 255))
            else:
                d.arc((cx - R, cy - R, cx + R, cy + R), t * 40 % 360, t * 40 % 360 + 80,
                      fill=(*C["pink"], 200), width=4)
            base.paste(ov, (0, 0), ov)
        elif key in ("sine", "tangents"):
            base.paste(ov, (0, 0), ov)
            amp = 78
            gfx.draw_sine(base, cx, cy, 430, amp, t, alpha=1.0, k=2.2, color=C["cyan"],
                          particles=True, tangents=(key == "tangents"))
        elif key == "infinity":
            base.paste(ov, (0, 0), ov)
            gfx.draw_lemniscate(base, cx, cy, 188, 112, t, alpha=1.0, color=C["cyan"])
        else:
            base.paste(ov, (0, 0), ov)
            gfx.draw_horizon(base, st, cx, cy, 132, t, alpha=1.0, color=C["amber"])

        # constellation link: her tail to the shape
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        p0, p1, p2 = (884, 470), (770, 520), (cx + 60, cy + 90)
        for k in range(16):
            q = (k / 16 + t * 0.18) % 1.0
            x, y = bezier(p0, p1, p2, q)
            col = gradient_color(GRAD2, q)
            tw = 0.5 + 0.5 * math.sin(t * 4 + k)
            r = 1.4 + 1.6 * tw
            d.ellipse((x - r, y - r, x + r, y + r), fill=(*col, int(180 * tw)))
        base.paste(ov, (0, 0), ov)

        # floating character on the right
        bob = 7 * math.sin(t * 0.8)
        self.draw_orbit(base, 1012, 344, 150, 46, C["pink"], alpha=0.35, t=t, width=1, arcs=2, speed=28)
        draw_person(base, st, "full", 1012, 340 + bob, 430, t, f.kick_env,
                    rot=-2.0 + 1.3 * math.sin(t * 0.6), bob=bob)

    # ======================================================================
    # 44.3 – 73.8 s : current / AC-DC / blind / dizzy / travel / unite /
    #                  simulations / run execution / strange simulation
    # ======================================================================
    def scene_energy(self, base, t, f):
        if t < 47.706:
            self._energy_acdc(base, t, f)
        elif t < 49.684:
            self._energy_blind(base, t, f)
        elif t < 51.447:
            self._energy_dizzy(base, t, f)
        elif t < 55.084:
            self._energy_travel(base, t, f)
        elif t < 60.986:
            self._energy_unite(base, t, f)
        elif t < 68.201:
            self._energy_sims(base, t, f)
        elif t < 70.123:
            self._energy_execute(base, t, f)
        else:
            self._energy_cage(base, t, f)

    # ---- AC / DC ----------------------------------------------------------
    def _energy_acdc(self, base, t, f):
        mode = "AC" if 46.353 <= t < 47.207 else ("DC" if 47.207 <= t < 47.706 else "CURRENT")
        theme = "teal" if mode == "AC" else ("rose" if mode == "DC" else "violet")
        accent = C["cyan"] if mode == "AC" else (C["pink"] if mode == "DC" else (215, 225, 245))
        self.sky(base, t, f, theme, intensity=1.05, aurora=0.8, constellations=0.35, blob=1.05)
        uikit.chrome(base, 1.0, menu=True, activity=True, panel=False)

        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        title = "AC" if mode == "AC" else ("DC" if mode == "DC" else "~")
        d.text((64, 62), "current.ts", font=get_font("mono", 11), fill=(160, 180, 210, 220), anchor="lm")
        tracked_gradient(ov, title, get_font("title_black", 78), 180, 132, GRAD2, tracking=4,
                         alpha=0.95, glow=0.9)
        d.text((320, 110), "switch my current" if mode == "CURRENT" else f"to {mode}",
               font=get_font("mono", 11), fill=(170, 190, 220, 220), anchor="lm")
        d.text((320, 134), "polarity", font=get_font("mono", 10), fill=(130, 150, 180, 200), anchor="lm")
        d.text((320, 158), +1 and ("−  +" if mode == "DC" else "+  −"), font=get_font("mono_bold", 15),
               fill=(*accent, 235), anchor="lm")
        # waveform panel
        paste_fade(ov, uikit.panel_tile(560, 218, 18, "glass"), 60, 250, 1.0)
        for i, lab in enumerate(("AC", "DC")):
            col = accent if mode == lab else (120, 135, 160)
            d.text((88 + i * 70, 274), lab, font=get_font("mono_bold", 12),
                   fill=(*col, 240 if mode == lab else 160), anchor="lm")
        d.text((580, 274), "oscilloscope", font=get_font("mono", 10),
               fill=(130, 150, 180, 200), anchor="rm")
        # moving circuit beads from panel to the character
        for k in range(14):
            q = (k / 14 + t * 0.8) % 1.0
            x = lerp(624, 826, q)
            y = 360 + 26 * math.sin(q * math.pi) * math.sin(t * 2 + q * 5)
            d.ellipse((x - 2.2, y - 2.2, x + 2.2, y + 2.2), fill=(*accent, int(90 + 140 * q)))
        base.paste(ov, (0, 0), ov)

        if mode == "DC":
            ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            d = ImageDraw.Draw(ov)
            for j in range(80):
                x = 100 + j * 5.6
                y = 396 + 2 * math.sin(t * 0.8 + j * 0.1)
                if j % 6 < 3:
                    d.line((x, y, x + 3.6, y), fill=(*C["pink"], 200), width=2)
            bx = 100 + (t * 140) % 430
            d.ellipse((bx, 392, bx + 8, 400), fill=(255, 255, 255, 230))
            base.paste(ov, (0, 0), ov)
        else:
            amp = 62 if mode == "AC" else 46
            gfx.draw_sine(base, 330, 392, 430, amp, t, alpha=1.0, k=2.4, color=accent, particles=True)
            if mode == "CURRENT":
                ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                d = ImageDraw.Draw(ov)
                d.text((330, 436), "awaiting polarity ...", font=get_font("mono", 10),
                       fill=(160, 180, 215, 210), anchor="mm")
                base.paste(ov, (0, 0), ov)

        # flash at the two polarity switches
        for ft in (46.353, 47.207):
            if 0 <= t - ft < 0.22:
                white_flash(base, 0.22 * (1 - (t - ft) / 0.22), accent)

        bob = 7 * math.sin(t * 0.85)
        self.draw_orbit(base, 944, 346, 158, 46, accent, alpha=0.4, t=t, width=1, arcs=2, speed=34)
        draw_person(base, self.store, "full", 944, 342 + bob, 468, t, f.kick_env,
                    rot=-1.8 + 1.2 * math.sin(t * 0.55), bob=bob)

    # ---- blind my vision (eclipse) ----------------------------------------
    def _energy_blind(self, base, t, f):
        st = self.store
        self.sky(base, t, f, "deep", intensity=0.55, aurora=0.22, constellations=0.35,
                 blob=0.55, bright=False, star_density=0.78)
        blackout(base, 0.16 + 0.10 * smoothstep(48.3, 49.4, t))
        uikit.chrome(base, 0.85, menu=True, activity=True, panel=False)
        ecy, ecx, R = 312, 520, 172

        # dark sun with a corona
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        prog = clamp((t - 47.706) / 1.978)
        g = st.glow((255, 190, 110), 300, 1.0, 1.9)
        paste_fade(ov, g, ecx - 300, ecy - 300, 0.42 + 0.25 * prog)
        d.ellipse((ecx - R, ecy - R, ecx + R, ecy + R), fill=(2, 3, 8, 255))
        for k in range(5):
            rr = R + 12 + k * 10
            d.arc((ecx - rr, ecy - rr, ecx + rr, ecy + rr), t * 30 * (1 if k % 2 else -1) + k * 50,
                  t * 30 * (1 if k % 2 else -1) + k * 50 + 260,
                  fill=(int(255 * (1 - k / 8)), int(200 * (1 - k / 8)), int(120 * (1 - k / 8)), int(140 - k * 18)), width=2)
        # diamond-ring flare
        flare = max(0.0, 1 - abs(t - 49.02) / 0.35)
        if flare > 0:
            for q in range(4):
                col = [C["amber"], C["pink"], (255, 255, 255), C["cyan"]][q]
                g2 = st.glow(col, 70, 1.0, 1.8)
                ang = q * 1.57 + 0.4
                fx = ecx + math.cos(ang) * (R + 6)
                fy = ecy + math.sin(ang) * (R + 6)
                paste_fade(ov, g2, fx - 70, fy - 70, 0.9 * flare)
        d.text((ecx, ecy + R + 44), "eclipse · vision : off", font=get_font("mono", 11),
               fill=(255, 225, 190, 220), anchor="mm")
        base.paste(ov, (0, 0), ov)

        # character with a soft visor across her eyes
        bob = 6 * math.sin(t * 0.9)
        draw_person(base, st, "full", 962, 342 + bob, 452, t, f.kick_env,
                    rot=-1.6 + 0.9 * math.sin(t * 0.5), bob=bob, aura_alpha=0.55)
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        meta = st.meta
        fx1, fy, fx2, _ = meta["full_eyes"]
        h = 452
        w = int(h * 900 / 1612)
        left = 962 - w / 2
        top = 342 + bob - h / 2
        ex1, ex2 = left + fx1 * w, left + fx2 * w
        ey = top + fy * h
        visor_a = smoothstep(47.9, 48.35, t)
        if visor_a > 0.01:
            d.rounded_rectangle((ex1 - 22, ey - 12, ex2 + 22, ey + 14), radius=12,
                                fill=(4, 7, 16, int(238 * visor_a)),
                                outline=(*C["cyan"], int(140 * visor_a)), width=1)
            d.line((ex1 - 8, ey + 1, ex2 + 8, ey + 1), fill=(*C["cyan"], int(70 * visor_a)), width=1)
        base.paste(ov, (0, 0), ov)

    # ---- dizzy ------------------------------------------------------------
    def _energy_dizzy(self, base, t, f):
        st = self.store
        self.sky(base, t, f, "rose", intensity=1.0, aurora=0.9, constellations=0.3, blob=1.1)
        uikit.chrome(base, 0.9, menu=True, activity=True, panel=False)
        gfx.draw_swirl(base, 640, 340, 380, t, alpha=0.9, arms=6, turns=1.5)
        for k in range(4):
            self.draw_orbit(base, 640, 338, 220 + k * 44, 62 + k * 14,
                            [C["pink"], C["cyan"], C["purple"], C["amber"]][k],
                            alpha=0.55, t=t, width=1, arcs=3, speed=70 + 25 * k)
        self.draw_warp_streaks(base, t, origin=(640, 340), n=80, speed=1.4, alpha=0.65,
                               color_a=C["pink"], color_b=C["cyan"], inner=80, outer=700, seed=7)
        bob = 10 * math.sin(t * 2.2)
        rot = 9.0 * math.sin(t * 4.1)
        cx = 640 + 16 * math.sin(t * 3.0)
        draw_person(base, st, "full", cx + 14, 344 + bob, 480, t, f.kick_env, rot=rot,
                    bob=bob, alpha=0.22, aura=False)
        draw_person(base, st, "full", cx, 344 + bob, 480, t, f.kick_env, rot=rot, bob=bob,
                    aura_alpha=0.95)
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        for k in range(3):
            d.arc((cx - 250 - k * 20, 344 - 90 - k * 12, cx + 250 + k * 20, 600 + k * 16),
                  (t * 110 + k * 70) % 360, (t * 110 + k * 70 + 50) % 360,
                  fill=(255, 255, 255, 60), width=2)
        d.text((64, 62), "dizzy.ts  //  angular momentum", font=get_font("mono", 11),
               fill=(200, 190, 225, 220), anchor="lm")
        base.paste(ov, (0, 0), ov)

    # ---- AD / BC travel ---------------------------------------------------
    def _energy_travel(self, base, t, f):
        st = self.store
        self.sky(base, t, f, "violet", intensity=1.05, aurora=0.9, constellations=0.4, blob=1.1)
        self.draw_warp_streaks(base, t, n=130, speed=3.0, alpha=0.9, color_a=C["amber"],
                               color_b=C["cyan"], inner=40, outer=760, seed=3)
        uikit.chrome(base, 1.0, menu=True, activity=True, panel=False)
        ad_active = t >= 53.737
        bc_active = t >= 54.594
        # left (ancient star map) and right (future HUD)
        def panel(x, w, title, sub, accent, cols, active, side):
            ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            d = ImageDraw.Draw(ov)
            fade = 0.55 + 0.45 * (1.0 if active else 0.55)
            paste_fade(ov, uikit.panel_tile(w, 332, 18, "amber" if side == "ad" else "cyan"), x, 96, fade)
            d.text((x + 20, 120), title, font=get_font("title_black", 52),
                   fill=(*accent, int(235 * fade)), anchor="lm")
            d.text((x + 20, 160), sub, font=get_font("mono", 10),
                   fill=(*accent, int(200 * fade)), anchor="lm")
            # mini chart
            if side == "ad":
                pts = [(x + 40 + hash01(i, 4.0 + (0.0 if side == "ad" else 3.0)) * (w - 80),
                        240 + hash01(i, 9.0) * 130) for i in range(9)]
                for i in range(len(pts) - 1):
                    d.line((*pts[i], *pts[i + 1]), fill=(*C["amber"], int(150 * fade)), width=1)
                for i, (px, py) in enumerate(pts):
                    tw = 0.5 + 0.5 * math.sin(t * 2 + i)
                    d.ellipse((px - 2, py - 2, px + 2, py + 2), fill=(255, 240, 210, int(220 * fade * tw)))
                d.text((x + 20, 388), "RA 03h 47m · DEC +12°", font=get_font("mono", 10),
                       fill=(*C["amber"], int(200 * fade)), anchor="lm")
            else:
                for k in range(4):
                    rr = 32 + k * 26
                    d.arc((x + w / 2 - rr, 300 - rr, x + w / 2 + rr, 300 + rr),
                          (t * 40 + k * 60) % 360, (t * 40 + k * 60 + 210) % 360,
                          fill=(*C["cyan"], int(150 * fade)), width=2)
                d.text((x + w / 2, 300), f"{int(t * 12) % 100:02d}:{int(t * 60) % 60:02d}",
                       font=get_font("mono_bold", 18), fill=(*C["cyan"], int(230 * fade)), anchor="mm")
                d.text((x + 20, 388), "epoch +" + str(int(2026 + t * 3)) + " · HUD", font=get_font("mono", 10),
                       fill=(*C["cyan"], int(200 * fade)), anchor="lm")
            base.paste(ov, (0, 0), ov)

        panel(56, 336, "AD", "ancient sky · star map", C["amber"], None, ad_active, "ad")
        panel(888, 336, "BC", "future HUD · time-lapse", C["cyan"], None, bc_active, "bc")

        bob = 8 * math.sin(t * 1.4)
        self.draw_orbit(base, 640, 340, 148, 44, C["amber"] if ad_active else C["cyan"], alpha=0.4,
                        t=t, width=1, arcs=2, speed=55)
        draw_person(base, st, "full", 640, 340 + bob, 458, t, f.kick_env,
                    rot=-1.4 + 1.2 * math.sin(t * 1.1), bob=bob)

    # ---- unite / gravity wave ---------------------------------------------
    def _energy_unite(self, base, t, f):
        st = self.store
        self.sky(base, t, f, "rose", intensity=1.1, aurora=0.95, constellations=0.4, blob=1.15)
        uikit.chrome(base, 0.92, menu=True, activity=True, panel=False)
        cx, cy = 520, 316
        merge_t = 56.55
        local = clamp((t - 55.084) / (merge_t - 55.084))
        sep = 205 * (1 - ease_in_out(local)) if t < merge_t else 0.0
        merged = t >= merge_t
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        # gravitational ripples
        if merged:
            for k in range(4):
                q = ((t - merge_t) * 0.55 + k / 4.0) % 1.0
                rr = 90 + q * 330
                d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr),
                          outline=(*mix(C["amber"], C["pink"], q), int(150 * (1 - q))), width=2)
            press = clamp((t - merge_t) / 1.4)
            g = st.glow((255, 220, 190), 260, 1.0, 1.8)
            paste_fade(ov, g, cx - 260, cy - 260, 0.75 * (0.5 + 0.5 * press))
            d.ellipse((cx - 44 - 8 * press, cy - 44 - 8 * press, cx + 44 + 8 * press, cy + 44 + 8 * press),
                      fill=(255, 226, 200, 255), outline=(255, 255, 255, 200), width=2)
            d.text((cx, cy + 82), "united", font=get_font("mono", 11),
                   fill=(255, 225, 205, 230), anchor="mm")
        # two orbiting bodies (until merge)
        for k in range(2):
            ph = t * (1.6 - 0.5 * k) + k * math.pi
            x = cx + (-1 if k == 0 else 1) * sep * math.cos(ph * 0.25)
            y = cy + 26 * math.sin(ph) * (1 if not merged else 0)
            if merged:
                break
            col = C["cyan"] if k == 0 else C["pink"]
            g = st.glow(col, 96, 1.0, 1.8)
            paste_fade(ov, g, x - 96, y - 96, 0.8)
            d.ellipse((x - 27, y - 27, x + 27, y + 27), fill=(*mix(col, (255, 255, 255), 0.4), 240),
                      outline=(255, 255, 255, 180), width=2)
            d.text((x, y + 46), "you" if k == 0 else "me", font=get_font("mono", 10),
                   fill=(235, 240, 255, 210), anchor="mm")
        base.paste(ov, (0, 0), ov)
        # orbit rings + inward spiralling particles
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        for k in range(3):
            self.draw_orbit(base, cx, cy, 190 + k * 30, 58 + k * 8,
                            [C["amber"], C["pink"], C["cyan"]][k], alpha=0.42, t=t, width=1,
                            arcs=2, speed=36 + 12 * k)
        for k in range(40):
            if merged:
                q = ((t - merge_t) * 0.7 + k / 40.0) % 1.0
                r = 60 + q * 320
            else:
                q = ((k / 40.0 + t * 0.5) % 1.0)
                r = 60 + (1 - q) * 280
            a = k / 40 * TAU + t * 0.6
            x = cx + math.cos(a) * r
            y = cy + math.sin(a) * r * 0.62
            col = gradient_color(GRAD, (k % 7) / 6)
            d.ellipse((x - 1.8, y - 1.8, x + 1.8, y + 1.8), fill=(*col, 170))
        base.paste(ov, (0, 0), ov)

        bob = 7 * math.sin(t * 0.9)
        self.draw_orbit(base, 968, 346, 154, 44, C["pink"], alpha=0.4, t=t, width=1, arcs=2, speed=32)
        draw_person(base, st, "full", 968, 342 + bob, 448, t, f.kick_env,
                    rot=-1.6 + 1.0 * math.sin(t * 0.6), bob=bob)

        if 0 <= t - merge_t < 0.28:
            white_flash(base, 0.30 * (1 - (t - merge_t) / 0.28), (255, 225, 220))

    # ---- many simulations -------------------------------------------------
    def _energy_sims(self, base, t, f):
        st = self.store
        self.sky(base, t, f, "deep", intensity=1.05, aurora=0.8, constellations=0.5, blob=1.05)
        uikit.chrome(base, 1.0, menu=True, activity=True, panel=False)
        tracked_gradient(base, "parallel simulations", get_font("title", 23), 640, 66,
                         GRAD2, tracking=2.4, alpha=0.92, glow=0.4)
        sims = [
            ("simulation_01", "stable orbit", C["cyan"], 61.2, 0, 0),
            ("simulation_02", "inverted gravity", C["pink"], 62.1, 0, 1),
            ("simulation_03", "twin stars", C["amber"], 63.1, 0, 2),
            ("simulation_04", "no you", C["purple"], 64.2, 1, 0),
            ("simulation_05", "you, again", C["cyan"], 65.2, 1, 1),
            ("simulation_06", "strange loop", C["pink"], 66.2, 1, 2),
        ]
        for idx, (title, sub, accent, ta, side, row) in enumerate(sims):
            k = smoothstep(ta, ta + 0.4, t)
            if k <= 0:
                continue
            x = 56 if side == 0 else 988
            y = 86 + row * 158
            ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            d = ImageDraw.Draw(ov)
            style = ["cyan", "pink", "amber", "glass", "cyan", "pink"][idx]
            paste_fade(ov, uikit.panel_tile(236, 146, 14, style), x, y, k)
            d.text((x + 14, y + 20), title, font=get_font("mono_bold", 10.5),
                   fill=(225, 235, 252, int(240 * k)), anchor="lm")
            d.text((x + 14, y + 38), sub, font=get_font("mono", 9), fill=(*accent, int(205 * k)), anchor="lm")
            # mini planet
            pcx, pcy, pr = x + 58, y + 98, 26
            g = st.glow(accent, 54, 1.0, 1.8)
            paste_fade(ov, g, pcx - 54, pcy - 54, 0.6 * k)
            d.ellipse((pcx - pr, pcy - pr, pcx + pr, pcy + pr), fill=(8, 14, 30, int(230 * k)),
                      outline=(*accent, int(200 * k)), width=2)
            for j in range(2):
                d.arc((pcx - pr - 6, pcy - pr * 0.45, pcx + pr + 6, pcy + pr * 0.45),
                      (t * 30 + j * 150 + idx * 30) % 360, (t * 30 + j * 150 + idx * 30 + 110) % 360,
                      fill=(*accent, int(170 * k)), width=1)
            # tiny audio bars
            for b in range(6):
                hgt = 5 + 26 * clamp(f.bands[(b + idx) % 7])
                bx = x + 110 + b * 16
                d.rounded_rectangle((bx, y + 120 - hgt, bx + 8, y + 120), radius=2,
                                    fill=(*mix(accent, C["pink"], b / 6), int(180 * k)))
            d.text((x + 14, y + 128), "agent: idle" if k > 0.9 else "agent: thinking...",
                   font=get_font("mono", 8.5), fill=(130, 150, 180, int(190 * k)), anchor="lm")
            base.paste(ov, (0, 0), ov)

        bob = 8 * math.sin(t * 0.8)
        self.draw_orbit(base, 640, 344, 176, 52, C["cyan"], alpha=0.4, t=t, width=1, arcs=2, speed=26)
        draw_person(base, st, "full", 640, 342 + bob, 486, t, f.kick_env,
                    rot=-1.8 + 1.0 * math.sin(t * 0.55), bob=bob)

    # ---- run execution (ignition button) ----------------------------------
    def _energy_execute(self, base, t, f):
        st = self.store
        self.sky(base, t, f, "violet", intensity=1.05, aurora=0.85, constellations=0.4, blob=1.1)
        uikit.chrome(base, 1.0, menu=True, activity=True, panel=False)
        cx, cy, R = 452, 308, 132
        press_t = 69.409
        pressed = t >= press_t
        press = smoothstep(press_t, press_t + 0.18, t)
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        g = st.glow(C["amber"] if pressed else C["cyan"], 240, 1.0, 1.9)
        paste_fade(ov, g, cx - 240, cy - 240, 0.45 + 0.45 * press)
        rr = R - 8 * press
        for k in range(3):
            r2 = rr + 18 + k * 16
            d.arc((cx - r2, cy - r2, cx + r2, cy + r2), (t * 50 + k * 80) % 360,
                  (t * 50 + k * 80 + 210) % 360, fill=(*C["amber"], 150 - k * 30), width=2)
        d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), fill=(12, 16, 30, 235),
                  outline=(*C["amber"], 220), width=3)
        d.ellipse((cx - rr + 14, cy - rr + 14, cx + rr - 14, cy + rr - 14),
                  outline=(*C["pink"], 90), width=1)
        tile = uikit.logo_tile(112, "white")
        paste_fade(ov, tile, cx - 56, cy - 80, 0.95)
        d.text((cx, cy + 48), "RUN", font=get_font("title_black", 30),
               fill=(*C["amber"], 240), anchor="mm")
        d.text((cx, cy + rr + 34), "run execution", font=get_font("mono", 11),
               fill=(200, 215, 240, 225), anchor="mm")
        d.text((cx, cy + rr + 56), "world.execute(me);", font=get_font("mono", 10),
               fill=(150, 170, 200, 200), anchor="mm")
        # command log
        progress = clamp((t - 68.2) / 1.2)
        d.text((64, 62), "execution.log", font=get_font("mono", 11), fill=(160, 180, 210, 220), anchor="lm")
        lg = ["$ world.execute(me)", "✓ preflight", "✓ starlight", "… ignition" if pressed else "… waiting"]
        for i, line in enumerate(lg):
            if progress * 4 >= i:
                d.text((64, 96 + i * 26), line, font=get_font("mono", 11),
                       fill=(*C["amber"], 220) if i >= 2 else (175, 190, 215, 220), anchor="lm")
        base.paste(ov, (0, 0), ov)

        if pressed:
            local = clamp((t - press_t) / 0.55)
            if local < 1:
                gfx.draw_firework(base, cx, cy, 250, local, t, C["amber"], C["pink"], n=26, alpha=1.0)
            ov2 = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            d2 = ImageDraw.Draw(ov2)
            for k in range(3):
                pr = 120 + ((t - press_t) * 260 + k * 90) % 360
                d2.ellipse((cx - pr, cy - pr, cx + pr, cy + pr),
                           outline=(*C["amber"], int(150 * max(0, 1 - pr / 480))), width=2)
            base.paste(ov2, (0, 0), ov2)

        bob = 7 * math.sin(t * 1.0)
        self.draw_orbit(base, 970, 344, 150, 45, C["amber"], alpha=0.4, t=t, width=1, arcs=2, speed=34)
        draw_person(base, st, "full", 970, 340 + bob, 458, t, f.kick_env,
                    rot=-1.4 + 1.2 * math.sin(t * 0.7), bob=bob)

    # ---- strange simulation (glass cube) ----------------------------------
    def _energy_cage(self, base, t, f):
        st = self.store
        self.sky(base, t, f, "violet", intensity=0.95, aurora=0.75, constellations=0.45, blob=1.0)
        uikit.chrome(base, 0.92, menu=True, activity=True, panel=False)
        cx, cy = 640, 330
        gfx.draw_cube(base, cx, cy, 214, t, alpha=0.8, tint=C["purple"], fill=True)
        for k in range(2):
            self.draw_orbit(base, cx, cy + 40, 230 + k * 40, 66 + k * 16,
                            C["pink"] if k else C["cyan"], alpha=0.4, t=t, width=1, arcs=2, speed=22)
        bob = 6 * math.sin(t * 1.1)
        draw_person(base, st, "full_holo", cx, cy + 16 + bob, 452, t, f.kick_env,
                    rot=-1.2 + 1.2 * math.sin(t * 0.8), bob=bob, alpha=0.97)
        gfx.draw_cube(base, cx, cy, 214, t, alpha=0.45, tint=C["cyan"], fill=False)

        self.draw_planet(base, t, f, 1026, 154, 52, C["pink"], alpha=0.9, spin=1.1)
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        d.text((64, 62), "strange_simulation.ts", font=get_font("mono", 11),
               fill=(175, 195, 225, 220), anchor="lm")
        d.text((64, 88), "// you can sit on every tangent,", font=get_font("mono", 10),
               fill=(130, 150, 180, 200), anchor="lm")
        d.text((64, 108), "// but this one is a cage.", font=get_font("mono", 10),
               fill=(130, 150, 180, 200), anchor="lm")
        d.text((cx, 64), "glass cube · locked", font=get_font("mono", 10),
               fill=(180, 200, 230, 210), anchor="mm")
        base.paste(ov, (0, 0), ov)
