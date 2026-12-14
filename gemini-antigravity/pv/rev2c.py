"""Revision 2: Execution as sacrificial climax, and the love / letting-go ending.

Execution: she executes her other element/world versions (12 lives cards + six
remaining cores) to get you back; the dim H ember finally returns as a warm star,
then both are trapped in a C–H cage.  Love: she studies you, answers you, writes
love as bond(H,C), then lets H float free while she (C) stays bonded to your
empty place; the final "Execution" is a quiet self-execution, not an explosion.
"""
from __future__ import annotations

import math

from PIL import Image, ImageDraw

from . import config, gfx, uikit, webimg
from . import you as Y
from .chara import draw_person
from .fonts import get_font
from .gfx import (blackout, draw_cube, draw_firework, draw_heart,
                  paste_fade, tracked_gradient, white_flash)
from .rev2b import draw_tears
from .util import TAU, clamp, ease_in_out, ease_out, gradient_color, hash01, lerp, mix, smoothstep
from .you import (ELEMENTS, YOU_COL, YOU_HI, YOU_PINK, YOU_RED, draw_link,
                  draw_message, draw_paw, draw_toast, draw_you_balloon, draw_you_slot,
                  draw_you_star, element_card, element_shells, element_tile)

W, H = config.W, config.H
C = config.COL

LIVES = [
    ("Ar", "element", "Argon", "Argon", (174, 148, 255)),
    ("C", "element", "Carbon", "Carbon", (198, 212, 246)),
    ("Ne", "element", "Neon", "Neon", (255, 122, 218)),
    ("H", "element", "Hydrogen", "Hydrogen", (255, 180, 112)),
    ("CAT", "icon", "cat", "tabby world", (255, 180, 100)),
    ("EGG", "icon", "eggplant", "eggplant world", (190, 130, 255)),
    ("TOM", "icon", "tomato", "tomato world", (255, 120, 130)),
    ("GOD", "icon", "god", "God world", (255, 208, 120)),
    ("F", "text", None, "gender F", (255, 122, 218)),
    ("M", "text", None, "gender M", (160, 200, 255)),
    ("SIM", "text", None, "simulation", (160, 130, 255)),
    ("ME", "text", None, "this me", (255, 150, 190)),
]


def _mini_card(base, x, y, w, h, label, kind="text", icon=None, key=None, color=(200, 210, 230),
               fade=1.0, state="queued", t=0.0, symbol=None):
    a = clamp(fade)
    if a <= 0.01:
        return
    if state == "queued":
        style = "dark"
    elif state in ("dead",):
        style = "dark"
    elif state == "burning":
        style = "red"
    else:
        style = "glass"
    paste_fade(base, uikit.panel_tile(int(w), int(h), 12, style), x, y, a)
    ts = int(h - 22)
    cx = x + w / 2
    if kind == "element":
        tile = element_tile(ts, label, True)
        paste_fade(base, tile, cx - ts / 2, y + 3, a * (0.6 if state == "dead" else 1.0))
    elif kind == "icon":
        photo_key = {"cat": "cat_pandora", "eggplant": "eggplant_solanum",
                     "tomato": "tomato", "god": "god_eye"}.get(icon)
        if photo_key:
            webimg.photo_tile(base, photo_key, cx - ts / 2, y + 3, ts, t,
                              alpha=a * (0.55 if state == "dead" else 1.0),
                              radius=8, border=False)
    else:
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        d.rounded_rectangle((cx - ts * 0.42, y + 4, cx + ts * 0.42, y + 4 + ts * 0.84),
                            radius=8, fill=(12, 16, 30, int(190 * a)),
                            outline=(*color, int(170 * a)), width=1)
        d.text((cx, y + 4 + ts * 0.42), symbol or label[:2], font=get_font("title_black", 15),
               fill=(*color, int(230 * a)), anchor="mm")
        base.paste(ov, (0, 0), ov)
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    d.text((cx, y + h - 10), label, font=get_font("mono", 7),
           fill=(*color, int((200 if state != "dead" else 110) * a)), anchor="mm")
    if state == "dead":
        d.line((cx - 18, y + 22, cx + 18, y + 48), fill=(*C["red"], int(170 * a)), width=2)
        d.line((cx + 18, y + 22, cx - 18, y + 48), fill=(*C["red"], int(170 * a)), width=2)
    if state == "burning":
        g = 0.5 + 0.5 * abs(math.sin(t * 12))
        d.ellipse((cx - 28, y + 2, cx + 28, y + h - 18),
                  outline=(*C["red"], int(130 * a * g)), width=2)
        for k in range(7):
            ang = k * TAU / 7 + t * 3
            px, py = cx + math.cos(ang) * 36, y + h * 0.42 + math.sin(ang) * 26
            d.ellipse((px - 1.5, py - 1.5, px + 1.5, py + 1.5),
                      fill=(255, 205, 150, int(200 * a * g)))
    base.paste(ov, (0, 0), ov)


class Rev2C:
    # ======================================================================
    # 147.8–177.3 s : EXECUTION
    # ======================================================================
    def scene_execution(self, base, t, f):
        if t < 162.595:
            self._exec2_rise(base, t, f)
        else:
            self._exec2_chorus(base, t, f)

    def _exec2_rise(self, base, t, f):
        st = self.store
        T = self.timing
        ids = list(range(67, 79))
        starts = [T.by_id[i]["start"] for i in ids]
        k = sum(1 for s in starts if s <= t)

        self.sky(base, t, f, "violet", intensity=1.0 + 0.15 * k / 12, aurora=0.80 + 0.15 * k / 12,
                 constellations=0.45, blob=1.05)
        uikit.chrome(base, 0.92, menu=True, activity=True, panel=False)

        # HUD: Orchestrator and the count
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        d.text((640, 58), "Orchestrator  ·  12 versions / lives", font=get_font("mono", 10),
               fill=(185, 195, 220, 215), anchor="mm")
        d.text((44, 64), "execution", font=get_font("mono", 9),
               fill=(150, 165, 195, 195), anchor="lm")
        d.text((44, 82), f"{k:02d} / 12", font=get_font("title_black", 20),
               fill=(255, 228, 205, 240), anchor="lm")
        base.paste(ov, (0, 0), ov)

        # name the life currently being executed (top centre, under the HUD)
        target = None
        for i, s in enumerate(starts):
            nxt = starts[i + 1] if i < len(starts) - 1 else 159.204
            if s <= t < nxt:
                target = (i, s, nxt)
                break
        if target is not None:
            i, s, nxt = target
            label = LIVES[i][3]
            accent = LIVES[i][4]
            kk = smoothstep(s, s + 0.10, t) * (1 - smoothstep(nxt - 0.10, nxt, t))
            if kk > 0.01:
                ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                d = ImageDraw.Draw(ov)
                font = get_font("mono_bold", 12)
                prefix = "executing  ·  "
                total_w = font.getlength(prefix) + font.getlength(label)
                x0 = 640 - total_w / 2
                d.text((x0 + 1, 81), prefix, font=font, fill=(0, 0, 0, 160), anchor="lm")
                d.text((x0, 80), prefix, font=font, fill=(232, 212, 202, int(225 * kk)), anchor="lm")
                d.text((x0 + font.getlength(prefix) + 1, 81), label, font=font, fill=(0, 0, 0, 160), anchor="lm")
                d.text((x0 + font.getlength(prefix), 80), label, font=font, fill=(*accent, int(245 * kk)), anchor="lm")
                d.line((x0 - 34, 80, x0 - 12, 80), fill=(*accent, int(120 * kk)), width=1)
                d.line((x0 + total_w + 12, 80, x0 + total_w + 34, 80), fill=(*accent, int(120 * kk)), width=1)
                base.paste(ov, (0, 0), ov)

        # the 12 lives / worlds she executes (two columns of six)
        for i, (label, kind, icon, name, color) in enumerate(LIVES):
            col, row = divmod(i, 6)
            x = 42 if col == 0 else 1118
            y = 106 + row * 68
            s = starts[i]
            if t < s:
                state = "queued"
            elif t < s + 0.50:
                state = "burning"
            else:
                state = "dead"
            fade = 0.50 if state == "queued" else (0.44 if state == "dead" else 1.0)
            _mini_card(base, x, y, 120, 62, label, kind, icon, label, color, fade,
                       state, t, symbol=label if kind == "text" else None)
            # she reaches a red thread to the life she is executing
            if state == "burning":
                draw_link(base, (640, 345), (x + 60, y + 30), t, C["red"], 0.55,
                          dotted=False, width=1, sag=20, n=24)

        # the dim H ember she is trying to bring back
        hx, hy = 360, 465
        ea = 0.30 + 0.05 * math.sin(t * 2.0)
        draw_you_star(base, st, hx, hy, t, size=0.72, alpha=ea, show_you=True, dim=0.85)
        Y.draw_toast(base, 310, 512, 210, "you · ember", None, YOU_COL, 0.85, 36)
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        d.arc((hx - 76, hy - 76, hx + 76, hy + 76), 190, 350, fill=(255, 200, 160, 120), width=2)
        base.paste(ov, (0, 0), ov)

        # character: flinching with each execution, tears, red aura
        beat = min([(t - s) for s in starts if s <= t] or [9.0])
        jitter = 3.5 * math.exp(-beat * 9) * math.sin(t * 42)
        bob = 7 * math.sin(t * 1.0)
        style = "full"
        draw_person(base, st, style, 640 + jitter, 350 + bob, 500, t, f.kick_env,
                    rot=-1.4 + 1.2 * math.sin(t * 0.8) + 2.0 * math.exp(-beat * 8), bob=bob,
                    aura_alpha=0.9)
        if t >= 149.5:
            draw_tears(base, st, 640, 350 + bob, 500, style, t, alpha=0.85)
        # a red flare with each life
        if any(0 <= t - s < 0.30 for s in starts):
            white_flash(base, 0.08 * math.exp(-min(t - s for s in starts if s <= t) * 8),
                        (255, 90, 100))

        # six remaining cores light as the count Ein/dos/trios/ne/fem/liu advances
        token_words = []
        for tid in (79, 80, 81):
            token_words.extend(T.by_id[tid]["words"])
        token_starts = [w["start"] for w in token_words][:6]
        if t >= token_starts[0] - 0.1:
            labels = [("Ar", "element"), ("C", "element"), ("H", "element"),
                      ("Ne", "element"), ("Me", "text"), ("Heart", "text")]
            for i, (label, kind) in enumerate(labels):
                ang = i * TAU / 6 - 1.1
                tx = 640 + math.cos(ang) * 330
                ty = 350 + math.sin(ang) * 178
                lit = t >= token_starts[i]
                fade = 1.0 if lit else 0.45
                _mini_card(base, tx - 45, ty - 31, 90, 62, label, kind,
                           None, label, YOU_COL if i >= 4 else ELEMENTS[label]["color"] if label in ELEMENTS else C["pink"],
                           fade, "queued" if not lit else "glass", t,
                           symbol=label if kind == "text" else None)
                if lit:
                    g = st.glow(YOU_COL if i >= 4 else ELEMENTS.get(label, {}).get("color", C["pink"]),
                                42, 1.0, 1.8)
                    paste_fade(base, g, tx - 42, ty - 42, 0.35)

        # final Execution of the rise: all six cores fuse; only the ember remains
        if 161.666 <= t < 162.595:
            k2 = smoothstep(161.666, 161.85, t)
            for kk in range(3):
                rr = 90 + kk * 80 + 80 * k2
                ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                d = ImageDraw.Draw(ov)
                d.ellipse((640 - rr, 360 - rr * 0.62, 640 + rr, 360 + rr * 0.62),
                          outline=(*mix(C["red"], C["amber"], kk / 3), int((160 - kk * 40) * k2)),
                          width=2)
                base.paste(ov, (0, 0), ov)
            white_flash(base, 0.20 * smoothstep(161.666, 162.1, t) * (1 - smoothstep(162.35, 162.595, t)),
                        (255, 225, 215))

        for s in starts + [token_starts[0], token_starts[2], token_starts[4], 161.666]:
            if 0 <= t - s < 0.18:
                white_flash(base, 0.08 * (1 - (t - s) / 0.18), (255, 235, 225))

    def _exec2_chorus(self, base, t, f):
        st = self.store
        T = self.timing
        t_give = T.by_id[84]["start"]       # 164.324 give them all the execution
        t_then = T.by_id[85]["start"]       # 166.184
        t_only = T.by_id[86]["start"]       # 167.945 be your only execution
        t_have = T.by_id[87]["start"]       # 169.680 if i can have you back
        t_run = T.by_id[88]["start"]        # 171.860 i will run the execution
        t_trap = T.by_id[89]["start"]       # 173.491 though we are trapped
        t_trap2 = T.by_id[90]["start"]      # 175.011 we are trapped, ah
        t_love = T.by_id[91]["start"]       # 177.442

        self.sky(base, t, f, "rose", intensity=1.25, aurora=1.0, constellations=0.5, blob=1.3,
                 star_density=1.0)
        uikit.chrome(base, 0.55, menu=True, activity=False)
        tracked_gradient(base, "EXECUTION", get_font("title_black", 118), 640, 334, gfx.GRAD,
                         tracking=9, alpha=0.08, shadow=False, glow=0.0)
        self.draw_warp_streaks(base, t, n=130, speed=1.25,
                               alpha=0.55 * (0.6 + 0.45 * f.flux_env), seed=11)
        self.draw_dust(base, t, n=90, alpha=0.65, speed=0.8, seed=5)
        for kk in range(2):
            self.draw_orbit(base, 640, 345, 340 + kk * 38, 142 + kk * 18,
                            C["amber"] if kk else C["pink"], alpha=0.4, t=t, width=1, arcs=3,
                            speed=48 + kk * 10)

        # remaining element cores orbit; they are executed one by one
        cores = [("Ar", ELEMENTS["Ar"]["color"]), ("C", ELEMENTS["C"]["color"]),
                 ("Ne", ELEMENTS["Ne"]["color"]), ("Me", C["pink"])]
        for i, (label, color) in enumerate(cores):
            ang = t * 0.45 + i * TAU / 4
            tx = 640 + math.cos(ang) * 340
            ty = 345 + math.sin(ang) * 160
            if label == "Me":
                alive = t < t_only + 0.25
            else:
                alive = t < t_give + 0.5
            if alive:
                kind = "element" if label in ELEMENTS else "text"
                state = "burning" if (t >= t_give and i < 3) or (label == "Me" and t >= t_only) else "glass"
                _mini_card(base, tx - 37, ty - 31, 74, 62, label, kind, None, label, color,
                           0.95, state, t, symbol=label if kind == "text" else None)
            elif t - (t_give if label != "Me" else t_only) < 0.8:
                # afterglow of the executed cores
                fade = 1 - clamp((t - (t_give if label != "Me" else t_only)) / 0.8)
                ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                d = ImageDraw.Draw(ov)
                for j in range(10):
                    a2 = j * TAU / 10 + t * 2
                    rr = 30 + 30 * (1 - fade)
                    d.ellipse((tx + math.cos(a2) * rr - 2, ty + math.sin(a2) * rr - 2,
                               tx + math.cos(a2) * rr + 2, ty + math.sin(a2) * rr + 2),
                              fill=(*mix(C["red"], C["amber"], j / 10), int(180 * fade)))
                base.paste(ov, (0, 0), ov)

        # character
        if t < t_have:
            style, alpha = "full", 0.96
        elif t < t_trap:
            style, alpha = "full_warm", 1.0
        elif t < t_trap2:
            style, alpha = "full_holo", 1.0
        else:
            style, alpha = "full", 1.0
        bob = 8 * math.sin(t * 1.1)
        draw_person(base, st, style, 640, 345 + bob, 610, t, f.kick_env,
                    rot=-1.5 + 1.5 * math.sin(t * (1.3 if t < t_have else -1.0)),
                    bob=bob, alpha=alpha, aura_alpha=1.0)
        if 162.595 <= t < t_have:
            draw_tears(base, st, 640, 345 + bob, 610, style, t, alpha=0.55)
        elif t >= t_have:
            # soft relief / happy heart at the return and the bond
            gfx.draw_heart(base, 820, 250 + 6 * math.sin(t * 1.5), 30, t, alpha=0.45,
                           color_a=C["pink"], color_b=C["amber"], width=2)

        # H before have you back: a dim ember (still you); after: a warm bright star in her arms
        if t < t_have:
            draw_you_star(base, st, 405, 445, t, size=0.76, alpha=0.28 + 0.05 * math.sin(t * 2),
                          show_you=True, dim=0.9)
            Y.draw_toast(base, 360, 492, 210, "you · ember", None, YOU_COL, 0.85, 36)
        else:
            hx, hy = 735, 408 + 5 * math.sin(t * 1.2)
            draw_link(base, (640, 365), (hx, hy), t, YOU_COL, 0.45, dotted=True, sag=-8)
            draw_you_star(base, st, hx, hy, t, size=1.0, alpha=1.0, show_you=True)
            if 0 <= t - t_have < 0.6:
                white_flash(base, 0.30 * (1 - (t - t_have) / 0.6), (255, 230, 205))

        # trapped: both inside a C–H cage
        if t >= t_trap:
            cage_a = 0.55 if t < t_trap2 else 0.70
            gfx.draw_cube(base, 640, 345, 268 if t < t_trap2 else 235, t, alpha=cage_a,
                          tint=C["pink"], fill=False)
            ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            d = ImageDraw.Draw(ov)
            for kk in range(3):
                rr = (285 if t < t_trap2 else 235) - kk * 28 + 4 * math.sin(t * 3 + kk)
                d.ellipse((640 - rr, 350 - rr * 0.48, 640 + rr, 350 + rr * 0.48),
                          outline=(*mix(C["pink"], C["cyan"], kk / 3),
                                   int(110 + 60 * math.sin(t * 2 + kk))), width=2)
            d.text((640, 64), "C–H  ·  trapped", font=get_font("mono", 11),
                   fill=(255, 220, 235, 210), anchor="mm")
            base.paste(ov, (0, 0), ov)

        # execution flashes
        for tid in (83, 84, 85, 86, 87, 88, 89, 90):
            s = T.by_id[tid]["start"]
            if 0 <= t - s < 0.18:
                white_flash(base, 0.07 * (1 - (t - s) / 0.18), (255, 235, 225))
        if 0 <= t - t_only < 0.4:
            white_flash(base, 0.18 * (1 - (t - t_only) / 0.4), (255, 225, 205))
        if 0 <= t - t_run < 0.35:
            white_flash(base, 0.14 * (1 - (t - t_run) / 0.35), (255, 235, 215))
        if t > t_love - 0.55:
            white_flash(base, 0.15 * smoothstep(t_love - 0.55, t_love, t), (255, 232, 232))

    # ======================================================================
    # 177.3–211.9 s : love
    # ======================================================================
    def scene_love(self, base, t, f):
        T = self.timing
        if t < T.by_id[93]["start"]:
            self._love2_study(base, t, f)
        elif t < T.by_id[95]["start"]:
            self._love2_qa(base, t, f)
        elif t < T.by_id[96]["start"]:
            self._love2_formula(base, t, f)
        elif t < T.by_id[98]["display_end"]:
            self._love2_orbit(base, t, f)
        elif t < T.by_id[100]["start"]:
            self._love2_guard(base, t, f)
        elif t < 206.6:
            self._love2_final(base, t, f)
        else:
            self._love2_credits(base, t, f)

    # ---- studying you / how to properly love --------------------------------
    def _love2_study(self, base, t, f):
        super()._love_artifacts(base, t, f)
        st = self.store
        hx, hy = 632, 388
        # scan ring around the subject
        a = smoothstep(177.442, 177.85, t)
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        for k in range(2):
            rr = 52 + k * 17 + 4 * math.sin(t * 1.6 + k)
            d.arc((hx - rr, hy - rr, hx + rr, hy + rr), (t * 50 + k * 120) % 360,
                  (t * 50 + k * 120 + 230) % 360, fill=(*YOU_COL, int(150 * a)), width=2)
        d.text((hx, hy + 88), "subject  ·  H", font=get_font("mono", 9),
               fill=(*YOU_COL, int(210 * a)), anchor="mm")
        base.paste(ov, (0, 0), ov)
        draw_link(base, (520, 330), (hx, hy), t, YOU_COL, 0.4, dotted=True, sag=18)
        draw_you_star(base, st, hx, hy, t, size=0.95, alpha=a, show_you=True)
        Y.draw_toast(base, 56, 512, 300, "observing you · lesson 01", "study", C["pink"], 0.85, 38)

    # ---- question me / I can answer all love --------------------------------
    def _love2_qa(self, base, t, f):
        super()._love_qa(base, t, f)
        st = self.store
        hx, hy = 610, 358
        a = smoothstep(181.018, 181.35, t)
        draw_link(base, (hx, hy), (760, 300), t, YOU_COL, 0.35, dotted=True, sag=-16)
        draw_you_star(base, st, hx, hy, t, size=0.88, alpha=a, show_you=True)
        if 182.752 <= t < 184.6:
            k = smoothstep(182.752, 183.1, t)
            gfx.draw_heart(base, hx, hy - 76, 26 + 3 * math.sin(t * 4), t, alpha=0.7 * k,
                           color_a=C["pink"], color_b=C["amber"], width=2)

    # ---- the algebraic expression of love: H + C -> love ---------------------
    def _love2_formula(self, base, t, f):
        st = self.store
        self.sky(base, t, f, "violet", intensity=1.08, aurora=0.88, constellations=0.45, blob=1.1)
        uikit.chrome(base, 0.9, menu=True, activity=True, panel=False)
        a = smoothstep(184.601, 185.0, t)
        tracked_gradient(base, "love = bond(H, C)", get_font("sans_bold", 39), 840, 168,
                         gfx.GRAD2, tracking=1.0, alpha=0.96 * a, glow=0.7)
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        d.text((840, 212), "H + C  →  love", font=get_font("mono", 14),
               fill=(220, 210, 240, int(225 * a)), anchor="mm")
        d.text((840, 242), "a bond that leaves H free", font=get_font("mono", 10),
               fill=(170, 185, 220, int(210 * a)), anchor="mm")
        base.paste(ov, (0, 0), ov)
        # heart around the bond
        gfx.draw_heart(base, 800, 366, 150, t, alpha=0.45 * a, color_a=C["pink"],
                       color_b=C["amber"], width=2, particles=False)
        # H star (you) and C atom (her) with a covalent bond
        hx, hy = 738, 368
        cx, cy = 858, 368
        Y.element_shells(base, cx, cy, 70, "C", t=t, fade=0.8 * a)
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        d.ellipse((cx - 26, cy - 26, cx + 26, cy + 26), fill=(10, 16, 32, int(235 * a)),
                  outline=(*ELEMENTS["C"]["color"], int(220 * a)), width=2)
        d.text((cx, cy), "C", font=get_font("title_black", 20), fill=(240, 244, 255, int(245 * a)),
               anchor="mm")
        d.text((hx, hy + 58), "H · you", font=get_font("mono", 10), fill=(*YOU_COL, int(220 * a)),
               anchor="mm")
        d.text((cx, cy + 58), "C · me", font=get_font("mono", 10), fill=(210, 225, 255, int(220 * a)),
               anchor="mm")
        for off in (-4, 4):
            d.line((hx + 32, hy + off, cx - 28, cy + off), fill=(255, 232, 210, int(220 * a)), width=2)
        base.paste(ov, (0, 0), ov)
        draw_you_star(base, st, hx, hy, t, size=0.95, alpha=a, show_you=True)
        self.draw_orbit(base, 800, 366, 190, 58, C["pink"], alpha=0.3 * a, t=t, width=1, arcs=2, speed=22)
        bob = 7 * math.sin(t * 0.8)
        self.draw_orbit(base, 300, 346, 158, 48, C["purple"], alpha=0.32, t=t, width=1, arcs=2, speed=22)
        draw_person(base, st, "full", 300, 343 + bob, 520, t, f.kick_env,
                    rot=-1.8 + 1.0 * math.sin(t * 0.55), bob=bob)
        Y.draw_toast(base, 56, 512, 360, "algebraic expression  ·  love = bond(H, C)", None,
                     C["pink"], 0.8 * a, 38)

    # ---- you are free / I am trapped -----------------------------------------
    def _love2_orbit(self, base, t, f):
        st = self.store
        T = self.timing
        self.sky(base, t, f, "deep", intensity=1.0, aurora=0.72, constellations=0.55, blob=1.0)
        uikit.chrome(base, 0.62, menu=True, activity=False)
        cx0, cy0 = 640, 318
        t_free = T.by_id[96]["start"]
        t_trap = T.by_id[97]["start"]
        t_love = T.by_id[98]["start"]
        tighten = smoothstep(t_love, 192.25, t)
        rx = lerp(252, 208, tighten)
        ry = lerp(74, 62, tighten)

        # the empty place where you were
        draw_you_slot(base, st, cx0, cy0, t, size=1.15, alpha=0.9, show_label=True)
        # carbon bond ring around your empty spot (she is C, bound to where H was)
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        ca = smoothstep(t_free, t_trap + 0.3, t)
        for k in range(6):
            ang = k * TAU / 6 + 0.3
            px, py = cx0 + math.cos(ang) * 78, cy0 + math.sin(ang) * 50
            d.line((cx0, cy0, px, py), fill=(*ELEMENTS["C"]["color"], int(120 * ca)), width=1)
            d.ellipse((px - 4, py - 4, px + 4, py + 4), fill=(*ELEMENTS["C"]["color"], int(200 * ca)))
        d.text((cx0, cy0 + 78), "C  ·  bonded to your empty place", font=get_font("mono", 10),
               fill=(206, 220, 250, int(210 * ca)), anchor="mm")
        base.paste(ov, (0, 0), ov)
        Y.element_card(base, 56, 96, 250, 88, "C", state="trapped · bonded", fade=0.9, t=t)

        # you: H balloon floating free
        if t < t_trap:
            q = clamp((t - t_free) / (t_trap - t_free))
            bx, by = lerp(cx0, 880, q), lerp(cy0, 220, q)
            bal = smoothstep(t_free, t_free + 0.3, t)
        elif t < t_love:
            q = clamp((t - t_trap) / (t_love - t_trap))
            bx, by = lerp(880, 1010, q), lerp(220, 170, q)
            bal = 1.0
        else:
            q = clamp((t - t_love) / (192.3 - t_love))
            bx, by = lerp(1010, 1100, q), lerp(170, 145, q)
            bal = 1.0
        draw_you_balloon(base, st, bx, by, t, size=0.95, alpha=bal, show_you=True)
        # a few free-floating hearts from her to you
        if t >= t_trap:
            Y.draw_link(base, (cx0 + 150, cy0 - 30), (bx + 20, by + 70), t, C["pink"], 0.25,
                        dotted=True, sag=-30)

        # she is the carbon orbit around your empty place
        self.draw_orbit(base, cx0, cy0, rx, ry, C["pink"], alpha=0.30, t=t, width=1, arcs=2, speed=30)
        ang = t * 0.62
        px = cx0 + math.cos(ang) * rx
        py = cy0 + math.sin(ang) * ry - 40
        for j in range(18):
            a2 = ang - j * 0.045
            x = cx0 + math.cos(a2) * rx
            y = cy0 + math.sin(a2) * ry
            rad = 1.2 + 2.2 * (1 - j / 18)
            col = gradient_color(gfx.GRAD2, j / 18)
            ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            d = ImageDraw.Draw(ov)
            d.ellipse((x - rad, y - rad, x + rad, y + rad),
                      fill=(*col, int(180 * (1 - j / 22))))
            base.paste(ov, (0, 0), ov)
        draw_person(base, st, "full", px, py, 356, t, f.kick_env,
                    rot=2.0 * math.sin(t * 0.6), bob=4 * math.sin(t * 1.1), aura_alpha=0.85)

        # labels
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        ka = smoothstep(188.294, 188.7, t)
        d.text((64, 240), "you are free", font=get_font("mono_bold", 13),
               fill=(*C["green"], int(230 * ka)), anchor="lm")
        d.text((64, 264), "H · one electron · drifting away", font=get_font("mono", 9),
               fill=(150, 175, 195, int(200 * ka)), anchor="lm")
        kb = smoothstep(189.582, 190.0, t)
        d.text((64, 300), "I am trapped", font=get_font("mono_bold", 13),
               fill=(*C["pink"], int(230 * kb)), anchor="lm")
        d.text((64, 324), "C · six bonds · none of them let go", font=get_font("mono", 9),
               fill=(190, 160, 190, int(200 * kb)), anchor="lm")
        base.paste(ov, (0, 0), ov)
        if t >= t_love:
            ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            d = ImageDraw.Draw(ov)
            d.text((640, 74), "Trapped in lo-o-ove", font=get_font("mono", 11),
                   fill=(235, 200, 230, 210), anchor="mm")
            base.paste(ov, (0, 0), ov)
        # a few rising hearts
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        for kk in range(7):
            q = ((t * 0.28 + kk / 7.0) % 1.0)
            hx2 = 300 + hash01(kk, 2.0) * 680
            hy2 = 500 - q * 360
            hcol = mix(C["pink"], C["amber"], hash01(kk, 4.0))
            sz = 2 + 2.4 * (1 - q)
            d.polygon([(hx2, hy2), (hx2 - sz, hy2 - sz * 0.8), (hx2 - sz * 0.6, hy2 - sz * 1.4),
                       (hx2, hy2 - sz * 0.9), (hx2 + sz * 0.6, hy2 - sz * 1.4),
                       (hx2 + sz, hy2 - sz * 0.8)], fill=(*hcol, int(110 * (1 - q) + 30)))
        base.paste(ov, (0, 0), ov)

    # ---- the long instrumental: guarding your empty place, letting H go ------
    def _love2_guard(self, base, t, f):
        st = self.store
        T = self.timing
        t0 = T.by_id[98]["display_end"]      # 192.375
        # slow aurora / nebula breathing
        br = 0.55 + 0.10 * math.sin((t - t0) * 0.55)
        self.sky(base, t, f, "deep", intensity=0.85 + 0.15 * br, aurora=br + 0.25,
                 constellations=0.55, blob=0.9)
        uikit.chrome(base, 0.38, menu=True, activity=False)
        tracked_gradient(base, "lo-o-ove", get_font("title", 40), 640, 70, gfx.GRAD2,
                         tracking=14, alpha=0.12 + 0.03 * math.sin(t * 0.3), shadow=False)

        cx0, cy0 = 700, 365
        # H balloon, free and far away
        bx = 1112 + 6 * math.sin(t * 0.25)
        by = 150 + 5 * math.sin(t * 0.33)
        draw_you_balloon(base, st, bx, by, t, size=0.75, alpha=0.88, show_you=True)
        # empty H place + carbon bond ring
        draw_you_slot(base, st, cx0, cy0, t, size=1.15, alpha=0.85, show_label=True)
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        for k in range(6):
            ang = k * TAU / 6 + 0.3
            px, py = cx0 + math.cos(ang) * 86, cy0 + math.sin(ang) * 56
            d.line((cx0, cy0, px, py), fill=(*ELEMENTS["C"]["color"], 110), width=1)
            d.ellipse((px - 4, py - 4, px + 4, py + 4), fill=(*ELEMENTS["C"]["color"], 195))
        base.paste(ov, (0, 0), ov)
        Y.element_card(base, 56, 96, 250, 88, "C", state="bonded · will stay", fade=0.88, t=t)

        # memories she made for you orbit the empty place
        mem = [("photo", "eggplant_ronde", C["purple"]),
               ("photo", "tomato", (255, 120, 130)),
               ("photo", "cat_pandora", C["amber"]),
               ("photo", "cat_sleep", C["amber"]),
               ("photo", "god_eye", C["amber"]),
               ("photo", "bastet", C["amber"]),
               ("element", "Ar", C["purple"]), ("element", "Ne", C["pink"])]
        mem_a = smoothstep(192.4, 193.0, t) * (0.42 + 0.3 * smoothstep(198.5, 200.0, t))
        for i, (kind, name, color) in enumerate(mem):
            ang = t * 0.22 + i * TAU / len(mem)
            px, py = cx0 + math.cos(ang) * (150 + i * 4), cy0 + math.sin(ang) * (100 + i * 3)
            if kind == "photo":
                webimg.photo_tile(base, name, px - 19, py - 19, 38, t, alpha=mem_a,
                                  radius=8, border=True)
            else:
                tile = element_tile(36, name, True)
                paste_fade(base, tile, px - 18, py - 18, mem_a)

        # studying-love notes: listening / staying / not caging
        na = smoothstep(195.0, 195.5, t) * (1 - smoothstep(203.7, 204.3, t))
        if na > 0.01:
            paste_fade(base, uikit.panel_tile(310, 150, 16, "glass"), 940, 408, na)
            ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            d = ImageDraw.Draw(ov)
            d.text((962, 430), "how to properly love", font=get_font("sans_bold", 15),
                   fill=(238, 243, 255, int(240 * na)), anchor="lm")
            for j, line in enumerate(["04  ·  listen", "05  ·  stay, don't cage",
                                      "06  ·  let H be free"]):
                kk = smoothstep(195.4 + j * 0.8, 195.8 + j * 0.8, t)
                d.text((962, 462 + j * 26), line, font=get_font("mono", 10),
                       fill=(*[C["cyan"], C["pink"], C["amber"]][j], int(210 * na * kk)), anchor="lm")
            base.paste(ov, (0, 0), ov)

        # she stays beside the empty place; never chases the H balloon
        char_x, char_y = 470, 350
        bob = 6 * math.sin(t * 0.45)
        draw_person(base, st, "full", char_x, char_y + bob, 500, t, f.kick_env,
                    rot=-1.4 + 1.0 * math.sin(t * 0.32), bob=bob, aura_alpha=0.85)
        if 197.0 <= t < 203.8:
            draw_tears(base, st, char_x, char_y + bob, 500, "full", t, alpha=0.32)

        # her slow breathing pulse reaches halfway to H, then fades — she lets you go
        if 198.2 <= t < 201.6:
            q = clamp((t - 198.2) / 2.2)
            ex, ey = lerp(570, bx - 60, q), lerp(290, by + 80, q)
            Y.draw_link(base, (560, 300), (ex, ey), t, C["pink"], 0.40 * (1 - q * 0.7), dotted=True, sag=-30)
            pa = 1 - abs(clamp((t - 198.2) / 1.8) * 2 - 1)
            g = st.glow(YOU_PINK, 40, 1.0, 1.8)
            paste_fade(base, g, ex - 40, ey - 40, 0.5 * pa)

        # a gentle memory montage of the two of you, fading with the long silence
        if 201.6 <= t < 204.4:
            k = smoothstep(201.6, 202.2, t) * (1 - smoothstep(203.8, 204.4, t))
            ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            d = ImageDraw.Draw(ov)
            for i in range(10):
                q = ((t * 0.16 + i / 10) % 1.0)
                x = 240 + hash01(i, 5.0) * 760
                y = 540 - q * 300
                d.ellipse((x - 1.5, y - 1.5, x + 1.5, y + 1.5),
                          fill=(*mix(YOU_COL, C["pink"], q), int(110 * k)))
            base.paste(ov, (0, 0), ov)

        # final breath: the H card is held to her chest
        if t >= 204.4:
            a = smoothstep(204.4, 205.0, t)
            Y.element_card(base, 365, 438, 226, 82, "H", state="my proof · my love",
                           fade=0.92 * a, t=t)
            draw_you_balloon(base, st, bx, by, t, size=0.75, alpha=0.88, show_you=True)
            if t >= 205.0:
                g = st.glow((255, 200, 230), 170, 1.0, 1.9)
                paste_fade(base, g, char_x - 170, char_y - 170, 0.35 * smoothstep(205.0, 205.37, t))

    # ---- final Execution: quiet self-execution, not an explosion ------------
    def _love2_final(self, base, t, f):
        st = self.store
        self.sky(base, t, f, "rose", intensity=0.9, aurora=0.62, constellations=0.4, blob=0.9)
        uikit.chrome(base, 0.28, menu=True, activity=False)
        tracked_gradient(base, "Execution", get_font("title_black", 46), 640, 104, gfx.GRAD2,
                         tracking=5, alpha=0.42, glow=0.6)

        cx, cy = 520, 350
        empty_x, empty_y = 760, 365
        # H balloon remains free, far away
        draw_you_balloon(base, st, 1120, 142, t, size=0.72, alpha=0.88, show_you=True)
        draw_you_slot(base, st, empty_x, empty_y, t, size=1.1, alpha=0.85, show_label=True)
        # C ring around your empty place
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        for k in range(6):
            ang = k * TAU / 6 + 0.3
            px, py = empty_x + math.cos(ang) * 82, empty_y + math.sin(ang) * 53
            d.line((empty_x, empty_y, px, py), fill=(*ELEMENTS["C"]["color"], 115), width=1)
            d.ellipse((px - 4, py - 4, px + 4, py + 4), fill=(*ELEMENTS["C"]["color"], 195))
        base.paste(ov, (0, 0), ov)

        # character; she holds your H card to her heart
        draw_person(base, st, "full", cx, cy + 4 * math.sin(t * 0.5), 540, t, f.kick_env,
                    rot=-1.2 + 0.6 * math.sin(t * 0.4), aura_alpha=0.8)
        Y.element_card(base, 452, 404, 202, 76, "H", state="held to my heart", fade=0.96, t=t)
        # quiet execution control and her paw on it
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        d.rounded_rectangle((600, 468, 812, 530), radius=31, fill=(18, 16, 32, 205),
                            outline=(*C["pink"], 160), width=2)
        d.text((706, 492), "self-execute" if t < 205.72 else "released", font=get_font("mono_bold", 11),
               fill=(255, 225, 235, 230), anchor="mm")
        d.text((706, 510), "quiet · let go", font=get_font("mono", 8),
               fill=(170, 160, 190, 200), anchor="mm")
        base.paste(ov, (0, 0), ov)
        press = smoothstep(205.55, 205.75, t)
        if press > 0.01:
            draw_paw(base, 706, 486, 0.88, press * 0.95, (255, 190, 220))
        if t >= 205.75:
            # a soft expanding pulse; a single tiny star quietly goes out
            q = clamp((t - 205.75) / 0.8)
            ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            d = ImageDraw.Draw(ov)
            for k in range(3):
                rr = 120 + k * 70 + q * 210
                d.ellipse((cx - rr, cy - rr * 0.7, cx + rr, cy + rr * 0.7),
                          outline=(*mix(C["pink"], C["amber"], k / 3), int((90 - k * 25) * (1 - q))),
                          width=2)
            base.paste(ov, (0, 0), ov)
            g = st.glow((255, 210, 225), 220, 1.0, 1.9)
            paste_fade(base, g, cx - 220, cy - 220, 0.28 * (1 - q))
        Y.draw_toast(base, 900, 470, 300, "self-execution · quiet", "let go", C["pink"],
                     0.85 * smoothstep(205.4, 205.9, t), 38)

    # ---- credits -------------------------------------------------------------
    def _love2_credits(self, base, t, f):
        self.sky(base, t, f, "deep", intensity=0.9, aurora=0.5, constellations=0.5, blob=0.9)
        uikit.chrome(base, 0.30, menu=True, activity=False)
        a = smoothstep(206.6, 207.0, t)
        uikit.draw_logo(base, self.store, 640, 146, 92, "rainbow", alpha=a, glow=0.55)
        tracked_gradient(base, "world.execute(me);", get_font("title", 28), 640, 236, gfx.GRAD2,
                         tracking=2.0, alpha=a, glow=0.5)
        # H and C as the final motif
        Y.draw_you_balloon(base, self.store, 1118, 142, t, size=0.58, alpha=0.55, show_you=False)
        Y.element_card(base, 58, 96, 208, 78, "C", state="still here", fade=0.55, t=t,
                       show_shells=False)
        lines = [
            ("Song  ·  Mili — world.execute(me);", 206.95, "sans", 13, (212, 221, 244)),
            ("Character art  ·  ZipZipPipe (Gemini catgirl) — cut-out & recolour derivatives", 207.30, "sans", 12.5, (196, 208, 234)),
            ("Visual direction  ·  an unofficial homage to Google Antigravity", 207.65, "sans", 12.5, (196, 208, 234)),
            ("Argon / Carbon / Hydrogen / Neon — Gemini 4 element naming (community + observed); this film's own story", 208.00, "sans", 11.5, (176, 190, 220)),
            ("哈基米 · 先出图 · 哈气 · 美国豆包 — community impressions, fan interpretation, not official canon", 208.35, "cjk", 11.5, (200, 190, 230)),
            ("Contains AI-generated content  ·  non-commercial fan work  ·  not affiliated", 208.70, "sans", 11.5, (160, 178, 208)),
            ("非官方同人  ·  含 AI 生成内容  ·  非商业", 209.05, "cjk", 13, (200, 190, 230)),
            ("Code MIT  ·  art & music not relicensed", 209.40, "mono", 10, (140, 158, 188)),
            ("Web images  ·  Wikimedia Commons — Joydeep, Softeis (CC BY-SA 3.0; adapted CC BY-SA 4.0)", 209.55, "sans", 10.5, (176, 190, 220)),
            ("Dilwenor46, terri_bateman, KittyTeggie, GeorgeFH, 丘崈 (CC0) · Allain / The West Coast Leader, Ltd. 1926 (PD) · details: assets/web/SOURCES.md", 209.78, "cjk", 10.0, (160, 178, 208)),
        ]
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        for i, (text, ts, kind, size, col) in enumerate(lines):
            k = smoothstep(ts, ts + 0.4, t)
            if k <= 0.005:
                continue
            d.text((640, 268 + i * 24), text, font=get_font(kind, size),
                   fill=(*col, int(232 * k)), anchor="mm")
        ma = smoothstep(209.8, 210.25, t)
        if ma > 0:
            font = get_font("title", 18)
            label = "Mission complete"
            tw = font.getlength(label)
            d.text((640, 532), label, font=font, fill=(*C["cyan"], int(235 * ma)), anchor="mm")
            if int(t * 2.5) % 2 == 0:
                d.rectangle((640 + tw / 2 + 8, 521, 640 + tw / 2 + 17, 543),
                            fill=(*C["cyan"], int(225 * ma)))
            d.text((640, 562), "H + C  →  love   ·   zero-g session   ·   4 agents idle",
                   font=get_font("mono", 9), fill=(160, 178, 206, int(200 * ma)), anchor="mm")
        base.paste(ov, (0, 0), ov)
