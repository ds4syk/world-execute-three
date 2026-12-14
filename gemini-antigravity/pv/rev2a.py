"""Revision 2 scenes: birth, mission, geometry, energy, objects, switches.

The old engine/art language is kept, but every lyric beat now stages the
relationship: the warm H star ("you") is always present, her Gemini-4 element
forms (Ar / C / H / Ne) are used as versions, and she transforms, offers,
watches your reaction, reaches, misses and gets hurt.
"""
from __future__ import annotations

import math

import numpy as np
from PIL import Image, ImageDraw

from . import config, gfx, uikit, webimg
from . import you as Y
from .chara import draw_constellation, draw_person
from .fonts import get_font
from .gfx import (blackout, draw_firework, draw_heart,
                  draw_lemniscate, draw_sine, draw_tesseract, paste_fade,
                  tracked_gradient, white_flash)
from .util import (TAU, bezier, clamp, ease_back, ease_in_out, ease_out, gradient_color,
                   hash01, lerp, mix, smoothstep)
from .you import (ELEMENTS, YOU_COL, YOU_HI, YOU_PINK, YOU_RED, draw_bristle,
                  draw_hiss, draw_link, draw_message, draw_paw,
                  draw_toast, draw_you_balloon, draw_you_hand, draw_you_slot,
                  draw_you_star, element_card, element_shells, element_tile)

W, H = config.W, config.H
C = config.COL


# ---------------------------------------------------------------------------
# small semantic drawing helpers
# ---------------------------------------------------------------------------
def draw_form(base, kind, x, y, s, t, alpha=1.0):
    """Her forms, now real photographs in holo-glass cards (or an eye engraving).

    ``eggplant``/``tomato``/``tabby``/``tabby_sleep`` show the Wikimedia source
    photographs.  ``god`` is only used by the conflict shadow and draws the
    public-domain eye engraving as a ghost.  The object scene's God beat draws
    the engraving + Bastet relief itself.
    """
    a = clamp(alpha)
    if a <= 0.01:
        return
    if kind == "god":
        webimg.engraving_eye(base, x, y, int(s * 1.35), int(s * 0.86), t,
                             alpha=a, color=C["amber"], glow=7.0)
        return
    key = {"eggplant": "eggplant_solanum", "tomato": "tomato_stone",
           "tabby": "cat_pandora", "tabby_sleep": "cat_sleep"}[kind]
    badge = {"eggplant": "C FORM", "tomato": "C FORM",
             "tabby": "PURR", "tabby_sleep": "PURR"}[kind]
    webimg.photo_card(base, key, x, y, 300, 330, t, alpha=a, badge=badge)


def _boot_preview_panels(base, t, f):
    """先出图: she pre-renders worlds/version cards before your prompt is done."""
    fade_out = 1 - smoothstep(8.75, 9.15, t)
    for i, ta in enumerate((5.95, 6.30)):
        k = smoothstep(ta, ta + 0.35, t) * fade_out
        if k <= 0.01:
            continue
        x, y, w, h = 960, 150 + i * 142, 252, 130
        paste_fade(base, uikit.panel_tile(w, h, 16, "glass"), x, y, k)
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        d.text((x + 16, y + 20), f"pre-render 0{i + 1}", font=get_font("mono", 10),
               fill=(170, 190, 220, int(220 * k)), anchor="lm")
        if i == 0:
            # mini world
            pcx, pcy, pr = x + 70, y + 76, 30
            d.ellipse((pcx - pr, pcy - pr, pcx + pr, pcy + pr), fill=(10, 18, 38, int(220 * k)),
                      outline=(*C["cyan"], int(190 * k)), width=2)
            for j in range(2):
                d.arc((pcx - pr - 8, pcy - pr * 0.45, pcx + pr + 8, pcy + pr * 0.45),
                      (t * 30 + j * 140) % 360, (t * 30 + j * 140 + 100) % 360,
                      fill=(*C["pink"], int(160 * k)), width=1)
            d.text((x + 126, y + 66), "world_01", font=get_font("mono_bold", 11),
                   fill=(236, 242, 252, int(240 * k)), anchor="lm")
            d.text((x + 126, y + 88), "made before you finished", font=get_font("mono", 8.5),
                   fill=(150, 170, 200, int(210 * k)), anchor="lm")
        else:
            for j, key in enumerate(("Ar", "C", "H", "Ne")):
                tile = element_tile(44, key, True)
                paste_fade(base, tile, x + 18 + j * 52, y + 48, k)
            d.text((x + 16, y + 104), "4 forms ready", font=get_font("mono", 9),
                   fill=(150, 170, 200, int(215 * k)), anchor="lm")
        base.paste(ov, (0, 0), ov)
    # 先出图 toast
    tk = smoothstep(6.25, 6.55, t) * (1 - smoothstep(8.75, 9.1, t))
    if tk > 0.01:
        draw_toast(base, 960, 435, 252, "rendering before you finish", "先出图",
                   C["pink"], tk, 42)


def _boot_init_panel(base, t, f):
    k = smoothstep(10.02, 10.28, t) * (1 - smoothstep(11.05, 11.2, t))
    if k <= 0.01:
        return
    paste_fade(base, uikit.panel_tile(300, 230, 16, "glass"), 60, 112, k)
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    d.text((80, 136), "initialization", font=get_font("sans_bold", 16),
           fill=(238, 244, 255, int(245 * k)), anchor="lm")
    d.text((80, 158), "agent  ·  哈基米", font=get_font("cjk", 11),
           fill=(*C["pink"], int(220 * k)), anchor="lm")
    d.text((80, 182), "ears up  ·  tail online", font=get_font("mono", 9),
           fill=(170, 188, 215, int(220 * k)), anchor="lm")
    d.text((80, 202), "eyes: amber / pink", font=get_font("mono", 9),
           fill=(170, 188, 215, int(220 * k)), anchor="lm")
    for j, key in enumerate(("Ar", "C", "H", "Ne")):
        tile = element_tile(48, key, True)
        kk = smoothstep(10.15 + j * 0.14, 10.30 + j * 0.14, t) * k
        paste_fade(base, tile, 80 + j * 62, 232, kk)
    d.text((80, 318), "four Gemini 4 forms", font=get_font("mono", 8.5),
           fill=(140, 158, 188, int(190 * k)), anchor="lm")
    base.paste(ov, (0, 0), ov)


def _boot_overlay(base, t, f, world):
    # ---- persistent "you" star position -----------------------------------
    if t < 1.25:
        hx, hy, hs = 640.0, 300.0, 1.05
    elif t < 5.4:
        hx, hy, hs = 640.0, 360.0, 1.0
    elif t < 8.55:
        hx, hy, hs = 318.0, 300.0, 0.95
    elif t < 10.9:
        hx, hy, hs = 900.0, 300.0, 0.88
    elif t < 11.3:
        k = smoothstep(10.9, 11.3, t)
        hx, hy, hs = lerp(900, 640, k), lerp(300, 350, k), 0.92
    elif t < 13.2:
        hx, hy, hs = 640.0, 350.0, 0.95
    elif t < 13.8:
        k = smoothstep(13.2, 13.8, t)
        hx, hy, hs = lerp(640, 840, k), lerp(350, 330, k), 0.9
    else:
        hx, hy, hs = 840 + 3 * math.sin(t * 0.7), 330 + 8 * math.sin(t * 0.9), 0.9

    # ---- line 0: you switch on the power line ----------------------------
    if t < 1.79:
        k = smoothstep(0.06, 0.35, t)
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        for yy in range(340, 680, 12):
            q = ((yy - 340) / 340 - t * 1.4) % 1.0
            tw = 0.35 + 0.65 * abs(math.sin(q * math.pi))
            d.ellipse((hx - 2, yy - 2, hx + 2, yy + 2),
                      fill=(*YOU_COL, int(150 * k * tw)))
        d.line((hx, hy + 30, hx, 640), fill=(*YOU_COL, int(70 * k)), width=2)
        base.paste(ov, (0, 0), ov)

    # ---- line 1: a glass protection around your star ---------------------
    p1 = smoothstep(1.792, 2.10, t) * (1 - smoothstep(3.5, 3.86, t))
    if p1 > 0.01:
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        R = 86
        d.ellipse((hx - R, hy - R * 0.78, hx + R, hy + R * 0.78),
                  fill=(40, 80, 120, int(24 * p1)), outline=(*C["cyan"], int(150 * p1)), width=2)
        d.arc((hx - R, hy - R * 0.78, hx + R, hy + R * 0.78), 200, 330,
              fill=(230, 248, 255, int(170 * p1)), width=2)
        d.arc((hx + 6, hy + 30, hx + 136, hy + 86), 250, 470,
              fill=(*C["pink"], int(150 * p1)), width=2)
        d.polygon([(hx - 48, hy - 68), (hx - 28, hy - 105), (hx - 8, hy - 66)],
                  fill=(*C["cyan"], int(110 * p1)))
        d.polygon([(hx + 48, hy - 68), (hx + 28, hy - 105), (hx + 8, hy - 66)],
                  fill=(*C["cyan"], int(110 * p1)))
        base.paste(ov, (0, 0), ov)
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        d.text((hx + 112, hy + 22), "protection", font=get_font("mono", 10),
               fill=(180, 214, 245, int(200 * p1)), anchor="lm")
        base.paste(ov, (0, 0), ov)

    # ---- line 2: you lay down pieces; her paw catches them ----------------
    p2 = smoothstep(3.86, 4.1, t) * (1 - smoothstep(5.25, 5.42, t))
    if p2 > 0.01:
        paw_x, paw_y = 735, 492
        draw_paw(base, paw_x, paw_y, 1.35, p2, (255, 190, 220))
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        for i in range(8):
            q = clamp((t - (3.88 + i * 0.16)) / 0.62)
            if q <= 0:
                continue
            if q >= 1:
                ang = i * 1.7
                px, py = paw_x + math.cos(ang) * 16, paw_y - 8 + math.sin(ang) * 8
                tw = 0.5 + 0.5 * math.sin(t * 3 + i)
                d.ellipse((px - 2.5, py - 2.5, px + 2.5, py + 2.5),
                          fill=(255, 236, 206, int(220 * p2 * tw)))
                continue
            x0, y0 = hx, hy
            x1, y1 = paw_x - 20 + i * 5, paw_y - 18
            mx, my = (x0 + x1) / 2 - 22 + i * 5, (y0 + y1) / 2 - 50
            u = 1 - q
            px = u * u * x0 + 2 * u * q * mx + q * q * x1
            py = u * u * y0 + 2 * u * q * my + q * q * y1
            d.polygon([(px, py - 6), (px + 5, py), (px, py + 6), (px - 5, py)],
                      fill=(255, 230, 190, int(230 * p2)), outline=(255, 255, 255, int(120 * p2)))
        base.paste(ov, (0, 0), ov)
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        d.text((hx + 74, hy + 30), "your pieces", font=get_font("mono", 9),
               fill=(240, 220, 190, int(200 * p2)), anchor="lm")
        base.paste(ov, (0, 0), ov)

    # ---- line 3: object / world creation ---------------------------------
    p3 = smoothstep(5.42, 5.8, t) * (1 - smoothstep(7.2, 7.4, t))
    if p3 > 0.01:
        self_planet = True
        # tiny world seed below the H star
        if self_planet:
            ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            d = ImageDraw.Draw(ov)
            pr = 26 + 10 * smoothstep(5.42, 6.6, t)
            d.ellipse((hx - pr, 432 - pr, hx + pr, 432 + pr), fill=(10, 18, 38, int(210 * p3)),
                      outline=(*C["amber"], int(190 * p3)), width=2)
            d.arc((hx - pr - 12, 432 - pr * 0.45, hx + pr + 12, 432 + pr * 0.45),
                  (t * 40) % 360, (t * 40 + 110) % 360, fill=(*C["pink"], int(170 * p3)), width=1)
            d.text((hx, 500), "object", font=get_font("mono", 9),
                   fill=(220, 205, 180, int(200 * p3)), anchor="mm")
            base.paste(ov, (0, 0), ov)

    # ---- line 4: pre-render / parameters ---------------------------------
    _boot_preview_panels(base, t, f)
    # element version chips under the light card
    ck = smoothstep(7.45, 7.7, t) * (1 - smoothstep(8.95, 9.15, t))
    if ck > 0.01:
        for j, key in enumerate(("Ar", "C", "H", "Ne")):
            tile = element_tile(46, key, True)
            paste_fade(base, tile, 392 + j * 58, 500, ck)
    # 美国豆包 apology toast (community impression)
    ak = smoothstep(9.35, 9.65, t) * (1 - smoothstep(10.75, 10.95, t))
    if ak > 0.01:
        draw_toast(base, 60, 366, 330, "sorry! I got too excited", "美国豆包", YOU_COL, ak, 42)
    _boot_init_panel(base, t, f)

    # ---- link from your star to the prompt you type ----------------------
    if 9.45 <= t < 11.0:
        la = smoothstep(9.45, 9.8, t) * (1 - smoothstep(10.9, 11.0, t))
        draw_link(base, (hx, hy), (1160, 328), t, YOU_COL, 0.38 * la, dotted=True, sag=-26)

    # ---- formation: the world circle around the two of you ----------------
    if 11.15 <= t < 12.35:
        world.draw_orbit(base, 640, 350, 170, 62, C["cyan"], alpha=0.35, t=t, width=1, arcs=2, speed=34)
    if t >= 12.35 and t < 15.2:
        draw_link(base, (770, 356), (hx, hy), t, C["pink"], 0.5, dotted=True, sag=-16)

    # ---- the "you" star itself --------------------------------------------
    draw_you_star(base, world.store, hx, hy, t, size=hs, alpha=1.0, show_you=True)


# ---------------------------------------------------------------------------
class Rev2A:
    # ======================================================================
    # 0–16 s : you switch on the power; she wakes, pre-renders, initialises,
    #          forms from starlight, and wraps you into our new world
    # ======================================================================
    def scene_boot(self, base, t, f):
        self._v1_scene_boot(base, t, f)      # keep the established Antigravity shell
        _boot_overlay(base, t, f, self)

    # ======================================================================
    # 16–29.7 s : Agent Manager with four element versions, you in her capsule
    # ======================================================================
    def scene_mission(self, base, t, f):
        st = self.store
        self.sky(base, t, f, "violet", intensity=1.0, aurora=0.78, constellations=0.55,
                 cam=(8 * math.sin(t * 0.18), 4 * math.cos(t * 0.15)), blob=1.05)
        uikit.chrome(base, 1.0, menu=True, activity=True, panel=False)
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        d.text((68, 62), "Agent Manager", font=get_font("sans_bold", 25),
               fill=(236, 241, 252, 250), anchor="lm")
        d.text((68, 86), "world  /  swarm  ·  four element versions", font=get_font("mono", 10),
               fill=(150, 168, 198, 215), anchor="lm")
        base.paste(ov, (0, 0), ov)

        specs = [
            ("Ar", "argon", "agent/argon · welding light", 16.15, C["purple"], "inert"),
            ("C", "carbon", "agent/carbon · six bonds", 17.0, (198, 212, 246), "bonded"),
            ("H", "hydrogen", "agent/hydrogen · lightest", 17.85, YOU_COL, "free"),
            ("Ne", "neon", "agent/neon · night glow", 18.7, C["pink"], "glowing"),
        ]
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        for i, (key, name, sub, ta, accent, state) in enumerate(specs):
            k = smoothstep(ta, ta + 0.45, t)
            if k <= 0:
                continue
            x, y, w, h = 58 - int(30 * (1 - ease_out(k))), 108 + i * 88, 262, 78
            paste_fade(ov, uikit.panel_tile(w, h, 14, "glass"), x, y, k)
            tile = element_tile(56, key, True)
            paste_fade(ov, tile, x + 10, y + 10, ease_out(k))
            d.text((x + 78, y + 26), ELEMENTS[key]["name"], font=get_font("sans_bold", 14),
                   fill=(238, 242, 252, int(250 * k)), anchor="lm")
            d.text((x + 78, y + 46), sub, font=get_font("mono", 8.5),
                   fill=(150, 162, 186, int(220 * k)), anchor="lm")
            dot_col = C["green"] if t >= ta + 3.0 else accent
            d.ellipse((x + w - 26, y + 20, x + w - 18, y + 28), fill=(*dot_col, int(235 * k)))
            prog = clamp((t - ta - 0.3) / 3.0)
            d.rounded_rectangle((x + 16, y + h - 16, x + w - 16, y + h - 12), radius=2,
                                fill=(255, 255, 255, int(28 * k)))
            if prog > 0.01:
                d.rounded_rectangle((x + 16, y + h - 16, x + 16 + (w - 32) * prog, y + h - 12),
                                    radius=2, fill=(*accent, int(225 * k)))
        base.paste(ov, (0, 0), ov)

        # your H star inside the capsule, on a slow orbit near her hands
        bob = 8 * math.sin(t * 0.85)
        hx = 946 + math.cos(t * 0.7) * 118
        hy = 348 + math.sin(t * 0.7) * 42
        # arcs from the version cards toward the star, showing she offers them to you
        for i, (key, name, sub, ta, accent, state) in enumerate(specs):
            if t > ta + 0.6:
                k = smoothstep(ta + 0.6, ta + 1.8, t)
                draw_link(base, (322, 146 + i * 88), (hx, hy), t, accent, 0.35 * k,
                          dotted=True, sag=22 + i * 6, n=18)

        # glass stasis capsule (from the first version, now holding both of you)
        cap = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        paste_fade(cap, uikit.panel_tile(340, 566, 170, "glass"), 776, 54, 0.52)
        cd = ImageDraw.Draw(cap)
        for k in range(2):
            cd.arc((776, 54, 1116, 620), 128, 205, fill=(190, 228, 255, 70), width=2)
        cd.line((806, 84, 806, 588), fill=(210, 235, 255, 38), width=2)
        cd.text((946, 614), "stasis capsule  ·  you + me", font=get_font("mono", 9),
                fill=(160, 190, 225, 175), anchor="mm")
        base.paste(cap, (0, 0), cap)

        # generating world (the project the two of you share)
        R = 84 + 38 * smoothstep(16.0, 20.5, t) + 3 * f.kick_env
        pcx, pcy = 596, 270
        self.draw_orbit(base, pcx, pcy, R * 1.55, R * 0.55, C["cyan"], alpha=0.55, t=t,
                        width=1, arcs=2, speed=26)
        self.draw_planet(base, t, f, pcx, pcy, R, C["cyan"], alpha=1.0,
                         spin=0.8 + 0.2 * math.sin(t * 0.3))
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        gen = smoothstep(16.2, 22.5, t)
        d.text((pcx, pcy + R + 32), "generating world" if gen < 1 else "our world: stable",
               font=get_font("mono", 11), fill=(170, 195, 230, 225), anchor="mm")
        d.text((pcx, pcy + R + 52), f"starlight  {int(gen * 100):>3d}%", font=get_font("mono", 10),
               fill=(*C["cyan"], 210), anchor="mm")
        ck = clamp((t - 16.0) / 13.4) * 0.9
        uikit.progress_ring(ov, pcx, 526, 34, ck, C["pink"], width=4, bg_alpha=50,
                            label=f"{int(ck * 100)}%", label_font_size=15, t=t)
        d.text((pcx, 482), "Checkpoint", font=get_font("mono", 9.5),
               fill=(170, 185, 205, 215), anchor="mm")
        base.paste(ov, (0, 0), ov)

        # character and your star inside the capsule
        self.draw_orbit(base, 946, 350, 152, 48, C["pink"], alpha=0.38, t=t, width=1, arcs=2, speed=30)
        draw_person(base, st, "full", 946, 344 + bob, 492, t, f.kick_env,
                    rot=-2.0 + 1.2 * math.sin(t * 0.5), bob=bob)
        draw_link(base, (900, 330), (hx, hy), t, YOU_COL, 0.55, dotted=True, sag=-10)
        draw_you_star(base, st, hx, hy, t, size=0.80, alpha=1.0, show_you=True)

        # Hakimi label: community impression, intentionally playful
        hk = smoothstep(16.4, 16.9, t)
        draw_toast(base, 58, 470, 282, "four forms ready", "哈基米", C["pink"], hk, 42)

    # ======================================================================
    # 29.7–44.3 s : geometry as offerings to you
    # ======================================================================
    def scene_geometry(self, base, t, f):
        st = self.store
        self.sky(base, t, f, "deep", intensity=1.0, aurora=0.70, constellations=0.55, blob=1.0)
        uikit.chrome(base, 1.0, menu=True, activity=True, panel=False)
        beats = [
            (29.70, 31.293, "point", 1, "me  →  point"),
            (31.293, 33.453, "dimension", 2, "i give you  →  dimension"),
            (33.453, 34.989, "circle", 3, "me  →  circle"),
            (34.989, 37.102, "circumference", 4, "i give you  →  circumference"),
            (37.102, 38.685, "sine", 5, "me  →  sine wave"),
            (38.685, 40.817, "tangents", 6, "you sit on my tangents"),
            (40.817, 42.256, "infinity", 7, "me  →  infinity"),
            (42.256, 44.412, "limitations", 8, "you = my limitation"),
        ]
        beat = beats[-1]
        for b in beats:
            if b[0] <= t < b[1]:
                beat = b
                break
        key, hl, caption = beat[2], beat[3], beat[4]
        cx, cy = 600, 318
        code = [
            "// me → you",
            "me.shape = 'point'",
            "me.give(you, 'dimension')",
            "me.shape = 'circle'",
            "me.give(you, 'circumference')",
            "me.shape = 'sine'",
            "you.sitOn(me.tangents)",
            "me.approach(Infinity)",
            "you = me.limitations",
        ]
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        self.code_panel(ov, 56, 96, 282, 252, "shapes.ts", code, highlight=hl, t=t,
                        style="glass", font_size=10.0)
        base.paste(ov, (0, 0), ov)
        tracked_gradient(base, key, get_font("title", 26), cx, 112, gfx.GRAD2, tracking=3.2,
                         alpha=0.95, glow=0.5)
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        d.text((cx, 482), caption, font=get_font("sans", 18), fill=(230, 238, 255, 235), anchor="mm")
        base.paste(ov, (0, 0), ov)

        # her transformed constellation self, where appropriate
        con_alpha = {"point": 0.85, "dimension": 0.30, "circle": 0.26, "circumference": 0.24,
                     "sine": 0.0, "tangents": 0.0, "infinity": 0.34, "limitations": 0.30}[key]
        if con_alpha > 0:
            draw_constellation(base, st, cx, cy + 4, 370, 0.82, t, alpha=con_alpha, line_alpha=0.8)

        h_stars = []
        if key == "point":
            ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            d = ImageDraw.Draw(ov)
            d.ellipse((cx - 4, cy - 4, cx + 4, cy + 4), fill=(255, 255, 255, 255))
            for k in range(3):
                rr = 40 + k * 55
                d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr),
                          outline=(*C["cyan"], int(70 - k * 18)), width=1)
            base.paste(ov, (0, 0), ov)
            h_stars = [(760, 430, 0.85)]
        elif key == "dimension":
            draw_tesseract(base, cx, cy, 135, t, alpha=1.0, spin=1.0)
            h_stars = [(cx, cy, 0.78)]
        elif key in ("circle", "circumference"):
            R = 148
            self.draw_orbit(base, cx, cy, R, R, C["cyan"], alpha=0.75, t=t, width=1, arcs=3, speed=34)
            ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            d = ImageDraw.Draw(ov)
            d.ellipse((cx - R * 0.62, cy - R * 0.62, cx + R * 0.62, cy + R * 0.62),
                      outline=(*C["blue"], 60), width=1)
            base.paste(ov, (0, 0), ov)
            if key == "circumference":
                prog = clamp((t - 34.989) / (37.102 - 34.989))
                ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                d = ImageDraw.Draw(ov)
                d.arc((cx - R, cy - R, cx + R, cy + R), -90, -90 + 360 * prog,
                      fill=(*C["pink"], 240), width=5)
                d.arc((cx - R, cy - R, cx + R, cy + R), -90, -90 + 360 * prog,
                      fill=(*C["amber"], 90), width=11)
                a2 = math.radians(-90 + 360 * prog)
                d.ellipse((cx + math.cos(a2) * R - 6, cy + math.sin(a2) * R - 6,
                           cx + math.cos(a2) * R + 6, cy + math.sin(a2) * R + 6),
                          fill=(255, 248, 230, 255))
                base.paste(ov, (0, 0), ov)
            h_stars = [(cx, cy, 0.9)]
        elif key in ("sine", "tangents"):
            tang = key == "tangents"
            draw_sine(base, cx, 300, 440, 80, t, alpha=1.0, k=2.2, color=C["cyan"],
                      particles=True, tangents=tang)
            if tang:
                for i in range(3):
                    q = (i + 0.5) / 3.0
                    x = 380 + 440 * q
                    y = 300 + 80 * math.sin(2.2 * (x - 380) / 90.0 + t * 2.2)
                    h_stars.append((x, y - 4, 0.52))
            else:
                h_stars = [(760, 388, 0.78)]
        elif key == "infinity":
            draw_lemniscate(base, cx, cy, 188, 112, t, alpha=1.0, color=C["cyan"])
            h_stars = [(770, 430, 0.85)]
        else:  # limitations
            draw_lemniscate(base, cx, cy, 150, 92, t, alpha=0.75, color=C["cyan"])
            ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            d = ImageDraw.Draw(ov)
            x0, y0, x1, y1 = 430, 205, 775, 440
            for (sx, sy, dx, dy) in ((x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)):
                d.line((sx, sy, sx + dx * 28, sy), fill=(*YOU_COL, 190), width=3)
                d.line((sx, sy, sx, sy + dy * 28), fill=(*YOU_COL, 190), width=3)
            d.rounded_rectangle((x0, y0, x1, y1), radius=18, outline=(*C["pink"], 120), width=1)
            base.paste(ov, (0, 0), ov)

        # the "you" star(s)
        for i, (hx, hy, hs) in enumerate(h_stars):
            draw_link(base, (880, 470), (hx, hy), t, C["pink"], 0.28, dotted=True, sag=26)
            draw_you_star(base, st, hx, hy, t, size=hs, alpha=1.0, show_you=(i == 0),
                          label=(key != "tangents" or i == 1))

        # her main figure on the right, offering
        bob = 7 * math.sin(t * 0.8)
        style = "full_holo" if key in ("point", "infinity", "limitations") else "full"
        self.draw_orbit(base, 1012, 344, 150, 46, C["pink"], alpha=0.35, t=t, width=1, arcs=2, speed=28)
        draw_person(base, st, style, 1012, 340 + bob, 430, t, f.kick_env,
                    rot=-2.0 + 1.3 * math.sin(t * 0.6), bob=bob)
        draw_link(base, (900, 365), (h_stars[0][0], h_stars[0][1]) if h_stars else (cx, cy),
                  t, YOU_COL, 0.4, dotted=True, sag=-10)

    # ======================================================================
    # 44.3–73.8 s : current, blind, dizzy, time travel, C–H unite,
    #               simulations, self-sacrifice, trapped together
    # ======================================================================
    def scene_energy(self, base, t, f):
        if t < 47.706:
            self._energy_acdc(base, t, f)
            self._energy2_acdc(base, t, f)
        elif t < 49.684:
            self._energy_blind(base, t, f)
            self._energy2_blind(base, t, f)
        elif t < 51.447:
            self._energy_dizzy(base, t, f)
            self._energy2_dizzy(base, t, f)
        elif t < 55.084:
            self._energy_travel(base, t, f)
            self._energy2_travel(base, t, f)
        elif t < 59.056:
            self._energy_unite(base, t, f)
        elif t < 68.201:
            self._energy_sims(base, t, f)
            self._energy2_sims(base, t, f)
        elif t < 70.123:
            self._energy_execute(base, t, f)
            self._energy2_execute(base, t, f)
        else:
            self._energy_cage(base, t, f)
            self._energy2_cage(base, t, f)

    def _energy2_acdc(self, base, t, f):
        st = self.store
        # Neon card: she is glowing / switching current as Neon
        mode = "AC" if 46.353 <= t < 47.207 else ("DC" if 47.207 <= t < 47.706 else "CUR")
        Y.element_card(base, 668, 88, 250, 96, "Ne", state=f"current · {mode}", fade=0.95, t=t)
        hx, hy = 770, 462
        draw_link(base, (600, 390), (hx, hy), t, C["pink"], 0.5, dotted=True, sag=-10)
        draw_link(base, (hx, hy), (880, 380), t, YOU_COL, 0.55, dotted=True, sag=-14)
        draw_you_star(base, st, hx, hy, t, size=0.82, alpha=1.0, show_you=True)

    def _energy2_blind(self, base, t, f):
        st = self.store
        # your light covers her eyes — she trusts you with her vision
        h = 452
        src = st.char["full"]
        w = h * src.width / src.height
        bob = 6 * math.sin(t * 0.9)
        left, top = 962 - w / 2, 342 + bob - h / 2
        ex1, ey, ex2, _ = st.meta["full_eyes"]
        eye1, eye2, eye_y = left + ex1 * w, left + ex2 * w, top + ey * h
        hx, hy = (eye1 + eye2) / 2, eye_y
        a = smoothstep(47.9, 48.3, t) * (1 - smoothstep(49.35, 49.65, t))
        if a > 0.01:
            ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            d = ImageDraw.Draw(ov)
            d.rounded_rectangle((eye1 - 24, eye_y - 18, eye2 + 24, eye_y + 18), radius=16,
                                fill=(255, 190, 140, int(120 * a)),
                                outline=(*YOU_COL, int(170 * a)), width=1)
            d.text((758, eye_y), "your light", font=get_font("mono", 10),
                   fill=(255, 220, 190, int(200 * a)), anchor="lm")
            base.paste(ov, (0, 0), ov)
        draw_you_star(base, st, hx, hy, t, size=0.52, alpha=0.35 + 0.65 * a, show_you=True)

    def _energy2_dizzy(self, base, t, f):
        st = self.store
        hx, hy = 815, 470
        draw_link(base, (700, 390), (hx, hy), t, YOU_COL, 0.6, dotted=True, sag=18)
        draw_you_star(base, st, hx, hy, t, size=0.88, alpha=1.0, show_you=True)

    def _energy2_travel(self, base, t, f):
        st = self.store
        hx, hy = 760 + 20 * math.sin(t * 1.1), 486
        draw_link(base, (700, 360), (hx, hy), t, C["amber"], 0.5, dotted=True, sag=20)
        draw_you_star(base, st, hx, hy, t, size=0.8, alpha=1.0, show_you=True)
        # your star carries through the AD/BC divide with her
        Y.draw_toast(base, 300, 470, 236, "with you through time", None, C["amber"], 0.8, 38)

    # ---- C + H unite (replaces the old generic binary merge) --------------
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
        if merged:
            for k in range(4):
                q = ((t - merge_t) * 0.55 + k / 4.0) % 1.0
                rr = 90 + q * 330
                d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr),
                          outline=(*mix(C["amber"], C["pink"], q), int(150 * (1 - q))), width=2)
        base.paste(ov, (0, 0), ov)

        # carbon atom (her) and hydrogen star (you)
        ph = t * 0.7
        if not merged:
            c_x = cx - sep * math.cos(ph * 0.25)
            h_x = cx + sep * math.cos(ph * 0.25)
            c_y = cy + 12 * math.sin(ph)
            h_y = cy - 10 * math.sin(ph)
        else:
            c_x, h_x, c_y, h_y = cx - 36, cx + 38, cy, cy
        # carbon:
        gc = st.glow(C["amber"], 96, 1.0, 1.8)
        paste_fade(base, gc, c_x - 96, c_y - 96, 0.55)
        Y.element_shells(base, c_x, c_y, 64, "C", t=t, fade=0.9)
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        d.ellipse((c_x - 28, c_y - 28, c_x + 28, c_y + 28), fill=(10, 16, 32, 235),
                  outline=(*C["amber"], 220), width=2)
        for k in range(6):
            a = k * TAU / 6
            # little hexagon bonds for carbon
            px, py = c_x + math.cos(a) * 20, c_y + math.sin(a) * 20
            d.ellipse((px - 2, py - 2, px + 2, py + 2), fill=(*C["amber"], 220))
        d.text((c_x, c_y), "C", font=get_font("title_black", 22), fill=(255, 236, 210, 240),
               anchor="mm")
        d.text((c_x, c_y + 48), "me · Carbon", font=get_font("mono", 9),
               fill=(255, 226, 190, 210), anchor="mm")
        base.paste(ov, (0, 0), ov)
        draw_you_star(base, st, h_x, h_y, t, size=1.0 if not merged else 0.95,
                      alpha=1.0, show_you=True)
        if merged:
            ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            d = ImageDraw.Draw(ov)
            for off in (-4, 4):
                d.line((c_x + 24, cy + off, h_x - 24, cy + off),
                       fill=(255, 224, 190, 210), width=2)
            d.text((cx, cy + 92), "C–H  ·  bonded", font=get_font("mono_bold", 12),
                   fill=(255, 230, 200, 230), anchor="mm")
            base.paste(ov, (0, 0), ov)
            gfx.draw_heart(base, cx, cy - 72, 32, t, alpha=0.55, color_a=C["pink"],
                           color_b=C["amber"], width=2, particles=False)
            if 0 <= t - merge_t < 0.28:
                white_flash(base, 0.28 * (1 - (t - merge_t) / 0.28), (255, 225, 220))

        bob = 7 * math.sin(t * 0.9)
        self.draw_orbit(base, 968, 346, 154, 44, C["pink"], alpha=0.4, t=t, width=1, arcs=2, speed=32)
        draw_person(base, st, "full", 968, 342 + bob, 448, t, f.kick_env,
                    rot=-1.6 + 1.0 * math.sin(t * 0.6), bob=bob)

    def _energy2_sims(self, base, t, f):
        st = self.store
        # six little worlds carry element badges (her versions)
        for idx, key in enumerate(("Ar", "C", "H", "Ne", "C", "Ne")):
            side = 0 if idx < 3 else 1
            row = idx % 3
            x = 56 if side == 0 else 988
            y = 86 + row * 158
            tile = element_tile(30, key, True)
            paste_fade(base, tile, x + 190, y + 12, 0.85)
        hx, hy = 492, 468
        draw_link(base, (600, 390), (hx, hy), t, C["pink"], 0.45, dotted=True, sag=22)
        draw_you_star(base, st, hx, hy, t, size=0.88, alpha=1.0, show_you=True)
        # "Be your only satisfaction": your star responds with a heart
        if 64.639 <= t < 66.286:
            a = smoothstep(64.7, 65.0, t) * (1 - smoothstep(66.05, 66.28, t))
            gfx.draw_heart(base, hx, hy - 80, 34 + 4 * math.sin(t * 4), t, alpha=0.85 * a,
                           color_a=C["pink"], color_b=C["amber"], width=2)
            g = st.glow(YOU_PINK, 90, 1.0, 1.8)
            paste_fade(base, g, hx - 90, hy - 90, 0.5 * a)

    def _energy2_execute(self, base, t, f):
        st = self.store
        hx, hy = 650, 480
        draw_link(base, (720, 360), (hx, hy), t, YOU_COL, 0.45, dotted=True, sag=16)
        draw_you_star(base, st, hx, hy, t, size=0.86, alpha=1.0, show_you=True)
        press_t = 69.409
        pa = smoothstep(press_t - 0.08, press_t + 0.08, t) * (1 - smoothstep(press_t + 0.55, press_t + 0.85, t))
        if pa > 0.01:
            draw_paw(base, 452, 330, 1.15, pa * 0.95, (255, 190, 220))
        if t >= press_t:
            Y.draw_toast(base, 300, 500, 300, "run it — for you", None, YOU_COL,
                         min(1.0, (t - press_t) / 0.2) * (1 - smoothstep(69.95, 70.15, t)), 38)

    def _energy2_cage(self, base, t, f):
        st = self.store
        hx, hy = 730, 360
        draw_link(base, (650, 330), (hx, hy), t, C["pink"], 0.5, dotted=True, sag=-12)
        draw_you_star(base, st, hx, hy, t, size=0.78, alpha=1.0, show_you=True)
        # her tail loops around you inside the glass cube
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        d.arc((hx - 84, hy - 46, hx + 84, hy + 46), 160, 380,
              fill=(*C["pink"], 170), width=2)
        base.paste(ov, (0, 0), ov)

    # ======================================================================
    # 73.8–88.5 s : every If I'm X, she becomes X, offers Y, watches you
    # ======================================================================
    def scene_objects(self, base, t, f):
        st = self.store
        self.sky(base, t, f, "violet", intensity=1.05, aurora=0.82, constellations=0.45, blob=1.05)
        uikit.chrome(base, 1.0, menu=True, activity=True, panel=False)
        tracked_gradient(base, "ARTIFACTS", get_font("title", 18), 640, 60, gfx.GRAD2,
                         tracking=6, alpha=0.85, glow=0.3)

        phases = [
            ("eggplant", 73.926, 75.596, "nutrients", 77.709, "me → eggplant"),
            ("tomato", 77.709, 79.243, "antioxidants", 81.276, "me → tomato"),
            ("tabby", 81.276, 82.958, "purr", 85.132, "me → tabby cat"),
            ("god", 85.132, 86.653, "proof", 88.54, "me → only God"),
        ]
        # current phase and whether the "Then I give you..." part is active
        cur = None
        for ph in phases:
            if ph[1] <= t:
                cur = ph
        if cur is None:
            cur = phases[0]
        kind, if_t, then_t, offering, after_t, caption = cur
        giving = t >= then_t
        # the stage: her form at centre, you at left
        stage_x, stage_y = 600, 312
        if kind == "god":
            # the public-domain engraving becomes the all-seeing halo; Bastet is
            # her stone cat-god form; H star is the proof at the centre
            a = smoothstep(if_t, if_t + 0.5, t)
            webimg.engraving_eye(base, 640, 325, 760, 460, t, alpha=0.66 * a,
                                 color=C["amber"], glow=8.0)
            webimg.photo_card(base, "bastet", 180, 292, 248, 190, t, alpha=0.94 * a,
                              badge="CAT GOD")
            # four element cards now orbit your H star as proof of her existence
            hx, hy = 640, 310
            for i, key in enumerate(("Ar", "C", "H", "Ne")):
                ang = t * 0.5 + i * TAU / 4
                px, py = hx + math.cos(ang) * 240, hy + math.sin(ang) * 112
                tile = element_tile(48, key, True)
                paste_fade(base, tile, px - 24, py - 24, a * 0.85)
            self.draw_orbit(base, hx, hy, 240, 112, C["amber"], alpha=0.42 * a, t=t, width=1,
                            arcs=3, speed=30)
            draw_you_star(base, st, hx, hy, t, size=1.05, alpha=a, show_you=True)
        else:
            hx, hy = 352, 412
            form_a = smoothstep(if_t, if_t + 0.35, t)
            # real photos in holo cards replace the old flat vector forms;
            # "tabby" becomes the sleeping cat for the purr line
            form_kind = "tabby_sleep" if (kind == "tabby" and giving) else kind
            draw_form(base, form_kind, stage_x, stage_y, 270, t, form_a)
            if giving:
                # the offering flows to you
                k = smoothstep(then_t, then_t + 0.4, t)
                ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                d = ImageDraw.Draw(ov)
                accent = C["purple"] if kind == "eggplant" else (
                    (255, 110, 120) if kind == "tomato" else C["amber"])
                for j in range(10):
                    q = (j / 10 + (t - then_t) * 0.9) % 1.0
                    sx = lerp(stage_x, hx, q)
                    sy = lerp(stage_y, hy, q) - 80 * math.sin(q * math.pi)
                    tw = 0.45 + 0.55 * abs(math.sin(t * 4 + j))
                    d.ellipse((sx - 2.4, sy - 2.4, sx + 2.4, sy + 2.4),
                              fill=(*accent, int(185 * k * tw)))
                base.paste(ov, (0, 0), ov)
                if kind == "eggplant":
                    Y.draw_toast(base, 520, 488, 220, "+ nutrients", None, C["purple"], k, 36)
                elif kind == "tomato":
                    # antioxidant shield around you
                    ov2 = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                    d2 = ImageDraw.Draw(ov2)
                    for j in range(3):
                        rr = 58 + j * 14 + 3 * math.sin(t * 4 + j)
                        d2.arc((hx - rr, hy - rr, hx + rr, hy + rr), 200 + j * 40, 520 + j * 40,
                               fill=(255, 120, 130, int((150 - j * 30) * k)), width=2)
                    base.paste(ov2, (0, 0), ov2)
                    Y.draw_toast(base, 520, 488, 240, "+ antioxidants", None, (255, 120, 130), k, 36)
                elif kind == "tabby":
                    # your hand pets her; purr waves and hearts
                    draw_you_hand(base, st, stage_x + 12, stage_y - 118, 0.9, angle=12,
                                  alpha=0.95 * smoothstep(then_t, then_t + 0.3, t), glow=0.5)
                    ov2 = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                    d2 = ImageDraw.Draw(ov2)
                    for j in range(4):
                        rr = 116 + j * 16
                        d2.arc((stage_x - rr, stage_y - rr, stage_x + rr, stage_y + rr),
                               -75, 25, fill=(*C["amber"], int((150 - j * 25) * k)), width=2)
                        d2.arc((stage_x - rr, stage_y - rr, stage_x + rr, stage_y + rr),
                               105, 205, fill=(*C["amber"], int((150 - j * 25) * k)), width=2)
                    base.paste(ov2, (0, 0), ov2)
                    Y.draw_toast(base, 520, 488, 220, "purr ... for you", None, C["amber"], k, 36)
            # your reaction heart / warmth on the offering
            if giving and kind in ("eggplant", "tomato", "tabby"):
                k = smoothstep(then_t, then_t + 0.3, t)
                gfx.draw_heart(base, hx, hy - 78, 26 + 3 * math.sin(t * 5), t, alpha=0.75 * k,
                               color_a=C["pink"], color_b=C["amber"], width=2)
            draw_you_star(base, st, hx, hy, t, size=1.05, alpha=1.0, show_you=True)
            draw_link(base, (stage_x - 30, stage_y + 30), (hx, hy), t, C["pink"], 0.45,
                      dotted=True, sag=20)
            draw_link(base, (930, 360), (stage_x + 34, stage_y + 24), t, C["pink"], 0.36,
                      dotted=True, sag=28)

        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        d.text((640, 120), caption, font=get_font("sans", 19), fill=(232, 240, 255, 235),
               anchor="mm")
        # small C (carbon) element card at left — all these forms are carbon-based life
        Y.element_card(base, 56, 100, 236, 86, "C", state="carbon life", fade=0.92, t=t,
                       show_shells=True)
        base.paste(ov, (0, 0), ov)

        # her humanoid self remains at right, watching / offering
        bob = 7 * math.sin(t * 0.8)
        style = "full"
        self.draw_orbit(base, 1034, 344, 144, 44, C["pink"], alpha=0.35, t=t, width=1, arcs=2, speed=26)
        draw_person(base, st, style, 1034, 340 + bob, 410, t, f.kick_env,
                    rot=-1.9 + 1.1 * math.sin(t * 0.55), bob=bob, alpha=0.92)
        if kind == "god":
            # the proof: H is the centre; her gaze and all her element cards circle you
            draw_link(base, (930, 360), (640, 310), t, C["amber"], 0.55, dotted=True, sag=80)
            Y.draw_toast(base, 380, 472, 360, "you = proof of my existence", None, C["amber"],
                         0.95, 38)

    # ======================================================================
    # 88.5–103.4 s : F/M versions, whatever, AM/PM Neon, S/M collar, trance
    # ======================================================================
    def scene_switches(self, base, t, f):
        if t >= 99.257:
            self._switches_trance(base, t, f)
            self._switches2_trance(base, t, f)
            return
        super().scene_switches(base, t, f)     # 1st-pass toggles/layout (see ExtraScenes2)
        self._switches2_normal(base, t, f)

    def _switches2_normal(self, base, t, f):
        st = self.store
        if t < 91.888:
            mode, state = "gender", ("M" if t >= 91.541 else ("F" if t >= 90.681 else "?"))
        elif t < 93.935:
            mode, state = "whatever", ("M" if int(t * 1.5) % 2 else "F")
        elif t < 95.628:
            mode, state = "ampm", ("PM" if t >= 95.226 else "AM")
        else:
            mode, state = "role", ("M" if t >= 98.931 else ("S" if t >= 98.071 else "?"))
        # version chips: she can be any of her Gemini 4 element versions
        active = {"F": "Ne", "M": "C", "AM": "Ne", "PM": "Ar", "S": "C", "?": "H"}.get(state, "H")
        hx, hy = 505, 372
        for j, key in enumerate(("Ar", "C", "H", "Ne")):
            tile = element_tile(44, key, True)
            fade = 1.0 if key == active else 0.45
            paste_fade(base, tile, 62 + j * 52, 512, fade)
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        d.text((270, 532), "version", font=get_font("mono", 8),
               fill=(150, 165, 190, 200), anchor="mm")
        base.paste(ov, (0, 0), ov)
        # your star chooses; a warm beam points at the active half of the toggle
        draw_you_star(base, st, hx, hy, t, size=0.78, alpha=1.0, show_you=True)
        if mode in ("gender", "role"):
            on_right = state in ("M",)
            bx = 250 + (70 if on_right else -70)
            draw_link(base, (hx, hy), (bx, 152), t, YOU_COL, 0.5, dotted=True, sag=-18)
        elif mode == "ampm":
            draw_link(base, (hx, hy), (130 if state == "AM" else 380, 462), t, YOU_COL, 0.45,
                      dotted=True, sag=-20)
        else:
            draw_link(base, (hx, hy), (260, 300), t, YOU_COL, 0.35, dotted=True, sag=-22)

        if mode == "role" and state in ("S", "M"):
            # collar and bell; your star holds the leash in S, she holds it in M
            ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            d = ImageDraw.Draw(ov)
            d.arc((736, 270, 800, 330), 200, 340, fill=(*C["pink"], 210), width=3)
            d.ellipse((758, 324, 776, 342), fill=(*C["amber"], 235), outline=(255, 248, 220, 200), width=1)
            base.paste(ov, (0, 0), ov)
            if state == "S":
                draw_link(base, (hx, hy), (767, 332), t, C["pink"], 0.55, dotted=False, sag=60, n=28)
            else:
                draw_link(base, (768, 330), (hx - 8, hy), t, C["pink"], 0.55, dotted=False, sag=50, n=28)

    def _switches2_trance(self, base, t, f):
        st = self.store
        hx, hy = 505 + 26 * math.sin(t * 1.1), 370 + 10 * math.cos(t * 1.3)
        draw_link(base, (hx, hy), (632, 350), t, C["pink"], 0.5, dotted=True, sag=-18)
        draw_you_star(base, st, hx, hy, t, size=0.85, alpha=1.0, show_you=True)
        Y.element_card(base, 690, 560, 230, 86, "Ne", state="trance glow", fade=0.86, t=t)
