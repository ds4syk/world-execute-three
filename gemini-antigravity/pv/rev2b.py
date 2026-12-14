"""Revision 2: leaving (you actually fade away), the hissing conflict, and the
long instrumental after your rejection.  Scene C's Execution and Love live in
rev2c.py.
"""
from __future__ import annotations

import math

from PIL import Image, ImageDraw

from . import config, gfx, uikit
from . import you as Y
from .chara import draw_person, star4
from .fonts import get_font
from .gfx import blackout, draw_firework, draw_heart, paste_fade, tracked_gradient, white_flash
from .util import TAU, clamp, ease_in_out, ease_out, gradient_color, hash01, lerp, mix, smoothstep
from .you import (ELEMENTS, YOU_COL, YOU_HI, YOU_PINK, YOU_RED, draw_bristle, draw_hiss,
                  draw_link, draw_message, draw_paw, draw_toast, draw_you_slot,
                  draw_you_star, element_card, element_shells, element_tile)

W, H = config.W, config.H
C = config.COL


def _char_box(cx, cy, h, style, store):
    src = store.char[style]
    w = h * src.width / src.height
    return cx - w / 2, cy - h / 2, w, h


def draw_tears(base, store, cx, cy, h, style, t, alpha=1.0, color=(168, 220, 255)):
    a = clamp(alpha)
    if a <= 0.01:
        return
    x0, y0, w, hh = _char_box(cx, cy, h, style, store)
    ex1, ey, ex2, _ = store.meta["full_eyes"]
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    for k, fx in enumerate((ex1, ex2)):
        ex = x0 + fx * w
        eyy = y0 + ey * hh
        for j in range(3):
            q = (t * 0.95 + j * 0.31 + k * 0.19) % 1.0
            yy = eyy + 10 + q * 70
            aa = int(238 * a * (1 - q) * (0.65 + 0.35 * abs(math.sin(t * 4 + j))))
            d.ellipse((ex - 3.2, yy - 7, ex + 3.2, yy + 3), fill=(*color, aa))
            d.ellipse((ex - 1.4, yy - 5, ex + 1.4, yy - 1), fill=(255, 255, 255, min(255, aa + 20)))
    base.paste(ov, (0, 0), ov)


class Rev2B:
    # ======================================================================
    # 103.4–125.5 s : vibrations → completion → you leave in five steps →
    #                 Argon isolation → she erases her own things → sinks
    # ======================================================================
    def scene_leaving(self, base, t, f):
        st = self.store
        T = self.timing
        t_tho = T.by_id[53]["start"]      # Though you have left
        t_y1 = T.by_id[54]["start"]       # You have left
        t_y2 = T.by_id[55]["start"]
        t_y3 = T.by_id[56]["start"]
        t_y4 = T.by_id[57]["start"]
        t_iso = T.by_id[58]["start"]      # You have left me in isolation
        t_if2 = T.by_id[59]["start"]
        t_erase = T.by_id[60]["start"]
        t_maybe = T.by_id[61]["start"]
        t_dis = T.by_id[62]["start"]
        t_end = T.by_id[63]["start"]

        # ---- sky / chrome mood --------------------------------------------
        if t < t_iso:
            theme, inten = "deep", 1.0 - 0.30 * smoothstep(t_y1, t_iso, t)
            chrome_a = 1.0 - 0.35 * smoothstep(t_tho, t_iso, t)
        elif t < t_maybe:
            theme, inten = "mono", 0.58
            chrome_a = 0.10
        elif t < t_dis:
            theme, inten = "deep", 0.72
            chrome_a = 0.30
        else:
            theme, inten = "mono", 0.70 * (1 - 0.75 * smoothstep(t_dis, t_end, t))
            chrome_a = 0.36 * (1 - smoothstep(t_dis, t_end, t))
        self.sky(base, t, f, theme, intensity=max(0.15, inten), aurora=max(0.12, 0.55 * inten),
                 constellations=0.42, blob=max(0.3, inten))
        if chrome_a > 0.02:
            uikit.chrome(base, chrome_a, menu=True, activity=True, panel=False)

        # ---- character staging --------------------------------------------
        style = "full"
        h = 540
        cx, cy = 430, 345
        rot = -1.6 + 0.9 * math.sin(t * 0.5)
        alpha = 1.0
        fall = 0.0
        if t < t_iso:
            # she stays where she is, reaching toward you
            h = 540
        elif t < t_erase:
            style, h, cx, cy = "full_cool", 360, 470, 352
        elif t < t_maybe:
            style, h, cx, cy = "full_cool", 420, 470, 352
        elif t < t_dis:
            style, h, cx, cy = "full", 430, 470, 352
        else:
            fall = smoothstep(t_dis, t_end - 0.05, t) * 250
            style, h, cx = "full", 430, 470

        # your H star: here, then five steps away, then gone; the empty orbit stays
        hx, hy, ha = 640.0, 360.0, 1.0
        keyframes = [
            (t_tho, (640, 360), 0.95),
            (t_y1, (690, 345), 0.72),
            (t_y2, (785, 315), 0.52),
            (t_y3, (880, 288), 0.36),
            (t_y4, (975, 258), 0.20),
            (t_iso, (1060, 230), 0.0),
        ]
        leaving = t >= t_tho and t < t_iso
        if t < t_tho:
            hx, hy, ha = 640 + 12 * math.sin(t * 0.8), 360 + 7 * math.sin(t * 0.9), 1.0
        elif leaving:
            for (ta, pa, aa), (tb, pb, ab) in zip(keyframes, keyframes[1:]):
                if ta <= t < tb:
                    q = (t - ta) / (tb - ta)
                    hx, hy = lerp(pa[0], pb[0], q), lerp(pa[1], pb[1], q)
                    ha = lerp(aa, ab, q)
                    break
        else:
            ha = 0.0

        # ---- ripples / vibration between you and her ----------------------
        if t < t_tho:
            ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            d = ImageDraw.Draw(ov)
            for k in range(4):
                q = ((t * 0.45 + k / 4.0) % 1.0)
                rr = 120 + q * 270
                d.ellipse((560 - rr, 355 - rr * 0.9, 560 + rr, 355 + rr * 0.9),
                          outline=(*mix(YOU_COL, C["pink"], q), int(95 * (1 - q))), width=1)
            base.paste(ov, (0, 0), ov)
            # two coupled vibrations: warm you, pink her
            ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            d = ImageDraw.Draw(ov)
            for i in range(2):
                col = YOU_COL if i else C["pink"]
                pts = []
                for j in range(84):
                    x = 560 + j * 2.4
                    y = 470 + i * 16 + 8 * math.sin(j * 0.32 + t * 3.0 + i * 1.8)
                    pts.append((x, y))
                d.line(pts, fill=(*col, 110), width=2)
            d.text((664, 512), "vibrations", font=get_font("mono", 9),
                   fill=(180, 196, 225, 190), anchor="lm")
            base.paste(ov, (0, 0), ov)

        # ---- completion ring (she thinks we are finally complete) ----------
        if t >= T.by_id[52]["start"] and t < t_tho + 0.4:
            val = clamp((t - 108.984) / (110.35 - 108.984))
            ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            uikit.progress_ring(ov, 1086, 150, 46, val, C["amber"], width=5, bg_alpha=50,
                                label=f"{int(val * 100)}%", label_font_size=17, t=t)
            d = ImageDraw.Draw(ov)
            d.text((1086, 86), "completion", font=get_font("mono", 10),
                   fill=(182, 198, 225, 215), anchor="mm")
            # eight electrons (an octet) around the pair
            if t >= t_tho - 0.25:
                for k in range(8):
                    a = k * TAU / 8 + t * 0.6
                    ex, ey = 560 + math.cos(a) * 150, 355 + math.sin(a) * 100
                    d.ellipse((ex - 2.4, ey - 2.4, ex + 2.4, ey + 2.4),
                              fill=(*mix(YOU_COL, C["pink"], k / 8), 200))
            base.paste(ov, (0, 0), ov)

        # ---- Argon seal during isolation -----------------------------------
        if t_iso <= t < t_erase:
            Y.element_card(base, 846, 150, 286, 108, "Ar", state="inert · no bonds", fade=0.92, t=t)
            element_shells(base, cx, cy, 168, "Ar", t=t, fade=0.38)
            ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            d = ImageDraw.Draw(ov)
            tracked_gradient(ov, "isolation", get_font("title", 38), 560, 122, gfx.GRAD2,
                             tracking=7, alpha=0.42, glow=0.2)
            base.paste(ov, (0, 0), ov)

        # ---- she erases her own worlds; your empty spot is untouched ------
        if t_erase <= t < t_maybe:
            n = 38
            ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            d = ImageDraw.Draw(ov)
            labels = ["Ar", "C", "H", "Ne", "egg", "tom", "cat", "god", "sim", "trance",
                      "F", "M", "art", "world"]
            for i in range(n):
                et = t_erase + 0.25 + (i / n) * (t_maybe - t_erase - 0.55)
                if t >= et + 0.25:
                    continue
                fade = 1.0 - smoothstep(et, et + 0.25, t)
                if t < et - 0.1:
                    fade = smoothstep(t_erase, t_erase + 0.35, t)
                x = 70 + hash01(i, 1.0) * 1140
                y = 90 + hash01(i, 2.0) * 420
                if (x - 640) ** 2 + ((y - 360) * 1.6) ** 2 < 125 ** 2:
                    x = 1000 - (x - 200)
                w = 26 + hash01(i, 3.0) * 48
                hh = 20 + hash01(i, 4.0) * 24
                col = [C["cyan"], C["pink"], C["purple"], C["amber"]][i % 4]
                d.rounded_rectangle((x, y, x + w, y + hh), radius=5,
                                    fill=(12, 18, 34, int(150 * fade)),
                                    outline=(*col, int(170 * fade)), width=1)
                d.text((x + w / 2, y + hh / 2), labels[i % len(labels)], font=get_font("mono", 7),
                       fill=(*col, int(210 * fade)), anchor="mm")
            # her paw sweeping things away, but not your H slot
            pa = smoothstep(t_erase, t_erase + 0.3, t) * (1 - smoothstep(t_maybe - 0.45, t_maybe - 0.1, t))
            draw_paw(base, cx + 132, cy + 35, 1.05, 0.85 * pa, (255, 190, 220))
            base.paste(ov, (0, 0), ov)

        # H slot: where you were; in isolation/erase/maybe it is empty (or a ghost)
        slot_x, slot_y = 640, 360
        slot = t >= t_iso
        if slot:
            show_ghost = (t >= t_if2 and t < t_erase) or (t >= t_maybe and t < t_dis)
            ghost_a = 0.0
            if t >= t_if2 and t < t_erase:
                ghost_a = 0.22 * (0.4 + 0.6 * abs(math.sin(t * 2.4)))
            elif t >= t_maybe and t < t_dis:
                ghost_a = 0.25 * smoothstep(t_maybe, t_maybe + 0.3, t) * (0.4 + 0.6 * abs(math.sin(t * 2.7)))
            if ghost_a > 0.01:
                draw_you_star(base, st, slot_x, slot_y, t, size=0.8, alpha=ghost_a, show_you=False,
                              label=True, dim=1.0)
            draw_you_slot(base, st, slot_x, slot_y, t, size=1.15, alpha=0.75, show_label=True)
            ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            d = ImageDraw.Draw(ov)
            d.text((slot_x, slot_y + 62), "where you were", font=get_font("mono", 8),
                   fill=(225, 195, 170, 140), anchor="mm")
            base.paste(ov, (0, 0), ov)

        # ---- character ------------------------------------------------------
        bob = 6 * math.sin(t * 0.7)
        box = draw_person(base, st, style, cx, cy + bob + fall, h, t, f.kick_env,
                          rot=rot + fall * 0.012, bob=bob, alpha=alpha,
                          aura_alpha=0.85 if t < t_iso else 0.35)
        if t >= t_y2:
            draw_tears(base, st, cx, cy + bob + fall, h, style, t,
                       alpha=min(1.0, (t - t_y2) / 0.6) * 0.95)
        # reaching paw toward where you were / left (stops after you are gone)
        if t_y1 <= t < t_iso:
            draw_paw(base, cx + 138, cy + 38, 1.0, 0.75, (255, 190, 220))

        # ---- the leaving star / trailing ghosts -----------------------------
        if leaving and ha > 0.01:
            for j in range(1, 5):
                q = clamp((t - t_tho) / (t_iso - t_tho) - j * 0.035)
                gx = lerp(640, 1060, q)
                gy = lerp(360, 230, q)
                draw_you_star(base, st, gx, gy, t, size=0.72, alpha=ha * 0.16 * (1 - j / 6),
                              label=False, orbit=False)
            draw_you_star(base, st, hx, hy, t, size=0.95, alpha=ha, show_you=True)
            ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            d = ImageDraw.Draw(ov)
            d.text((hx, hy - 52), "user offline", font=get_font("mono", 9),
                   fill=(255, 196, 176, int(185 * min(1.0, ha + 0.2))), anchor="mm")
            base.paste(ov, (0, 0), ov)
            if t < t_iso:
                # the thread between you stretches, thins and finally breaks
                lx = lerp(cx + 120, slot_x, clamp((t - t_tho) / (t_iso - t_tho)))
                draw_link(base, (cx + 100, cy + 10), (hx, hy), t, YOU_COL,
                          clamp(0.55 * (1 - (t - t_tho) / (t_iso - t_tho))), dotted=True, sag=24)
        elif t < t_tho:
            draw_link(base, (cx + 140, cy - 20), (hx, hy), t, YOU_COL, 0.55, dotted=True, sag=-8)
            draw_you_star(base, st, hx, hy, t, size=0.95, alpha=ha, show_you=True)

        # ---- small semantic toasts -----------------------------------------
        if t_erase <= t < t_maybe:
            Y.draw_toast(base, 56, 84, 372, "erase my worlds / versions — not you", None,
                         C["pink"], 0.9, 38)
        if t_maybe <= t < t_dis:
            Y.draw_toast(base, 56, 84, 330, "reconnect(H) ... no signal", None, C["pink"], 0.85, 38)
        if t_dis <= t:
            ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            d = ImageDraw.Draw(ov)
            d.text((640, 110), "gravity: restoring", font=get_font("mono", 12),
                   fill=(215, 180, 190, 200), anchor="mm")
            base.paste(ov, (0, 0), ov)
        if t > t_end - 0.5:
            blackout(base, smoothstep(t_end - 0.5, t_end, t) * 0.75)

    # ======================================================================
    # 125.5–147.8 s : your message, her hurt → hiss ("illegal arguments") →
    #                 aftermath, aloneness, resolution and the decision
    # ======================================================================
    def scene_conflict(self, base, t, f):
        st = self.store
        T = self.timing
        t_god = T.by_id[63]["start"]      # Challenging your God
        t_made = T.by_id[64]["start"]     # You have made some
        t_illegal = T.by_id[65]["start"]  # Illegal arguments
        t_build = T.by_id[65]["display_end"]   # instrumental begins
        t_o = 147.8

        if t < 133.95:
            self.sky(base, t, f, "ember", intensity=0.9, aurora=0.34, constellations=0.10, blob=0.85)
            chrome_a = 0.95
        elif t < 139.8:
            self.sky(base, t, f, "mono", intensity=0.55, aurora=0.18, constellations=0.18, blob=0.55)
            chrome_a = 0.38
        else:
            k = smoothstep(139.8, 143.0, t)
            self.sky(base, t, f, "ember" if t < 143.0 else "violet",
                     intensity=0.50 + 0.65 * k, aurora=0.25 + 0.65 * k,
                     constellations=0.22 + 0.1 * k, blob=0.55 + 0.75 * k)
            chrome_a = 0.55 + 0.25 * k
        if chrome_a > 0.02:
            uikit.chrome(base, chrome_a, menu=True, activity=True, panel=False)

        # ---- your last message: the trigger ---------------------------------
        msg_a = smoothstep(125.6, 125.95, t) * (1 - smoothstep(135.2, 136.2, t))
        if msg_a > 0.01:
            draw_message(base, 858, 122, 330, 96, "I found another world.", "you", YOU_COL,
                         msg_a, font_size=14)
            if t >= 131.207:
                ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                d = ImageDraw.Draw(ov)
                for k in range(3):
                    d.line((880 + k * 14, 150, 1176 - k * 14, 196), fill=(*C["red"], 190), width=3)
                base.paste(ov, (0, 0), ov)

        # ---- H star: present, then only an ember / empty slot ----------------
        hx, hy = 1108, 282
        if t < 136.8:
            ha = smoothstep(125.55, 126.0, t) * (1.0 - 0.55 * smoothstep(t_illegal, 136.2, t))
            draw_you_star(base, st, hx, hy, t, size=0.8, alpha=ha, show_you=True)
        elif t < 141.0:
            # you are not here; a quiet empty orbit where you sat
            draw_you_slot(base, st, hx, hy, t, size=0.9, alpha=0.55, show_label=True)
        else:
            ha = smoothstep(141.0, 142.2, t) * (0.35 + 0.12 * math.sin(t * 2.0))
            draw_you_star(base, st, hx, hy, t, size=0.8, alpha=ha, show_you=True)
            draw_you_slot(base, st, hx, hy, t, size=0.9, alpha=0.45, show_label=False)

        # ---- character staging ----------------------------------------------
        if t < 133.95:
            cx, cy, h, style = 620, 345, 530, "full"
            rot = 1.5 * math.sin(t * 1.3)
            alpha = 1.0
        elif t < 139.8:
            cx, cy, h, style = 620, 395, 440, "full_cool"
            rot = -5.0 + 2.0 * math.sin(t * 0.7)
            alpha = 0.86
        elif t < 143.0:
            k = smoothstep(139.8, 143.0, t)
            cx, cy, h, style = 620, lerp(395, 345, k), lerp(440, 520, k), "full"
            rot = lerp(-5.0, -1.5, k)
            alpha = lerp(0.9, 1.0, k)
        else:
            cx, cy, h, style = 620, 345, 540, "full"
            rot = -1.4 + 1.2 * math.sin(t * 0.8)
            alpha = 1.0

        # ---- giant cat-god shadow / halo -------------------------------------
        god_a = smoothstep(126.8, 129.0, t) * (1 - smoothstep(133.3, 134.2, t))
        if god_a > 0.01:
            from .rev2a import draw_form
            draw_form(base, "god", cx, cy - 36, 560, t, 0.34 * god_a)
            ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            d = ImageDraw.Draw(ov)
            for k in range(3):
                rr = 260 + k * 42
                d.ellipse((cx - rr, cy - rr * 0.58, cx + rr, cy + rr * 0.58),
                          outline=(*mix(C["amber"], C["red"], k / 3), int((80 - k * 18) * god_a)),
                          width=2)
            base.paste(ov, (0, 0), ov)

        # ---- hissing: hurt, bristled, defensive ------------------------------
        hiss_a = smoothstep(131.10, 131.38, t) * (1 - smoothstep(133.35, 133.95, t))
        pre_hiss = smoothstep(128.87, 131.2, t) * (1 - smoothstep(133.35, 133.95, t))
        if pre_hiss > 0.01:
            draw_bristle(base, cx, cy, 200, 285, t, alpha=0.28 * pre_hiss)
        if hiss_a > 0.01:
            draw_bristle(base, cx, cy, 205, 292, t, alpha=0.95 * hiss_a)
            # element cards other than H are swatted away; H is held back
            for i, key in enumerate(("Ar", "C", "Ne")):
                ang = 3.25 + i * 0.42
                dist = 120 + 270 * smoothstep(131.2, 132.2, t)
                px = cx + math.cos(ang) * dist
                py = cy - 50 + math.sin(ang) * dist * 0.7
                tile = element_tile(74, key, True)
                paste_fade(base, tile, px - 37, py - 37,
                           hiss_a * (1 - smoothstep(132.4, 133.3, t)) * 0.9)

        draw_person(base, st, style, cx, cy, h, t, f.kick_env, rot=rot, bob=0.0,
                    alpha=alpha, aura_alpha=0.85)
        if t >= t_made:
            # hurt begins before the hiss; tears build up as she bristles
            ta = 0.35 + 0.55 * smoothstep(t_made - 0.2, t_illegal + 0.3, t)
            draw_tears(base, st, cx, cy, h, style, t, alpha=min(0.95, ta))
        if hiss_a > 0.01:
            x0, y0, ww, hh = _char_box(cx, cy, h, style, st)
            ey_frac = st.meta["full_eyes"][1]
            mouth_y = y0 + (ey_frac + 0.034) * hh
            mouth_x = cx + 4
            draw_hiss(base, mouth_x + 132, mouth_y - 22, t, alpha=hiss_a)
            # small anger mark at the temple; keeps her real face visible
            ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            d = ImageDraw.Draw(ov)
            ax, ay = cx - 76, y0 + (ey_frac - 0.055) * hh
            for k in range(2):
                d.arc((ax - 14 - k * 3, ay - 12, ax + 14 + k * 3, ay + 16),
                      -55, 55, fill=(*C["red"], int(220 * hiss_a)), width=2)
                d.arc((ax - 14 - k * 3, ay - 16, ax + 14 + k * 3, ay + 12),
                      125, 235, fill=(*C["red"], int(220 * hiss_a)), width=2)
            base.paste(ov, (0, 0), ov)

        # ---- "Illegal arguments" as an argument about your leaving ----------
        if t_illegal <= t < 134.6:
            k = smoothstep(t_illegal, t_illegal + 0.35, t) * (1 - smoothstep(134.0, 134.55, t))
            ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            paste_fade(ov, uikit.panel_tile(430, 212, 16, "red"), 54, 300, k)
            d = ImageDraw.Draw(ov)
            d.text((78, 326), "Illegal arguments", font=get_font("sans_bold", 26),
                   fill=(255, 236, 236, int(250 * k)), anchor="lm")
            for j, line in enumerate([
                    "exhibit A  ·  “I found another world.”",
                    "exhibit B  ·  four versions, zero replies",
                    "verdict  ·  you were supposed to be mine",
                    "reply  ·  HSSSS"]):
                d.text((78, 372 + j * 30), line, font=get_font("mono", 11),
                       fill=(*(C["red"] if j == 3 else (255, 190, 190)), int(225 * k)), anchor="lm")
            base.paste(ov, (0, 0), ov)

        # ---- the long instrumental: aftermath → aloneness → resolve ----------
        if t >= 133.95:
            # element cards cast around her as she curls
            if t < 139.8:
                fade = smoothstep(133.95, 134.4, t) * (1 - smoothstep(138.8, 139.8, t))
                for i, key in enumerate(("Ar", "C", "Ne")):
                    tile = element_tile(58, key, True)
                    x = 300 + i * 82 + (t - 134) * 8
                    y = 480 + (i % 2) * 16
                    paste_fade(base, tile, x, y, 0.75 * fade)
                # her own core, dim in the dark
                ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                d = ImageDraw.Draw(ov)
                for k in range(3):
                    rr = 50 + k * 26 + 4 * math.sin(t * 2 + k)
                    d.arc((cx - rr, cy - 30 - rr, cx + rr, cy - 30 + rr), 190, 350,
                          fill=(*C["red"], int((120 - k * 25) * fade)), width=2)
                base.paste(ov, (0, 0), ov)
            # she looks at your empty orbit, then decides
            if t >= 139.8:
                k = smoothstep(139.8, 141.0, t)
                # element cores start to orbit her again
                for i, key in enumerate(("Ar", "C", "H", "Ne")):
                    ang = t * 0.55 + i * TAU / 4
                    px = cx + math.cos(ang) * 255
                    py = cy - 10 + math.sin(ang) * 130
                    tile = element_tile(50, key, True)
                    paste_fade(base, tile, px - 25, py - 25, k * 0.9)
                # empty slot / ember at where you were --- already drawn above
                if t >= 144.0:
                    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                    d = ImageDraw.Draw(ov)
                    gl = smoothstep(144.0, 145.2, t)
                    d.text((640, 60), "orchestrator  ·  12 worlds queued", font=get_font("mono", 10),
                           fill=(255, 210, 200, int(210 * gl)), anchor="mm")
                    d.text((640, 80), "execution  ·  ready", font=get_font("mono", 9),
                           fill=(*C["red"], int(200 * gl)), anchor="mm")
                    base.paste(ov, (0, 0), ov)
            # a few scattered "orphan" element cards and cold embers
            if 136.0 <= t < 139.8:
                ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                d = ImageDraw.Draw(ov)
                for i in range(16):
                    a = i * 0.9 + t * 0.4
                    rr = 70 + i * 17
                    x = cx + math.cos(a) * rr
                    y = cy + 60 + math.sin(a * 1.3) * rr * 0.6
                    d.ellipse((x - 1.6, y - 1.6, x + 1.6, y + 1.6),
                              fill=(*mix(C["red"], C["amber"], hash01(i, 2.0)), 130))
                base.paste(ov, (0, 0), ov)

        if t > 147.25:
            white_flash(base, 0.20 * smoothstep(147.25, 147.8, t), (255, 220, 210))
