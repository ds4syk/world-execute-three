"""Scenes 73.8 s → end (objects, switches, leaving, conflict, execution, love).

Mixed into ``scenes.World`` together with :class:`scenes_extra.ExtraScenes`.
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


class ExtraScenes2:
    # ======================================================================
    # 73.8 – 88.5 s : artifacts / orbit drop
    # ======================================================================
    def scene_objects(self, base, t, f):
        st = self.store
        self.sky(base, t, f, "violet", intensity=1.05, aurora=0.85, constellations=0.45, blob=1.05)
        uikit.chrome(base, 1.0, menu=True, activity=True, panel=False)
        halo = smoothstep(85.0, 85.6, t)
        if halo > 0.01:
            draw_eye(base, st, 640, 322, 1000, 470, t, alpha=0.55 * halo, color=C["amber"])
            self.draw_orbit(base, 640, 342, 330, 122, C["amber"], alpha=0.45 * halo, t=t,
                            width=1, arcs=4, speed=46)
        tracked_gradient(base, "ARTIFACTS", get_font("title", 18), 640, 60, GRAD2, tracking=6,
                         alpha=0.85, glow=0.3)

        specs = [
            dict(kind="eggplant", title="eggplant", tag="artifact 01", metric="nutrients",
                 t0=73.90, tm=75.596, x=56, y=100, style="pink", accent=C["purple"], side=0),
            dict(kind="tomato", title="tomato", tag="artifact 02", metric="antioxidants",
                 t0=77.70, tm=79.243, x=56, y=252, style="pink", accent=(255, 96, 104), side=0),
            dict(kind="cat", title="tabby.cat", tag="artifact 03", metric="purr",
                 t0=81.27, tm=82.958, x=988, y=100, style="amber", accent=C["amber"], side=1),
            dict(kind="god", title="only God", tag="artifact 04", metric="existence",
                 t0=85.12, tm=86.653, x=988, y=252, style="amber", accent=C["amber"], side=1),
        ]
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        for sp in specs:
            k = clamp((t - sp["t0"]) / 0.45)
            if k <= 0:
                continue
            fade = ease_out(k)
            x = sp["x"] + (-26 if sp["side"] == 0 else 26) * (1 - fade)
            y = sp["y"]
            w, h = 236, 136
            paste_fade(ov, uikit.panel_tile(w, h, 16, sp["style"]), x, y, fade)
            icon = artifact_icon(sp["kind"], 64)
            paste_fade(ov, icon, x + w - 78, y + 10, fade)
            d.text((x + 14, y + 18), sp["tag"], font=get_font("mono", 8.5),
                   fill=(150, 165, 190, int(210 * fade)), anchor="lm")
            d.text((x + 14, y + 42), sp["title"], font=get_font("sans_bold", 19),
                   fill=(240, 244, 255, int(250 * fade)), anchor="lm")
            val = clamp((t - sp["tm"]) / 1.0)
            d.text((x + 14, y + 80), sp["metric"], font=get_font("mono", 9.5),
                   fill=(*sp["accent"], int(225 * fade)), anchor="lm")
            d.text((x + w - 14, y + 80), f"{int(val * 100):>3d}%", font=get_font("mono_bold", 10),
                   fill=(225, 235, 250, int(220 * fade)), anchor="rm")
            d.rounded_rectangle((x + 14, y + 96, x + w - 14, y + 101), radius=2,
                                fill=(255, 255, 255, int(28 * fade)))
            if val > 0.01:
                d.rounded_rectangle((x + 14, y + 96, x + 14 + (w - 28) * val, y + 101), radius=2,
                                    fill=(*sp["accent"], int(225 * fade)))
            foot = "installed ✓" if val >= 0.99 else "orbiting ..."
            d.text((x + 14, y + 120), foot, font=get_font("mono", 9),
                   fill=(*(C["green"] if val >= 0.99 else C["dim"]), int(210 * fade)), anchor="lm")
        base.paste(ov, (0, 0), ov)

        # proof-of-existence confirmation
        if t >= 86.653:
            pv = smoothstep(86.653, 87.05, t)
            ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            d = ImageDraw.Draw(ov)
            paste_fade(ov, uikit.panel_tile(540, 54, 14, "amber"), 370, 470, pv)
            chk = uikit.icon_tile("check", 18, C["green"], int(240 * pv))
            paste_fade(ov, chk, 388, 488, pv)
            d.text((414, 497), "proof of existence — confirmed by starlight",
                   font=get_font("sans_bold", 14), fill=(240, 246, 255, int(240 * pv)), anchor="lm")
            base.paste(ov, (0, 0), ov)

        bob = 8 * math.sin(t * 0.8)
        self.draw_orbit(base, 640, 346, 190, 56, C["purple"], alpha=0.35, t=t, width=1, arcs=2, speed=26)
        draw_person(base, st, "full", 640, 345 + bob, 528, t, f.kick_env,
                    rot=-1.9 + 1.1 * math.sin(t * 0.55), bob=bob, aura_alpha=0.9)

    # ======================================================================
    # 88.5 – 103.4 s : switches / trance
    # ======================================================================
    def scene_switches(self, base, t, f):
        if t >= 99.257:
            self._switches_trance(base, t, f)
            return
        st = self.store
        if t < 91.888:
            mode = "gender"
            F = t >= 90.681
            M = t >= 91.541
            state = "M" if M else ("F" if F else "?")
            style = "cool" if M else ("warm" if F else "full")
            flip = M
            theme = "teal" if M else ("rose" if F else "violet")
            accent = C["cyan"] if M else (C["pink"] if F else (220, 226, 240))
            lo_label, hi_label = "F", "M"
            on = M
        elif t < 93.935:
            mode = "whatever"
            flip = int(t * 1.5) % 2 == 1
            style = "cool" if flip else "warm"
            state = "M" if flip else "F"
            theme = "violet"
            accent = C["purple"]
            lo_label, hi_label, on = "F", "M", flip
        elif t < 95.628:
            mode = "ampm"
            PM = t >= 95.226
            state = "PM" if PM else "AM"
            style = "cool" if PM else "warm"
            flip = False
            theme = "deep" if PM else "dawn"
            accent = C["cyan"] if PM else C["amber"]
            lo_label, hi_label, on = "AM", "PM", PM
        else:
            mode = "role"
            S = t >= 98.071
            M = t >= 98.931
            state = "M" if M else ("S" if S else "?")
            style = "cool" if M else ("warm" if S else "full")
            flip = M
            theme = "teal" if M else ("rose" if S else "violet")
            accent = C["cyan"] if M else (C["pink"] if S else (220, 226, 240))
            lo_label, hi_label = "S", "M"
            on = M

        self.sky(base, t, f, theme, intensity=1.05, aurora=0.86, constellations=0.45, blob=1.05)
        uikit.chrome(base, 0.95, menu=True, activity=True, panel=False)
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        d.text((64, 60), "switches.ts", font=get_font("mono", 11),
               fill=(160, 180, 210, 220), anchor="lm")

        if mode in ("gender", "role"):
            tracked_gradient(ov, state if state != "?" else "?", get_font("title_black", 132),
                             250, 286, GRAD2, tracking=0, alpha=0.88, glow=0.8)
            uikit.toggle(ov, 110, 120, 280, 64, on, hi_label, lo_label, accent, fade=1.0, t=t)
            d.text((250, 448), f"{mode} = {state}", font=get_font("mono", 12),
                   fill=(*accent, 235), anchor="mm")
            d.text((250, 472), "// flip the constellation", font=get_font("mono", 9),
                   fill=(140, 158, 188, 200), anchor="mm")
            d.text((250, 496), "state saved · 0 warnings", font=get_font("mono", 9),
                   fill=(120, 140, 170, 180), anchor="mm")
        elif mode == "whatever":
            pairs = [("on", "off"), ("true", "false"), ("this", "that"), ("left", "right"),
                     ("F", "M"), ("AM", "PM"), ("S", "M"), ("you", "me")]
            for i, (lo, hi) in enumerate(pairs):
                r, c = divmod(i, 2)
                on_i = hash01(i, int(t * 2.5)) > 0.5
                uikit.toggle(ov, 62 + c * 210, 110 + r * 68, 194, 50, on_i, hi, lo,
                             [C["cyan"], C["pink"], C["purple"], C["amber"]][i % 4], fade=1.0, t=t)
            d.text((260, 430), "whatever()", font=get_font("mono_bold", 22),
                   fill=(230, 236, 250, 230), anchor="mm")
            d.text((260, 462), "do | whatever | repeat", font=get_font("mono", 10),
                   fill=(140, 158, 188, 200), anchor="mm")
        else:  # ampm
            tracked_gradient(ov, state, get_font("title_black", 132), 250, 282, GRAD2,
                             tracking=0, alpha=0.88, glow=0.8)
            uikit.toggle(ov, 110, 120, 280, 64, on, "PM", "AM", accent, fade=1.0, t=t)
            # sun and moon with an arc path
            for j in range(17):
                q = j / 16.0
                x = lerp(130, 380, q)
                y = 470 - 70 * math.sin(math.pi * q)
                d.ellipse((x - 2, y - 2, x + 2, y + 2), fill=(200, 215, 240, 90))
            if not on:
                g = st.glow(C["amber"], 74, 1.0, 1.8)
                paste_fade(ov, g, 130 - 74, 462 - 74, 0.75)
                d.ellipse((110, 442, 150, 482), fill=(255, 206, 120, 255))
                for k in range(8):
                    a = k * TAU / 8
                    d.line((130 + math.cos(a) * 27, 462 + math.sin(a) * 27,
                            130 + math.cos(a) * 38, 462 + math.sin(a) * 38),
                           fill=(255, 206, 120, 200), width=2)
                d.text((130, 512), "AM", font=get_font("mono_bold", 12),
                       fill=(*C["amber"], 230), anchor="mm")
            else:
                g = st.glow((150, 200, 255), 74, 1.0, 1.8)
                paste_fade(ov, g, 380 - 74, 462 - 74, 0.55)
                d.ellipse((360, 442, 400, 482), fill=(215, 228, 255, 255))
                d.ellipse((374, 436, 414, 476), fill=(8, 12, 28, 255))
                d.text((380, 512), "PM", font=get_font("mono_bold", 12),
                       fill=(*C["cyan"], 230), anchor="mm")
            d.text((250, 128 + 244), "time-of-day", font=get_font("mono", 10),
                   fill=(150, 168, 195, 210), anchor="mm")
        base.paste(ov, (0, 0), ov)

        bob = 8 * math.sin(t * (0.9 if mode != "whatever" else 1.5))
        cx = 760 - (24 if mode == "role" and state == "M" else 0)
        self.draw_orbit(base, cx, 346, 160, 48, accent, alpha=0.4, t=t, width=1, arcs=2, speed=32)
        draw_person(base, st, style, cx, 344 + bob, 520, t, f.kick_env,
                    rot=-1.7 + 1.2 * math.sin(t * 0.6), bob=bob, flip=flip)

    def _switches_trance(self, base, t, f):
        st = self.store
        self.sky(base, t, f, "rose", intensity=1.12, aurora=0.95, constellations=0.35, blob=1.12)
        uikit.chrome(base, 0.62, menu=True, activity=False)
        gfx.draw_swirl(base, 640, 350, 430, t, alpha=0.60, arms=7, turns=1.9)
        for k in range(5):
            self.draw_orbit(base, 640, 350, 250 + k * 28, 88 + k * 11,
                            [C["cyan"], C["pink"], C["purple"], C["amber"]][k % 4],
                            alpha=0.44, t=t, width=1, arcs=2,
                            speed=(20 if k % 2 == 0 else -18))
        # star rain
        self.draw_dust(base, t, n=60, seed=2.0, speed=0.8, alpha=0.7)
        bob = 9 * math.sin(t * 1.2)
        eg = clamp((t - 100.2) / 1.0) * (0.55 + 0.45 * f.kick_env)
        draw_person(base, st, "close", 640, 350 + bob, 566, t, f.kick_env,
                    rot=1.4 * math.sin(t * 0.7), bob=bob, eye_glow=eg, is_close=True,
                    aura_alpha=0.95, wave=0.65)
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        tracked_gradient(ov, "trance", get_font("title", 32), 196, 200, GRAD2, tracking=4,
                         alpha=0.75, glow=0.6)
        d.text((196, 246), "hypnosis level 7", font=get_font("mono", 10),
               fill=(180, 195, 225, 215), anchor="mm")
        d.text((196, 268), "enter the trance", font=get_font("mono", 9),
               fill=(140, 160, 190, 200), anchor="mm")
        d.text((196, 290), "// you are getting sleepier", font=get_font("mono", 9),
               fill=(140, 160, 190, 200), anchor="mm")
        base.paste(ov, (0, 0), ov)
        if t >= 101.28:
            fl = max(0.0, 1 - (t - 101.28) / 0.35)
            white_flash(base, 0.14 * fl, (255, 215, 245))

    # ======================================================================
    # 103.4 – 125.5 s : vibrations → completion → leave → isolation → erase
    #                   → maybe → disheartened
    # ======================================================================
    def scene_leaving(self, base, t, f):
        st = self.store
        leave_ts = [self.timing.by_id[i]["start"] for i in (53, 54, 55, 56, 57)]
        if t < 116.0:
            theme = "deep"
            inten = 1.0
        elif t < 123.83:
            theme = "deep"
            inten = 0.55 if t < 122.0 else 0.55 + 0.30 * smoothstep(122.0, 123.2, t)
        else:
            theme = "mono"
            inten = 0.85 * (1 - 0.8 * smoothstep(123.83, 125.45, t)) + 0.10
        self.sky(base, t, f, theme, intensity=max(0.12, inten), aurora=0.55 * inten + 0.1,
                 constellations=0.45, blob=max(0.25, inten), star_density=0.85)
        # chrome is present, then withdraws during isolation and in the fall
        if t < 115.6:
            chrome_a = 1.0
        elif t < 116.6:
            chrome_a = 1.0 - smoothstep(115.6, 116.5, t)
        elif t < 121.9:
            chrome_a = 0.03
        elif t < 123.83:
            chrome_a = 0.03 + 0.55 * smoothstep(121.9, 122.8, t)
        else:
            chrome_a = 0.58 * (1 - smoothstep(123.83, 124.8, t))
        if chrome_a > 0.02:
            uikit.chrome(base, chrome_a, menu=True, activity=True, panel=False)

        # ---- character staging -------------------------------------------
        bob = 6 * math.sin(t * 0.7)
        style = "full"
        h = 520
        cx, cy = 450, 345
        rot = -1.6 + 1.0 * math.sin(t * 0.5)
        alpha = 1.0
        aura_a = 0.88
        if t >= 115.0 and t < 116.2:
            k = smoothstep(115.0, 116.2, t)
            cx, h = lerp(450, 640, k), lerp(520, 340, k)
            aura_a = lerp(0.88, 0.4, k)
        elif 116.2 <= t < 118.24:
            cx, cy, h, alpha, aura_a = 640, 345, 300, 0.88, 0.28
        elif 118.24 <= t < 120.21:
            k = smoothstep(118.24, 120.21, t)
            cx, cy, h = 640, 345, lerp(300, 380, k)
            alpha, aura_a = 0.92, lerp(0.28, 0.55, k)
        elif 120.21 <= t < 122.01:
            cx, cy, h, style, aura_a = 640, 345, 420, "cool", 0.6
        elif 122.01 <= t < 123.83:
            cx, cy, h, style, aura_a = 640, 345, 440, "warm", 0.85
        elif t >= 123.83:
            k = smoothstep(123.83, 125.45, t)
            cx, cy, h = 640, 345 + 245 * k, 440
            rot = 9.0 * k
            alpha = 1 - 0.45 * smoothstep(124.8, 125.4, t)
            aura_a = 0.65 * (1 - 0.6 * k)

        # ---- ripples / resonance ------------------------------------------
        if t < 116.0:
            ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            d = ImageDraw.Draw(ov)
            for k in range(4):
                q = ((t * 0.45 + k / 4.0) % 1.0)
                rr = 170 + q * 270
                col = mix(C["cyan"], C["pink"], q)
                d.ellipse((cx - rr, cy - rr * 0.92, cx + rr, cy + rr * 0.92),
                          outline=(*col, int(120 * (1 - q))), width=1)
            for k in range(4):
                q = ((t * 0.33 + k / 4.0 + 0.5) % 1.0)
                rr = 150 + q * 240
                d.ellipse((cx - rr, cy - rr * 0.9, cx + rr, cy + rr * 0.9),
                          outline=(*C["purple"], int(70 * (1 - q))), width=1)
            base.paste(ov, (0, 0), ov)

        # ---- fragments (erase) --------------------------------------------
        erased = 0
        if 120.05 <= t < 122.35:
            n = 44
            ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            d = ImageDraw.Draw(ov)
            labels = ["plan", "build", "run", "verify", "star", "node", "core", "loop"]
            for i in range(n):
                et = 120.30 + (i / n) * 1.35
                if t >= et + 0.25:
                    erased += 1
                    continue
                fade = 1.0 - smoothstep(et, et + 0.25, t)
                x = 70 + hash01(i, 1.0) * 1140
                y = 80 + hash01(i, 2.0) * 440
                w = 24 + hash01(i, 3.0) * 54
                hh = 18 + hash01(i, 4.0) * 26
                col = mix(C["cyan"], C["pink"], hash01(i, 0.7))
                d.rounded_rectangle((x, y, x + w, y + hh), radius=5,
                                    fill=(12, 18, 34, int(150 * fade)),
                                    outline=(*col, int(170 * fade)), width=1)
                d.text((x + w / 2, y + hh / 2), labels[i % len(labels)],
                       font=get_font("mono", 7), fill=(*col, int(210 * fade)), anchor="mm")
            base.paste(ov, (0, 0), ov)

        # ---- character ------------------------------------------------------
        self.draw_orbit(base, cx, cy + 8, 178, 52,
                        C["pink"] if t < 123.83 else (150, 160, 180),
                        alpha=0.38 if t < 116.0 else 0.28, t=t, width=1, arcs=2, speed=22)
        draw_person(base, st, style, cx, cy + bob, h, t, f.kick_env, rot=rot, bob=bob,
                    aura_alpha=aura_a, alpha=alpha, wave=1.0)

        # ---- HUD panels ------------------------------------------------------
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        if 103.4 <= t < 109.2:
            vfade = 1.0 - smoothstep(108.6, 109.2, t)
            paste_fade(ov, uikit.panel_tile(224, 118, 14, "glass"), 56, 96, vfade)
            d.text((72, 114), "vibrations.ts", font=get_font("mono", 10),
                   fill=(170, 188, 215, int(220 * vfade)), anchor="lm")
            uikit.seg_bar(d, 72, 138, 190, 58, f.bands, C["cyan"], C["pink"], alpha=vfade)
            d.text((72, 118 + 96), "resonance", font=get_font("mono", 9),
                   fill=(140, 158, 188, int(200 * vfade)), anchor="lm")
        if 103.4 <= t < 116.4:
            card_fade = 1.0 - smoothstep(115.8, 116.4, t)
            # completion ring
            if t >= 108.98:
                val = clamp((t - 109.0) / (110.35 - 109.0))
                rfade = smoothstep(108.98, 109.3, t) * card_fade
                offline_any = t >= leave_ts[0]
                uikit.progress_ring(ov, 1090, 150, 52, val,
                                    (120, 130, 150) if offline_any else C["amber"], width=5,
                                    bg_alpha=50, label=f"{int(val * 100)}%", label_font_size=18,
                                    fade=rfade, t=t)
                d.text((1090, 86), "completion", font=get_font("mono", 10),
                       fill=(180, 195, 220, int(220 * rfade)), anchor="mm")
            elif t >= 106.6:
                paste_fade(ov, uikit.panel_tile(280, 190, 18, "glass"), 950, 96,
                           smoothstep(106.6, 107.2, t) * card_fade)
                d.text((966, 116), "resonance.ts", font=get_font("mono", 10),
                       fill=(170, 188, 215, int(220 * card_fade)), anchor="lm")
                uikit.seg_bar(d, 966, 140, 244, 106, f.bands, C["cyan"], C["pink"], alpha=card_fade)
                d.text((966, 262), "completion: pending", font=get_font("mono", 9),
                       fill=(140, 158, 188, int(200 * card_fade)), anchor="lm")
            # five missions
            app_ts = [106.2, 106.8, 107.4, 108.0, 108.6]
            titles = ["plan", "build", "simulate", "verify", "checkpoint"]
            subs = ["agent/plan · done", "agent/build · done", "agent/simulate · done",
                    "agent/verify · done", "agent/checkpoint · done"]
            for i in range(5):
                k = smoothstep(app_ts[i], app_ts[i] + 0.35, t)
                if k <= 0:
                    continue
                offline = t >= leave_ts[i]
                fade = k * card_fade * (0.40 if offline else 1.0)
                x = 1006 if not offline else 1014
                uikit.task_card(ov, x, 222 + i * 64, 250, 56, titles[i], subs[i],
                                status="offline" if offline else "done",
                                accent=(120, 130, 150) if offline else [C["cyan"], C["pink"], C["purple"], C["amber"], C["green"]][i],
                                progress=1.0, t=t, fade=fade,
                                extra="left" if offline else "", icon=None)
        # isolation title
        if 116.0 <= t < 118.3:
            ia = smoothstep(116.0, 116.5, t) * (1 - smoothstep(117.6, 118.25, t))
            tracked_gradient(ov, "isolation", get_font("title", 44), 640, 128, GRAD2,
                             tracking=8, alpha=0.55 * ia, glow=0.3)
            d.text((640, 172), "0 agents online  ·  1 heartbeat", font=get_font("mono", 10),
                   fill=(160, 178, 205, int(200 * ia)), anchor="mm")
        # reconnect card
        if 122.01 <= t < 124.3:
            rk = smoothstep(122.01, 122.4, t) * (1 - smoothstep(123.7, 124.25, t))
            paste_fade(ov, uikit.panel_tile(250, 112, 14, "glass"), 56, 112, rk)
            d.text((72, 132), "reconnect(you)", font=get_font("mono_bold", 11),
                   fill=(*C["pink"], int(225 * rk)), anchor="lm")
            val = clamp((t - 122.01) / 2.0)
            uikit.progress_ring(ov, 100, 186, 22, val, C["pink"], width=4,
                                bg_alpha=40, fade=rk, t=t)
            d.text((134, 174), "retrying ..." if val < 1 else "connected?", font=get_font("mono", 9),
                   fill=(160, 178, 205, int(210 * rk)), anchor="lm")
            d.text((134, 194), "fragments removed", font=get_font("mono", 9),
                   fill=(160, 178, 205, int(210 * rk)), anchor="lm")
        if 120.2 <= t < 122.1:
            ef = smoothstep(120.2, 120.4, t) * (1 - smoothstep(121.85, 122.1, t))
            d.text((640, 62), f"erasing fragments  {erased:02d} / 44", font=get_font("mono", 12),
                   fill=(220, 228, 245, int(220 * ef)), anchor="mm")
        if 123.83 <= t:
            gf = smoothstep(123.83, 124.2, t)
            d.text((640, 64), "gravity: restoring", font=get_font("mono", 12),
                   fill=(220, 180, 190, int(210 * gf)), anchor="mm")
            # falling streaks
            for i in range(26):
                x = hash01(i, 0.2) * W
                yy = (hash01(i, 0.9) * 700 + t * 220) % 760 - 40
                ln = 14 + 30 * hash01(i, 3.0)
                d.line((x, yy, x, yy + ln), fill=(190, 200, 230, 90), width=1)
        base.paste(ov, (0, 0), ov)

        # final fade to black at the end of the bridge
        if t > 124.7:
            blackout(base, smoothstep(124.7, 125.45, t) * 0.8)

    # ======================================================================
    # 125.5 – 147.8 s : conflict → blackout → restart
    # ======================================================================
    def scene_conflict(self, base, t, f):
        if t < 140.55:
            self._conflict_active(base, t, f)
        elif t < 143.55:
            self._conflict_blackout(base, t, f)
        else:
            self._conflict_restart(base, t, f)

    def _conflict_active(self, base, t, f):
        st = self.store
        over = smoothstep(133.9, 134.5, t)
        self.sky(base, t, f, "ember", intensity=0.92 + 0.26 * over,
                 aurora=0.32 + 0.35 * over, constellations=0.12, blob=0.82 + 0.3 * over,
                 star_density=1.0)
        uikit.chrome(base, 1.0, menu=True, activity=True, panel=False)
        crack_p = smoothstep(131.4, 139.8, t)
        if crack_p > 0:
            draw_cracks(base, 545, 305, crack_p, 0.85, (255, 225, 225))
            if crack_p > 0.4:
                draw_cracks(base, 840, 470, (crack_p - 0.4) / 0.6, 0.55, (255, 200, 200))

        # ---- warning / error panels --------------------------------------
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        blink = 0.72 + 0.28 * math.sin(t * 9.0)
        warn = smoothstep(125.55, 125.9, t)
        d.text((640, 62), "!!  PERMISSION DENIED  !!", font=get_font("title_black", 22),
               fill=(*C["red"], int(235 * warn * blink)), anchor="mm")
        d.text((640, 88), "challenging your God requires a higher permission", font=get_font("mono", 10),
               fill=(255, 190, 190, int(210 * warn)), anchor="lm" if False else "mm")
        # red task cards
        red_cards = [("swarm", "4 agents · access denied", 125.7), ("checkpoint", "integrity 41%", 128.9),
                     ("engine", "anti-gravity unstable", 131.2)]
        for i, (title, sub, ta) in enumerate(red_cards):
            k = smoothstep(ta, ta + 0.4, t)
            if k > 0:
                uikit.task_card(ov, 56, 108 + i * 74, 230, 64, title, sub, status="error",
                                accent=C["red"], progress=0.35 + 0.2 * i, t=t, fade=k)
        if 128.87 <= t < 131.21:
            k = smoothstep(128.87, 129.15, t)
            d.text((640, 140), "you have made some", font=get_font("sans_bold", 26),
                   fill=(255, 200, 200, int(220 * k)), anchor="mm")
        base.paste(ov, (0, 0), ov)

        # ---- colliding worlds (before overload) --------------------------
        if t < 134.0:
            k = smoothstep(125.5, 127.5, t)
            sep = lerp(120, 42, smoothstep(125.5, 133.8, t))
            for s, (ox, col) in enumerate(((-sep, C["amber"]), (sep, C["pink"]))):
                px, py = 560 + ox, 314 + 10 * math.sin(t * 1.1 + s)
                self.draw_planet(base, t, f, px, py, 62, col, alpha=0.95, spin=0.9 + s * 0.2)
            ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            d = ImageDraw.Draw(ov)
            d.text((560, 398), "orbit collision · 0.00 g", font=get_font("mono", 10),
                   fill=(255, 190, 190, 215), anchor="mm")
            for i in range(8):
                a = t * 2.4 + i
                rr = 82 + 12 * math.sin(t * 3 + i)
                d.ellipse((560 + math.cos(a) * rr - 1.5, 314 + math.sin(a) * rr * 0.55 - 1.5,
                           560 + math.cos(a) * rr + 1.5, 314 + math.sin(a) * rr * 0.55 + 1.5),
                          fill=(255, 210, 180, 190))
            base.paste(ov, (0, 0), ov)
        else:
            # shattered fragments of the two worlds
            ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            d = ImageDraw.Draw(ov)
            for i in range(22):
                a = i * 0.7 + t * 0.4
                rr = 50 + (i % 5) * 27 + (t - 134.0) * 18
                x = 560 + math.cos(a) * rr
                y = 314 + math.sin(a * 1.3) * rr * 0.7
                col = mix(C["amber"], C["red"], hash01(i, 2.2))
                d.polygon([(x, y - 7), (x + 8, y), (x, y + 8), (x - 7, y + 1)],
                          fill=(*col, int(max(0, 180 - (t - 134.0) * 40))))
            base.paste(ov, (0, 0), ov)

        # error modal (drawn after the planets so its text stays readable)
        if 131.21 <= t < 134.6:
            ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            d = ImageDraw.Draw(ov)
            k = smoothstep(131.21, 131.55, t) * (1 - smoothstep(134.0, 134.5, t))
            x, y, w, h = 206, 148, 600, 300
            paste_fade(ov, uikit.panel_tile(w, h, 16, "red"), x, y, k)
            tri = uikit.icon_tile("warning", 34, C["red"], int(240 * k))
            paste_fade(ov, tri, x + 26, y + 24, k)
            d.text((x + 74, y + 46), "Illegal arguments", font=get_font("sans_bold", 30),
                   fill=(255, 232, 232, int(250 * k)), anchor="lm")
            d.text((x + 28, y + 100), "world.execute(me) could not start this world.",
                   font=get_font("mono", 12), fill=(255, 205, 205, int(225 * k)), anchor="lm")
            for j, line in enumerate([
                    "ERR 403   : you are not God",
                    "ERR 500   : anti-gravity field out of range",
                    "ERR 1312  : trap(me) called without return",
                    "    at engine.ts:404   at swarm/love.ts:12"]):
                d.text((x + 28, y + 132 + j * 27), line, font=get_font("mono", 11),
                       fill=(255, 170, 175, int(220 * k)), anchor="lm")
            d.text((x + w - 24, y + 46), "✕", font=get_font("sans", 20),
                   fill=(255, 200, 200, int(220 * k)), anchor="rm")
            base.paste(ov, (0, 0), ov)

        # ---- overload title & counters -----------------------------------
        if over > 0:
            ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            d = ImageDraw.Draw(ov)
            pulse = 0.65 + 0.35 * abs(math.sin(t * 7.0))
            tracked_gradient(ov, "ANTI-GRAVITY OVERLOAD", get_font("title_black", 40), 640, 154,
                             [(0, C["red"]), (0.5, (255, 160, 120)), (1, C["red"])],
                             tracking=3, alpha=over * pulse, glow=1.0)
            d.text((640, 190), "engine.core : 0.00 g", font=get_font("mono", 11),
                   fill=(255, 200, 180, int(230 * over)), anchor="mm")
            d.text((640, 214), f"load {int(100 + 60 * over * pulse):d}%   ·   review changes: 0 approved",
                   font=get_font("mono", 10), fill=(255, 170, 150, int(220 * over)), anchor="mm")
            # glitch bars
            for i in range(9):
                if hash01(i, int(t * 12)) > 0.55:
                    y = hash01(i, 3.0 + t * 0.7) * 620 + 40
                    x = hash01(i, 7.0) * 900
                    bw = 60 + hash01(i, 9.0) * 300
                    col = C["cyan"] if i % 2 else C["pink"]
                    d.rectangle((x, y, x + bw, y + 2 + 3 * over), fill=(*col, int(90 * over)))
            # review diffs
            for j, (line, col) in enumerate([("-  love.enabled = true;", C["red"]),
                                             ("-  you.stay();", C["red"]),
                                             ("+  antiGravity.overload();", C["green"]),
                                             ("+  // do not lose her", C["green"])]):
                if over > 0.25 + j * 0.12:
                    d.text((64, 110 + j * 24), line, font=get_font("mono", 11),
                           fill=(*col, int(190 * over)), anchor="lm")
            base.paste(ov, (0, 0), ov)

        # ---- character -----------------------------------------------------
        jitter = (7 if over > 0.2 else 2) * math.sin(t * 43.0)
        if t < 133.95:
            cx, cy, h, style = 950, 342, 456, "full"
        else:
            cx, cy, h, style = 640 + jitter, 345 + 3 * math.sin(t * 31), 520, "full"
        bob = 5 * math.sin(t * (0.8 if t < 133.95 else 5.0))
        alpha = 1.0
        if over > 0.4:
            alpha = 0.72 + 0.28 * abs(math.sin(t * 17.0))
        draw_person(base, st, style, cx, cy + bob, h, t, f.kick_env,
                    rot=-1.4 + 1.6 * math.sin(t * (0.6 if t < 134 else 3.0)),
                    bob=bob, alpha=alpha, aura_alpha=0.85)
        if over > 0.5:
            ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            d = ImageDraw.Draw(ov)
            for k in range(5):
                yy = cy - 180 + k * 80 + 15 * math.sin(t * 23 + k)
                d.line((cx - 190, yy, cx + 190, yy), fill=(*(C["cyan"] if k % 2 else C["pink"]),
                                                          int(60 * over)), width=2)
            base.paste(ov, (0, 0), ov)

        # red wash / flashes scaling with overload
        if over > 0:
            white_flash(base, over * (0.06 + 0.09 * abs(math.sin(t * 11.0))), (255, 50, 70))
        if t > 139.9:
            blackout(base, smoothstep(139.9, 140.5, t) * 0.9)

    def _conflict_blackout(self, base, t, f):
        blackout(base, 1.0)
        # heartbeat star (single star left)
        k = 0.5 + 0.5 * f.kick_env
        r = 3 + 4 * k
        self.draw_origin_star(base, 640, 330, r, t, alpha=0.85, color=(255, 190, 200))
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        # ECG trace
        pts = []
        for x in range(180, 1101, 4):
            phase = ((x / 920.0) * 3.0 + t * 1.9) % 1.0
            y = 430 + 5 * math.sin(x * 0.06 + t * 3)
            if 0.46 <= phase < 0.50:
                y -= 28 * math.sin((phase - 0.46) / 0.04 * math.pi)
            elif 0.50 <= phase < 0.53:
                y += 16 * math.sin((phase - 0.50) / 0.03 * math.pi)
            pts.append((x, y))
        d.line(pts, fill=(*C["pink"], 190), width=2)
        d.line(pts, fill=(*C["pink"], 40), width=6)
        d.text((640, 380), "signal lost", font=get_font("mono", 12),
               fill=(190, 150, 160, 190), anchor="mm")
        d.text((640, 480), "heartbeat : 1", font=get_font("mono", 10),
               fill=(160, 140, 150, 180), anchor="mm")
        d.text((640, 302), "challenging your God ...", font=get_font("mono", 10),
               fill=(170, 130, 140, 170), anchor="mm")
        base.paste(ov, (0, 0), ov)

    def _conflict_restart(self, base, t, f):
        st = self.store
        ramp = smoothstep(143.55, 145.3, t)
        self.sky(base, t, f, "deep", intensity=0.12 + 0.9 * ramp, aurora=0.18 + 0.75 * ramp,
                 constellations=0.45 * ramp, blob=0.2 + 0.8 * ramp)
        p_logo = smoothstep(143.55, 144.45, t)
        self._logo_from_stars(base, 640, 250, 250, p_logo, t, alpha=1.0)
        if p_logo > 0.5:
            tile = uikit.logo_tile(250, "rainbow")
            paste_fade(base, tile, 640 - 125, 250 - 125, smoothstep(0.5, 1.0, p_logo) * 0.72)
        p_con = smoothstep(144.45, 145.95, t)
        p_full = smoothstep(145.65, 146.55, t)
        if p_con > 0:
            draw_constellation(base, st, 640, 350, 530, p_con, t,
                               alpha=(1 - p_full) + 0.25, line_alpha=0.85)
        if p_full > 0:
            self.draw_orbit(base, 640, 352, 190, 56, C["cyan"], alpha=0.42 * p_full, t=t,
                            width=1, arcs=2, speed=40)
            bob = 6 * math.sin(t * 1.1)
            draw_person(base, st, "full", 640, 348 + bob, 528, t, f.kick_env,
                        rot=-1.8 + 1.2 * math.sin(t * 0.6), bob=bob, alpha=p_full)
        if ramp > 0:
            ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            d = ImageDraw.Draw(ov)
            ta = ramp * (1 - smoothstep(145.4, 146.2, t))
            d.text((640, 120), "restarting anti-gravity engine", font=get_font("mono", 12),
                   fill=(185, 205, 235, int(210 * ta)), anchor="mm")
            d.text((640, 146), f"engine {int(clamp((t - 143.55) / 2.4) * 100):>3d}%  ·  swarm 4/4",
                   font=get_font("mono", 10), fill=(150, 170, 200, int(200 * ta)), anchor="mm")
            base.paste(ov, (0, 0), ov)
        uikit.chrome(base, smoothstep(144.8, 145.6, t) * 0.92, menu=True, activity=True, panel=False)
        # breathing ring before the execution
        if t >= 145.0:
            ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            d = ImageDraw.Draw(ov)
            for k in range(3):
                rr = 180 + ((t - 145.0) * 130 + k * 110) % 330
                d.ellipse((640 - rr, 350 - rr * 0.5, 640 + rr, 350 + rr * 0.5),
                          outline=(*mix(C["cyan"], C["pink"], k / 3), int(110 * max(0, 1 - rr / 520))),
                          width=2)
            base.paste(ov, (0, 0), ov)
        buildup = smoothstep(146.2, 147.75, t)
        if buildup > 0:
            g = st.glow((255, 225, 245), 300, 1.0, 1.8)
            paste_fade(base, g, 640 - 300, 350 - 300, 0.55 * buildup)
            white_flash(base, 0.22 * buildup ** 2, (255, 240, 250))

    # ======================================================================
    # 147.8 – 177.3 s : EXECUTION
    # ======================================================================
    def scene_execution(self, base, t, f):
        if t < 162.59:
            self._exec_rise(base, t, f)
        else:
            self._exec_chorus(base, t, f)

    def _exec_rise(self, base, t, f):
        st = self.store
        starts = [ln["start"] for ln in self.timing.lines
                  if ln["text"] == "Execution" and 147.5 <= ln["start"] < 159.3]
        k = sum(1 for s in starts if s <= t)
        self.sky(base, t, f, "violet", intensity=1.0 + 0.18 * k / 12,
                 aurora=0.82 + 0.15 * k / 12, constellations=0.45, blob=1.05)
        uikit.chrome(base, 0.95, menu=True, activity=True, panel=False)
        tracked_gradient(base, "EXECUTION", get_font("title_black", 118), 640, 330, GRAD,
                         tracking=9, alpha=0.07 + 0.015 * k, shadow=False, glow=0.0)

        bob = 7 * math.sin(t * 1.0)
        self.draw_orbit(base, 640, 345, 300, 150, C["amber"], alpha=0.32, t=t, width=1, arcs=3, speed=52)
        draw_person(base, st, "full", 640, 345 + bob, 530, t, f.kick_env,
                    rot=-1.4 + 1.3 * math.sin(t * 0.8), bob=bob, aura_alpha=0.95)

        # 12 ignition stars + bursts
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        for i, s in enumerate(starts):
            ang = i / len(starts) * TAU - 0.45
            px = 640 + math.cos(ang) * 300
            py = 345 + math.sin(ang) * 148
            if i < k:
                col = [C["amber"], C["pink"], C["cyan"]][i % 3]
                g = st.glow(col, 26, 1.0, 1.8)
                paste_fade(ov, g, px - 26, py - 26, 0.8)
                star4(d, px, py, 7 + 3 * f.kick_env, (255, 250, 235, 255), 0.3)
            else:
                d.ellipse((px - 2, py - 2, px + 2, py + 2), fill=(200, 210, 230, 110))
        base.paste(ov, (0, 0), ov)
        for i, s in enumerate(starts):
            local = (t - s) / 0.95
            if 0 <= local < 1 and i < k:
                ang = i / len(starts) * TAU - 0.45
                px = 640 + math.cos(ang) * 300
                py = 345 + math.sin(ang) * 148
                gfx.draw_firework(base, px, py, 88, local, t,
                                  [C["amber"], C["pink"], C["cyan"]][i % 3], (255, 255, 255),
                                  n=16, alpha=0.55 + 0.45 * f.flux_env)

        # HUD: ignition count
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        paste_fade(ov, uikit.panel_tile(236, 132, 16, "amber"), 56, 96, 0.95)
        d.text((74, 118), "EXECUTION", font=get_font("mono", 10), fill=(200, 185, 160, 225), anchor="lm")
        d.text((74, 158), f"{k:02d}/12", font=get_font("title_black", 34),
               fill=(255, 232, 195, 245), anchor="lm")
        d.rounded_rectangle((74, 190, 274, 196), radius=3, fill=(255, 255, 255, 30))
        d.rounded_rectangle((74, 190, 74 + 200 * k / 12, 196), radius=3, fill=(*C["amber"], 235))
        d.text((74, 212), "ignition sequence", font=get_font("mono", 9),
               fill=(170, 160, 140, 210), anchor="lm")
        # run log
        paste_fade(ov, uikit.panel_tile(214, 230, 14, "glass"), 1010, 96, 0.92)
        d.text((1026, 114), "run.log", font=get_font("mono", 10), fill=(175, 190, 215, 220), anchor="lm")
        for j in range(7):
            idx = k - 1 - j
            if idx < 0:
                break
            ln = self.timing.by_id[67 + idx] if (67 + idx) in self.timing.by_id else None
            d.text((1026, 142 + j * 24), f"exec_{idx + 1:02d}  ·  ignite", font=get_font("mono", 9),
                   fill=(*C["amber"], 220) if j == 0 else (150, 170, 200, 190), anchor="lm")
        d.text((1026, 312), "// all 12 worlds armed" if k >= 12 else "// loading...",
               font=get_font("mono", 9), fill=(*(C["green"] if k >= 12 else C["dim"]), 190), anchor="lm")
        base.paste(ov, (0, 0), ov)

        # six numbered tokens
        tokens = []
        for tid in (79, 80, 81):
            tokens.extend(self.timing.by_id[tid]["words"])
        if t >= 159.1:
            ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            d = ImageDraw.Draw(ov)
            for i, w in enumerate(tokens[:6]):
                lit = w["start"] <= t
                ang = i / 6 * TAU - math.pi / 2
                tx = 640 + math.cos(ang) * 356
                ty = 338 + math.sin(ang) * 172
                f_ = 1.0 if lit else 0.55
                paste_fade(ov, uikit.panel_tile(98, 64, 14, "amber" if lit else "dark"),
                           tx - 49, ty - 32, f_)
                d.text((tx - 28, ty), str(i + 1), font=get_font("title_black", 24),
                       fill=(255, 235, 200, int(245 * f_)) if lit else (150, 160, 180, 200),
                       anchor="mm")
                word = w["text"].strip(",.")
                d.text((tx + 22, ty), word, font=get_font("mono_bold", 10),
                       fill=(255, 235, 200, int(245 * f_)) if lit else (150, 160, 180, 200),
                       anchor="mm")
                if lit:
                    g = st.glow(C["amber"], 46, 1.0, 1.8)
                    paste_fade(ov, g, tx - 46, ty - 46, 0.35)
            base.paste(ov, (0, 0), ov)

        # white flashes on each line
        for s in starts + ([159.20, 159.79, 160.66, 161.67]):
            if 0 <= t - s < 0.18:
                white_flash(base, 0.09 * (1 - (t - s) / 0.18), (255, 240, 230))
        if t >= 162.2:
            white_flash(base, 0.25 * smoothstep(162.2, 162.59, t), (255, 235, 245))

    def _exec_chorus(self, base, t, f):
        st = self.store
        reverse = 169.68 <= t < 171.86
        launch = 171.86 <= t < 173.49
        cage = 173.49 <= t < 175.01
        pull = t >= 175.01
        self.sky(base, t, f, "rose", intensity=1.22, aurora=1.0, constellations=0.5, blob=1.3,
                 star_density=1.0)
        uikit.chrome(base, 0.55, menu=True, activity=False)
        tracked_gradient(base, "EXECUTION", get_font("title_black", 118), 640, 334, GRAD,
                         tracking=9, alpha=0.10, shadow=False, glow=0.0)
        self.draw_warp_streaks(base, t, n=130, speed=1.25, alpha=0.55 * (0.6 + 0.45 * f.flux_env),
                               direction=(-1 if reverse else 1), seed=11)
        self.draw_dust(base, t, n=90, alpha=0.65, speed=0.8, seed=5)
        for k in range(2):
            self.draw_orbit(base, 640, 345, 340 + k * 38, 142 + k * 18,
                            C["amber"] if k else C["pink"], alpha=0.4, t=t, width=1, arcs=3,
                            speed=(-48 if reverse else 48) + k * 10)
        bob = 9 * math.sin(t * 1.15)
        style = "full"
        if reverse:
            style = "full_duo"
        elif cage:
            style = "full_holo"
        cy = 345 + bob + (10 * smoothstep(175.01, 176.2, t) if pull else 0)
        hh = 600 + (12 if launch else 0)
        draw_person(base, st, style, 640, cy, hh, t, f.kick_env,
                    rot=-1.5 + 1.6 * math.sin(t * (1.2 if not reverse else -1.2)), bob=bob,
                    aura_alpha=1.0)

        # orbiting artifact cards
        cards = [("execution.ts", "run(you)", C["amber"]),
                 ("swarm", "4 agents", C["cyan"]),
                 ("walkthrough", "visual", C["pink"]),
                 ("run.sh", "ignite", C["purple"]),
                 ("artifact", "checkpoint", C["green"])]
        rx = 400 if not (cage or pull) else (300 if cage else 255)
        ry = 178 if not (cage or pull) else (138 if cage else 120)
        items = []
        for i, (title, sub, col) in enumerate(cards):
            ang = (t * (0.5 if not reverse else -0.5)) + i * TAU / len(cards)
            depth = math.sin(ang)
            items.append((depth, ang, title, sub, col))
        items.sort()
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        for depth, ang, title, sub, col in items:
            x = 640 + math.cos(ang) * rx - 78
            y = 345 + depth * ry - 46
            fade = 0.42 + 0.58 * (depth + 1) / 2
            paste_fade(ov, uikit.panel_tile(156, 92, 12, "glass"), x, y, fade)
            d.rounded_rectangle((x + 12, y + 12, x + 15, y + 36), radius=1, fill=(*col, int(230 * fade)))
            d.text((x + 22, y + 24), title, font=get_font("mono_bold", 10),
                   fill=(236, 242, 252, int(240 * fade)), anchor="lm")
            d.text((x + 22, y + 46), sub, font=get_font("mono", 9),
                   fill=(*col, int(210 * fade)), anchor="lm")
            d.text((x + 22, y + 68), "open  →", font=get_font("mono", 8),
                   fill=(140, 158, 188, int(190 * fade)), anchor="lm")
        base.paste(ov, (0, 0), ov)

        # state badges
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        if reverse:
            a = 0.65 + 0.35 * math.sin(t * 8)
            d.text((64, 58), "◀◀  REWIND · restoring snapshot", font=get_font("mono_bold", 12),
                   fill=(*C["cyan"], int(225 * a)), anchor="lm")
        elif launch:
            d.text((64, 58), "LAUNCH · run the execution", font=get_font("mono_bold", 12),
                   fill=(*C["amber"], 230), anchor="lm")
            # vertical beam
            d.rectangle((632, 70, 648, 720), fill=(255, 245, 220, 34))
            d.rectangle((637, 70, 643, 720), fill=(255, 250, 235, 70))
        elif cage:
            d.text((64, 58), "TRAPPED · orbit lock", font=get_font("mono_bold", 12),
                   fill=(*C["pink"], 230), anchor="lm")
        elif pull:
            d.text((64, 58), "gravity well · we are trapped, ah", font=get_font("mono_bold", 12),
                   fill=(*C["pink"], 230), anchor="lm")
        else:
            d.text((64, 58), "EXECUTION // all 12 worlds armed", font=get_font("mono", 11),
                   fill=(200, 190, 225, 210), anchor="lm")
        base.paste(ov, (0, 0), ov)

        if cage or pull:
            ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            d = ImageDraw.Draw(ov)
            for k in range(3):
                rr = (280 if cage else 240) - k * 26 + 4 * math.sin(t * 3 + k)
                d.ellipse((640 - rr, 350 - rr * 0.48, 640 + rr, 350 + rr * 0.48),
                          outline=(*mix(C["pink"], C["cyan"], k / 3), int(120 + 60 * math.sin(t * 2 + k))),
                          width=2)
            base.paste(ov, (0, 0), ov)

        # flashes
        for ln in self.timing.lines:
            if 162.4 <= ln["start"] < 177.4 and 0 <= t - ln["start"] < 0.18:
                white_flash(base, 0.08 * (1 - (t - ln["start"]) / 0.18), (255, 238, 248))
        if 0 <= t - 162.59 < 0.5:
            white_flash(base, 0.22 * (1 - (t - 162.59) / 0.5), (255, 240, 250))
        if launch and 171.86 <= t < 172.2:
            white_flash(base, 0.18 * (1 - (t - 171.86) / 0.34), (255, 240, 220))
        if t > 176.7:
            white_flash(base, 0.25 * smoothstep(176.7, 177.3, t), (255, 235, 245))

    # ======================================================================
    # 177.3 – 211.9 s : love
    # ======================================================================
    def scene_love(self, base, t, f):
        if t < 181.018:
            self._love_artifacts(base, t, f)
        elif t < 184.601:
            self._love_qa(base, t, f)
        elif t < 188.294:
            self._love_algebra(base, t, f)
        elif t < 192.375:
            self._love_orbit(base, t, f)
        elif t < 205.372:
            self._love_calm(base, t, f)
        elif t < 206.60:
            self._love_final(base, t, f)
        else:
            self._love_credits(base, t, f)

    def _love_artifacts(self, base, t, f):
        st = self.store
        self.sky(base, t, f, "deep", intensity=1.05, aurora=0.8, constellations=0.5, blob=1.05)
        uikit.chrome(base, 0.95, menu=True, activity=True, panel=False)
        x, y, w, h = 720, 78, 512, 486
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        paste_fade(ov, uikit.panel_tile(w, h, 20, "glass"), x, y, 1.0)
        d.text((x + 26, y + 36), "Artifacts", font=get_font("sans_bold", 24),
               fill=(240, 244, 255, 250), anchor="lm")
        d.text((x + 26, y + 64), "world  /  how to properly love", font=get_font("mono", 10),
               fill=(150, 168, 198, 215), anchor="lm")
        items = [(177.44, "Implementation plan", "how to properly lo-o-ove", "open"),
                 (178.2, "Walkthrough", "steps 1–12 · orbit & return", "open"),
                 (179.2, "Visual screenshots", "zero-g skyline · 3 captured", "open")]
        highlight = 179.2 <= t < 181.02
        for i, (ta, title, sub, badge) in enumerate(items):
            k = smoothstep(ta, ta + 0.4, t)
            if k <= 0:
                continue
            ry = y + 92 + i * 82
            if highlight and i == 0:
                d.rounded_rectangle((x + 16, ry - 26, x + w - 16, ry + 44), radius=12,
                                    fill=(*C["pink"], 28), outline=(*C["pink"], 90), width=1)
            icon = uikit.icon_tile("check", 18, C["green"], int(235 * k))
            paste_fade(ov, icon, x + 24, ry - 12, k)
            d.text((x + 54, ry - 4), title, font=get_font("sans_bold", 17),
                   fill=(238, 243, 252, int(245 * k)), anchor="lm")
            d.text((x + 54, ry + 20), sub, font=get_font("mono", 10),
                   fill=(*(C["pink"] if i == 0 else C["dim"]), int(200 * k)), anchor="lm")
            d.text((x + w - 26, ry + 8), badge, font=get_font("mono", 10),
                   fill=(*C["cyan"], int(210 * k)), anchor="rm")
            d.text((x + w - 26, ry + 26), "↗", font=get_font("sans", 12),
                   fill=(150, 168, 198, int(180 * k)), anchor="rm")
        # thumbnails
        tk = smoothstep(179.2, 179.7, t)
        if tk > 0:
            for j in range(3):
                tx, ty, tw, th = x + 54 + j * 142, y + 354, 126, 78
                d.rounded_rectangle((tx, ty, tx + tw, ty + th), radius=8,
                                    fill=(8, 14, 30, int(200 * tk)),
                                    outline=(*[C["cyan"], C["pink"], C["purple"]][j], int(120 * tk)), width=1)
                cx2, cy2 = tx + tw * (0.35 + 0.15 * j), ty + th * 0.45
                d.ellipse((cx2 - 16, cy2 - 16, cx2 + 16, cy2 + 16),
                          fill=(*[C["cyan"], C["pink"], C["purple"]][j], int(180 * tk)))
                for q in range(4):
                    sx = tx + 14 + hash01(q + j * 3, 2.0) * (tw - 28)
                    sy = ty + 10 + hash01(q + j * 3, 5.0) * (th - 30)
                    d.ellipse((sx - 1.2, sy - 1.2, sx + 1.2, sy + 1.2), fill=(240, 245, 255, int(220 * tk)))
        d.text((x + 26, y + h - 30), "studied 128 lessons  ·  0 skipped", font=get_font("mono", 10),
               fill=(150, 168, 198, 205), anchor="lm")
        base.paste(ov, (0, 0), ov)

        bob = 7 * math.sin(t * 0.75)
        self.draw_orbit(base, 420, 346, 165, 50, C["pink"], alpha=0.36, t=t, width=1, arcs=2, speed=24)
        draw_person(base, st, "full", 420, 343 + bob, 545, t, f.kick_env,
                    rot=-2.0 + 1.0 * math.sin(t * 0.5), bob=bob)

    def _love_qa(self, base, t, f):
        st = self.store
        self.sky(base, t, f, "deep", intensity=1.05, aurora=0.82, constellations=0.5, blob=1.05)
        uikit.chrome(base, 0.95, menu=True, activity=True, panel=False)
        x, y, w, h = 688, 78, 544, 486
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        paste_fade(ov, uikit.panel_tile(w, h, 20, "glass"), x, y, 1.0)
        d.text((x + 24, y + 34), "Ask Gemini", font=get_font("sans_bold", 22),
               fill=(240, 244, 255, 250), anchor="lm")
        d.text((x + 24, y + 60), "love.qa  /  session 02", font=get_font("mono", 10),
               fill=(150, 168, 198, 215), anchor="lm")
        # user bubble
        k = smoothstep(181.018, 181.35, t)
        d.rounded_rectangle((x + 28, y + 86, x + 430, y + 140), radius=14,
                            fill=(46, 36, 70, int(210 * k)), outline=(*C["pink"], int(110 * k)), width=1)
        d.text((x + 44, y + 104), "Question me: what is love?", font=get_font("sans", 14),
               fill=(238, 240, 255, int(240 * k)), anchor="lm")
        d.text((x + 44, y + 126), "you  ·  now", font=get_font("mono", 8),
               fill=(160, 150, 190, int(190 * k)), anchor="lm")
        # answer bubble, typed
        ans = "I can answer all lo-o-ove."
        n = int(clamp((t - 182.75) / 1.0) * len(ans))
        ka = smoothstep(182.752, 183.05, t)
        d.rounded_rectangle((x + 110, y + 158, x + w - 28, y + 236), radius=14,
                            fill=(18, 44, 66, int(215 * ka)), outline=(*C["cyan"], int(120 * ka)), width=1)
        d.text((x + 128, y + 178), "Gemini  ·  4 Argon", font=get_font("mono", 8),
               fill=(*C["cyan"], int(200 * ka)), anchor="lm")
        shown = ans[:n]
        d.text((x + 128, y + 204), shown, font=get_font("sans_bold", 16),
               fill=(240, 247, 255, int(250 * ka)), anchor="lm")
        if int(t * 3) % 2 == 0:
            tw = get_font("sans_bold", 16).getlength(shown)
            d.rectangle((x + 130 + tw, y + 193, x + 132 + tw, y + 215), fill=(*C["cyan"], int(220 * ka)))
        # suggestion chips
        chips = ["how to love", "proof of existence", "algebraic expression"]
        cx0 = x + 30
        for i, chip in enumerate(chips):
            kc = smoothstep(181.7 + i * 0.25, 182.0 + i * 0.25, t)
            cw = get_font("sans", 11).getlength(chip) + 26
            d.rounded_rectangle((cx0, y + 262, cx0 + cw, y + 292), radius=15,
                                fill=(255, 255, 255, int(14 * kc)),
                                outline=(*C["cyan"], int(110 * kc)), width=1)
            d.text((cx0 + cw / 2, y + 277), chip, font=get_font("sans", 11),
                   fill=(210, 225, 245, int(230 * kc)), anchor="mm")
            cx0 += cw + 10
        # thinking / context log
        d.text((x + 30, y + 330), "context:  128 lessons  ·  0 skipped", font=get_font("mono", 10),
               fill=(150, 168, 198, 205), anchor="lm")
        d.text((x + 30, y + 354), "answer:    complete" if t > 183.8 else "answer:    thinking...",
               font=get_font("mono", 10), fill=(*(C["green"] if t > 183.8 else C["dim"]), 210), anchor="lm")
        d.text((x + 30, y + 378), "// you can ask me anything, even this", font=get_font("mono", 9),
               fill=(120, 140, 170, 190), anchor="lm")
        # input box
        d.rounded_rectangle((x + 24, y + h - 82, x + w - 24, y + h - 24), radius=14,
                            fill=(255, 255, 255, 12), outline=(255, 255, 255, 70), width=1)
        d.text((x + 42, y + h - 53), "Ask anything, @ to mention, / for actions", font=get_font("sans", 11),
               fill=(150, 165, 190, 210), anchor="lm")
        d.ellipse((x + w - 62, y + h - 68, x + w - 32, y + h - 38), fill=(40, 46, 64, 230))
        send = uikit.icon_tile("send", 16, (225, 235, 250), 220)
        paste_fade(ov, send, x + w - 54, y + h - 60, 1.0)
        base.paste(ov, (0, 0), ov)

        bob = 7 * math.sin(t * 0.8)
        self.draw_orbit(base, 380, 346, 160, 48, C["cyan"], alpha=0.36, t=t, width=1, arcs=2, speed=24)
        draw_person(base, st, "full", 380, 343 + bob, 520, t, f.kick_env,
                    rot=-1.8 + 1.0 * math.sin(t * 0.55), bob=bob)

    def _love_algebra(self, base, t, f):
        st = self.store
        self.sky(base, t, f, "violet", intensity=1.08, aurora=0.88, constellations=0.45, blob=1.1)
        uikit.chrome(base, 0.9, menu=True, activity=True, panel=False)
        tracked_gradient(base, "love = ∫ (you · t) dt", get_font("sans_bold", 40), 838, 172,
                         GRAD2, tracking=1.0, alpha=0.96, glow=0.7)
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        d.text((838, 216), "the only integral where you are constant", font=get_font("mono", 11),
               fill=(180, 196, 225, 215), anchor="mm")
        for j, line in enumerate(["const love = integrate(you, t);",
                                  "// converges for every t > 0",
                                  "// result: trapped"]):
            d.text((620, 276 + j * 24), line, font=get_font("mono", 11),
                   fill=(170, 190, 220, 210) if j else (170, 215, 255, 225), anchor="lm")
        base.paste(ov, (0, 0), ov)
        gfx.draw_heart(base, 930, 438, 118, t, alpha=0.95, color_a=C["pink"], color_b=C["amber"])
        self.draw_orbit(base, 930, 438, 172, 58, C["pink"], alpha=0.35, t=t, width=1, arcs=2, speed=26)
        bob = 7 * math.sin(t * 0.8)
        self.draw_orbit(base, 300, 346, 158, 48, C["purple"], alpha=0.34, t=t, width=1, arcs=2, speed=22)
        draw_person(base, st, "full", 300, 343 + bob, 520, t, f.kick_env,
                    rot=-1.8 + 1.0 * math.sin(t * 0.55), bob=bob)

    def _love_orbit(self, base, t, f):
        st = self.store
        self.sky(base, t, f, "deep", intensity=1.0, aurora=0.72, constellations=0.55, blob=1.0)
        uikit.chrome(base, 0.65, menu=True, activity=False)
        cx0, cy0 = 640, 306
        tighten = smoothstep(190.604, 192.25, t)
        rx = lerp(252, 208, tighten)
        ry = lerp(74, 62, tighten)
        # "you" star
        g = st.glow((190, 235, 255), 88, 1.0, 1.9)
        paste_fade(base, g, cx0 - 88, cy0 - 88, 0.8)
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        star4(d, cx0, cy0, 16 + 4 * f.kick_env, (255, 255, 255, 255), 0.24)
        d.text((cx0, cy0 + 34), "you", font=get_font("mono", 10), fill=(210, 235, 255, 220), anchor="mm")
        # orbit rings
        for k in range(3 if t >= 190.604 else 1):
            rr = rx + k * 30
            d.ellipse((cx0 - rr, cy0 - ry - k * 8, cx0 + rr, cy0 + ry + k * 8),
                      outline=(*mix(C["cyan"], C["pink"], k / 3), int(110 - k * 25)), width=1)
        # trail + her
        ang = t * 0.62
        for j in range(18):
            a = ang - j * 0.045
            x = cx0 + math.cos(a) * rx
            y = cy0 + math.sin(a) * ry
            rad = 1.2 + 2.2 * (1 - j / 18)
            col = gradient_color(GRAD2, j / 18)
            d.ellipse((x - rad, y - rad, x + rad, y + rad), fill=(*col, int(190 * (1 - j / 22))))
        px = cx0 + math.cos(ang) * rx
        py = cy0 + math.sin(ang) * ry - 40
        base.paste(ov, (0, 0), ov)
        self.draw_orbit(base, cx0, cy0, rx, ry, C["pink"], alpha=0.4, t=t, width=1, arcs=2, speed=30)
        draw_person(base, st, "full", px, py, 356, t, f.kick_env,
                    rot=2.0 * math.sin(t * 0.6), bob=4 * math.sin(t * 1.1), aura_alpha=0.85)
        # labels
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        ka = smoothstep(188.294, 188.7, t)
        d.text((64, 92), "you are free", font=get_font("mono_bold", 13),
               fill=(*C["green"], int(230 * ka)), anchor="lm")
        d.text((64, 116), "// no ring holds you", font=get_font("mono", 9),
               fill=(140, 165, 190, int(200 * ka)), anchor="lm")
        kb = smoothstep(189.582, 190.0, t)
        d.text((64, 150), "I am trapped", font=get_font("mono_bold", 13),
               fill=(*C["pink"], int(230 * kb)), anchor="lm")
        d.text((64, 174), "// in lo-o-ove", font=get_font("mono", 9),
               fill=(180, 150, 180, int(200 * kb)), anchor="lm")
        if t >= 190.604:
            kk = smoothstep(190.604, 191.0, t)
            d.text((640, 70), "Trapped in lo-o-ove", font=get_font("mono", 11),
                   fill=(235, 200, 230, int(210 * kk)), anchor="mm")
        base.paste(ov, (0, 0), ov)
        # faint orbiting hearts
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        for k in range(7):
            q = ((t * 0.28 + k / 7.0) % 1.0)
            hx = 300 + hash01(k, 2.0) * 680
            hy = 480 - q * 360
            hcol = mix(C["pink"], C["amber"], hash01(k, 4.0))
            sz = 2 + 2.4 * (1 - q)
            d.polygon([(hx, hy), (hx - sz, hy - sz * 0.8), (hx - sz * 0.6, hy - sz * 1.4),
                       (hx, hy - sz * 0.9), (hx + sz * 0.6, hy - sz * 1.4), (hx + sz, hy - sz * 0.8)],
                      fill=(*hcol, int(130 * (1 - q) + 30)))
        base.paste(ov, (0, 0), ov)

    def _love_calm(self, base, t, f):
        st = self.store
        self.sky(base, t, f, "deep", intensity=0.98, aurora=0.55, constellations=0.55, blob=0.95)
        uikit.chrome(base, 0.42, menu=True, activity=False)
        tracked_gradient(base, "lo-o-ove", get_font("title", 46), 640, 70, GRAD2,
                         tracking=14, alpha=0.16 + 0.03 * math.sin(t * 0.3), shadow=False)
        # a quiet planet on the right
        self.draw_planet(base, t, f, 1018, 244, 64, C["pink"], alpha=0.85, spin=0.35)
        self.draw_orbit(base, 1018, 244, 118, 38, C["pink"], alpha=0.28, t=t, width=1, arcs=2, speed=16)
        # orbiting "you" star
        ang = t * 0.30
        tg = st.glow(C["cyan"], 34, 1.0, 1.8)
        tx = 552 + math.cos(ang) * 236
        ty = 350 + math.sin(ang) * 78
        paste_fade(base, tg, tx - 34, ty - 34, 0.7)
        bob = 9 * math.sin(t * 0.55)
        self.draw_orbit(base, 552, 350, 248, 84, C["cyan"], alpha=0.26, t=t, width=1, arcs=2, speed=12)
        draw_person(base, st, "full", 552, 350 + bob, 552, t, f.kick_env,
                    rot=-1.5 + 1.2 * math.sin(t * 0.38), bob=bob, aura_alpha=0.88)
        # drifting hearts / stars
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        for k in range(10):
            q = ((t * 0.10 + k / 10.0) % 1.0)
            hx = 130 + hash01(k, 3.0) * 1000
            hy = 560 - q * 380
            col = mix(C["pink"], C["amber"], hash01(k, 5.0))
            sz = 1.6 + 2.6 * (1 - q)
            d.ellipse((hx - sz, hy - sz, hx + sz, hy + sz), fill=(*col, int(140 * (0.4 + 0.6 * abs(math.sin(t * 0.8 + k))))))
        base.paste(ov, (0, 0), ov)
        # messages from the agent (Antigravity panel)
        msgs = [(194.0, "Take your time."), (197.2, "The orbit is stable. I'll wait."),
                (200.4, "You are free. I am still here."), (203.2, "One more execution?")]
        msg = None
        for ts, text in msgs:
            if t >= ts:
                msg = (ts, text)
        if msg:
            fade = min(1.0, (t - msg[0]) / 0.4)
            ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            d = ImageDraw.Draw(ov)
            paste_fade(ov, uikit.panel_tile(266, 98, 16, "glass"), 962, 422, fade)
            d.text((980, 444), "Gemini 4 Argon", font=get_font("mono", 9),
                   fill=(*C["cyan"], int(210 * fade)), anchor="lm")
            d.text((980, 466), msg[1], font=get_font("sans", 12),
                   fill=(235, 240, 250, int(240 * fade)), anchor="lm")
            d.text((980, 490), "Ask anything, @ to mention", font=get_font("mono", 8),
                   fill=(140, 158, 188, int(190 * fade)), anchor="lm")
            base.paste(ov, (0, 0), ov)
        # build toward the last execution
        if t > 203.8:
            build = smoothstep(203.8, 205.35, t)
            g = st.glow((255, 200, 235), 260, 1.0, 1.9)
            paste_fade(base, g, 552 - 260, 350 - 260, 0.45 * build)
            self.draw_orbit(base, 552, 350, 248 + 40 * build, 84 + 12 * build, C["pink"],
                            alpha=0.35 + 0.3 * build, t=t, width=2, arcs=3, speed=18)

    def _love_final(self, base, t, f):
        st = self.store
        self.sky(base, t, f, "rose", intensity=1.15, aurora=0.95, constellations=0.4, blob=1.15)
        uikit.chrome(base, 0.45, menu=True, activity=False)
        tracked_gradient(base, "Execution", get_font("title_black", 52), 640, 110, GRAD2,
                         tracking=6, alpha=0.55, glow=0.8)
        d0 = t - 205.372
        # expanding gentle rings
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        for k in range(4):
            q = clamp((d0 * 0.55 + k / 4.0) % 1.0)
            rr = 90 + q * 520
            d.ellipse((640 - rr, 352 - rr * 0.7, 640 + rr, 352 + rr * 0.7),
                      outline=(*mix(C["pink"], C["amber"], q), int(160 * (1 - q))), width=2)
        base.paste(ov, (0, 0), ov)
        self.draw_warp_streaks(base, t, origin=(640, 352), n=80, speed=0.9,
                               alpha=0.5 * (0.65 + 0.35 * f.flux_env),
                               color_a=C["pink"], color_b=C["amber"], seed=21)
        gfx.draw_heart(base, 640, 356, 150, t, alpha=0.22 + 0.1 * math.sin(t * 2.0),
                       color_a=C["pink"], color_b=C["amber"], width=2, particles=False)
        bob = 8 * math.sin(t * 0.9)
        draw_person(base, st, "full", 640, 350 + bob, 580, t, f.kick_env,
                    rot=-1.2 + 1.2 * math.sin(t * 0.7), bob=bob, aura_alpha=1.0)
        if 0 <= d0 < 0.65:
            white_flash(base, 0.40 * (1 - d0 / 0.65) ** 2, (255, 235, 245))
        g = st.glow((255, 210, 240), 280, 1.0, 1.8)
        paste_fade(base, g, 640 - 280, 350 - 280, 0.36 * (1 - smoothstep(0.1, 1.0, d0)))

    def _love_credits(self, base, t, f):
        self.sky(base, t, f, "deep", intensity=0.9, aurora=0.5, constellations=0.5, blob=0.9)
        uikit.chrome(base, 0.35, menu=True, activity=False)
        la = smoothstep(206.6, 207.0, t)
        uikit.draw_logo(base, self.store, 640, 176, 104, "rainbow", alpha=la, glow=0.6)
        tracked_gradient(base, "world.execute(me);", get_font("title", 30), 640, 274, GRAD2,
                         tracking=2.2, alpha=la, glow=0.5)
        lines = [
            ("Song  ·  Mili — world.execute(me);", 206.95, "sans", 15, (212, 221, 244)),
            ("Character art  ·  ZipZipPipe (Gemini catgirl) — cut-out & recolour derivatives", 207.30, "sans", 14, (196, 208, 234)),
            ("Visual direction  ·  an unofficial homage to Google Antigravity", 207.65, "sans", 14, (196, 208, 234)),
            ("Original engine, choreography & rendering for this zero-g cut", 208.00, "sans", 14, (176, 190, 220)),
            ("Contains AI-generated content  ·  non-commercial fan work  ·  not affiliated", 208.35, "sans", 13, (160, 178, 208)),
            ("非官方同人  ·  含 AI 生成内容  ·  非商业", 208.70, "cjk", 14, (200, 190, 230)),
            ("Code MIT  ·  art & music not relicensed", 209.05, "mono", 11, (140, 158, 188)),
        ]
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        for i, (text, ts, kind, size, col) in enumerate(lines):
            a = smoothstep(ts, ts + 0.45, t)
            if a <= 0.005:
                continue
            d.text((640, 330 + i * 30), text, font=get_font(kind, size),
                   fill=(*col, int(238 * a)), anchor="mm")
        # mission complete + cursor
        ma = smoothstep(209.55, 210.0, t)
        if ma > 0:
            font = get_font("title", 20)
            label = "Mission complete"
            tw = font.getlength(label)
            d.text((640, 560), label, font=font, fill=(*C["cyan"], int(240 * ma)), anchor="mm")
            if int(t * 2.5) % 2 == 0:
                d.rectangle((640 + tw / 2 + 8, 548, 640 + tw / 2 + 18, 572), fill=(*C["cyan"], int(230 * ma)))
            d.text((640, 592), "Gemini 4 Argon Medium  ·  zero-g session  ·  4 agents idle",
                   font=get_font("mono", 10), fill=(150, 168, 198, int(200 * ma)), anchor="mm")
        base.paste(ov, (0, 0), ov)
