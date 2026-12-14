"""Narrative revision (v2) for world.execute(me); // terminal dragon.

This module keeps the version-A Codex terminal aesthetic/engine but rewrites
the storyboard semantics around the relationship between "me" (the white
dragon) and "you" (the user).  "You" is a warm amber orb + cursor + prompt /
input box / hand that recurs throughout the film.

Lyric text is looked up at runtime from ../input/timing.json through
engine.ly(); no complete lyric line is stored in this file.
"""
from __future__ import annotations

import functools
import math
import random

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageOps

import engine as E
from engine import (
    W, H, TOP_H, MAIN_Y0, MAIN_Y1, BAND_Y0, LEFT, RIGHT, FULL,
    BG, BG_IMG, PANEL, PANEL2, INK, DIM, FAINT, VIOLET, LVIOLET, GREEN, RED,
    BLUE, CYAN, YELLOW, PINK, BAND_BG, DIFF_GREEN_BG, DIFF_RED_BG,
    mix, font, font_cjk, has_cjk, text, rect_draw, pane_frame, feed,
    token_rain, scan_cursor, progress_bar, draw_tail, draw_wings, draw_cloud,
    put_char, put, heart_shape, ecg_vals,
    split_sprite, ring_of_chars, exec_stamp, diff_cascade, error_rain,
    grid_lines, sparkline, sine_vals, typewriter, apply_main_effects,
    ly, lstart, ldend, ID2LINE, make_entries, active_line_id, last_line_id,
    n_exec, EXEC_STARTS, EXEC_COLORS, cloud_sprite, sprite,
)

# --------------------------------------------------------------------------- #
# "YOU" — a warm amber presence (avatar + cursor + input + message + hand)
# --------------------------------------------------------------------------- #
YOU = (255, 184, 112)
YOU_HI = (255, 232, 198)
YOU_DIM = (132, 98, 70)
YOU_OFF = (112, 104, 98)
YOU_BG = (40, 31, 24)
YOU_LINE = (150, 108, 70)


def _state_color(state):
    return {
        "on": (255, 184, 112),
        "happy": (255, 206, 140),
        "dim": (132, 98, 70),
        "away": (168, 124, 88),
        "offline": (112, 104, 98),
        "gone": (86, 76, 66),
    }.get(state, (255, 184, 112))


def you_avatar(d, cx, cy, r=12, state="on", t=0.0, label=None, cursor=True,
               label_size=9, label_color=None, lp=None):
    """The consistent sign of "you": warm orb + small cursor arrow."""
    col = _state_color(state)
    if state == "gone":
        for a in range(0, 360, 45):
            d.arc((cx - r, cy - r, cx + r, cy + r), a, a + 22, fill=mix(BG, col, 0.9), width=2)
        d.ellipse((cx - 2, cy - 2, cx + 2, cy + 2), fill=mix(BG, col, 0.7))
    else:
        if state in ("on", "happy"):
            rr = r + 6 + 2 * math.sin(t * 3.0)
            d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), fill=mix(BG, col, 0.10))
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=mix(BG, col, 0.92 if state in ("on", "happy") else 0.55),
                  outline=mix(BG, col, 0.95), width=2)
        hi = mix(col, (255, 255, 255), 0.55 if state in ("on", "happy") else 0.22)
        d.ellipse((cx - r * 0.42, cy - r * 0.42, cx + r * 0.42, cy + r * 0.42), fill=mix(BG, hi, 0.95))
        if state == "online" or state == "away":
            pass
    if cursor and state not in ("gone", "offline"):
        ax, ay = cx + r * 0.75, cy + r * 0.75
        s = max(0.7, r / 14.0)
        d.polygon([(ax, ay), (ax + 15 * s, ay + 5 * s), (ax + 8 * s, ay + 8 * s), (ax + 6 * s, ay + 15 * s)],
                  fill=mix(BG, YOU_HI, 0.92 if state in ("on", "happy") else 0.55),
                  outline=mix(BG, col, 0.95))
    if state == "happy":
        d.polygon(heart_shape(cx + r + 10, cy - r - 10, 6 + 2 * math.sin(t * 4)), fill=mix(BG, PINK, 0.95))
    if label:
        text(d, (cx, cy + r + 7), label, label_size, label_color or mix(BG, col, 0.9), anchor="mt")


def you_input(d, rect, t, text_="", state="on", placeholder="Ask Codex to do anything",
              typing=None, t0=0.0, label=None, size=13, avatar=True, avatar_r=7,
              speed=34.0):
    """A Codex prompt input box that always belongs to "you"."""
    x0, y0, x1, y1 = rect
    cy = (y0 + y1) // 2
    on = state in ("on", "happy")
    dim = state == "dim"
    if state == "gone":
        fill, outline = (10, 10, 15), (82, 70, 56)
    elif state == "offline":
        fill, outline = (17, 16, 20), (74, 70, 68)
    elif dim:
        fill, outline = (24, 20, 19), (92, 72, 54)
    else:
        fill, outline = YOU_BG, YOU_LINE
    rect_draw(d, (x0, y0, x1, y1), fill=fill, outline=outline, radius=8)
    if state == "gone":
        for kx in range(x0 + 10, x1 - 10, 16):
            d.line((kx, y0 + 1, kx + 8, y0 + 1), fill=(104, 86, 66), width=1)
            d.line((kx, y1 - 1, kx + 8, y1 - 1), fill=(104, 86, 66), width=1)
    tx = x0 + 12
    if avatar:
        you_avatar(d, x0 + 22, cy, r=avatar_r, state=state, t=t, cursor=False)
        tx = x0 + 40
    shown = ""
    if typing is not None:
        shown = typewriter(typing, t, t0, speed)
    elif text_:
        shown = text_
    fam = "cjk" if has_cjk(shown or placeholder) else "jb"
    f = font(size, "regular", fam)
    if shown:
        avail = x1 - tx - 16
        while f.getlength(shown) > avail and len(shown) > 2:
            shown = shown[:-2] + "…"
        text(d, (tx, cy), shown, size, mix(YOU_BG, YOU_HI, 0.95 if state in ("on", "happy") else 0.55),
             "regular", anchor="lm", family="auto")
        cxp = tx + f.getlength(shown) + 6
    else:
        ph = placeholder if state in ("on", "happy", "dim") else ("no response · offline" if state == "offline" else "your seat · empty")
        avail = x1 - tx - 12
        while f.getlength(ph) > avail and len(ph) > 2:
            ph = ph[:-2] + "…"
        text(d, (tx, cy), ph, size, mix(YOU_BG, (120, 105, 96) if not dim else (86, 72, 60), 0.85),
             "regular", anchor="lm", family="auto")
        cxp = tx
    if on and int(t * 2.2) % 2 == 0:
        wdt = max(6, int(size * 0.55))
        d.rectangle((cxp, cy - size // 2 - 1, cxp + wdt, cy + size // 2 + 1), fill=YOU)
    if label:
        text(d, (x0 + 6, y0 - 14), label, 9, mix(BG, YOU, 0.8), "medium")


def you_bubble(d, x, y, w, text_, t, state="on", size=14, tail=True):
    """A chat bubble typed by "you".  Returns its height."""
    fam = "cjk" if has_cjk(text_) else "jb"
    f = font(size, "regular", fam)
    lines = E.wrap_text(text_, f, w - 26)
    lh = int(size * 1.45)
    hgt = len(lines) * lh + 16
    col = _state_color(state)
    if state in ("on", "happy"):
        fill, outline, tcol = (42, 32, 25), mix(YOU_BG, col, 0.85), (255, 238, 214)
    elif state == "offline":
        fill, outline, tcol = (20, 19, 20), (86, 80, 76), (140, 134, 128)
    else:
        fill, outline, tcol = (26, 22, 20), (100, 80, 62), (176, 152, 126)
    rect_draw(d, (x, y, x + w, y + hgt), fill=fill, outline=outline, radius=8)
    d.rectangle((x, y + 6, x + 3, y + hgt - 6), fill=mix(BG, col, 0.9))
    if tail:
        d.polygon([(x - 9, y + 14), (x, y + 10), (x, y + 24)], fill=mix(BG, col, 0.9))
    for i, ln in enumerate(lines):
        text(d, (x + 14, y + 7 + i * lh), ln, size, tcol, "regular", family="auto")
    return hgt


def you_hand(d, x, y, s=1.0, from_right=True, state="on", t=0.0, alpha=1.0):
    """A warm hand with a dark sleeve reaching in from the edge.  (x,y) = palm centre."""
    if alpha <= 0.02:
        return
    sgn = 1 if from_right else -1
    skin = mix(BG, (255, 214, 170), 0.88 * alpha if state in ("on", "happy") else 0.42 * alpha)
    shade = mix(BG, (196, 150, 108), 0.80 * alpha)
    edge = mix(BG, (92, 62, 44), 0.90 * alpha)
    sleeve = mix(BG, (34, 28, 46), 0.92 * alpha)
    # sleeve from the edge to the wrist
    d.line([(x + sgn * 260 * s, y + 34 * s), (x + sgn * 86 * s, y + 14 * s)],
           fill=mix(BG, (18, 15, 26), 0.95 * alpha), width=int(38 * s))
    d.line([(x + sgn * 258 * s, y + 34 * s), (x + sgn * 86 * s, y + 14 * s)], fill=sleeve, width=int(32 * s))
    d.line([(x + sgn * 96 * s, y + 4 * s), (x + sgn * 90 * s, y + 24 * s)], fill=shade, width=int(7 * s))
    fd = -sgn
    # palm
    d.ellipse((x - 30 * s, y - 27 * s, x + 30 * s, y + 27 * s), fill=edge)
    d.ellipse((x - 26 * s, y - 23 * s, x + 26 * s, y + 23 * s), fill=skin)
    # four separate fingers pointing toward the scene
    for k, off in enumerate((-18, -6, 6, 18)):
        x0, y0 = x + fd * 14 * s, y + off * s
        ln = (50 if k in (1, 2) else 44) * s
        x1, y1 = x0 + fd * ln, y0 - 2 * s
        d.line([(x0, y0), (x1, y1)], fill=edge, width=int(13 * s))
        d.line([(x0, y0), (x1, y1)], fill=skin, width=int(9 * s))
        d.ellipse((x1 - 5 * s, y1 - 5 * s, x1 + 5 * s, y1 + 5 * s), fill=edge)
        d.ellipse((x1 - 3 * s, y1 - 3 * s, x1 + 3 * s, y1 + 3 * s), fill=skin)
    # thumb
    x0, y0 = x + fd * 2 * s, y - 20 * s
    x1, y1 = x + fd * 36 * s, y - 44 * s
    d.line([(x0, y0), (x1, y1)], fill=edge, width=int(14 * s))
    d.line([(x0, y0), (x1, y1)], fill=skin, width=int(9 * s))
    d.ellipse((x1 - 5 * s, y1 - 5 * s, x1 + 5 * s, y1 + 5 * s), fill=skin)
    # a soft amber spark at the fingertips ties the hand to "you"
    d.ellipse((x + fd * 78 * s - 3, y - 2 * s - 3, x + fd * 78 * s + 3, y - 2 * s + 3), fill=mix(BG, YOU, 0.6 * alpha))



# --------------------------------------------------------------------------- #
# real-photo plates (curated Wikimedia Commons assets in assets/web/)
# --------------------------------------------------------------------------- #
WEB_DIR = E.ROOT / "assets" / "web"
PH_EG = ((9, 8, 18), (80, 56, 140), (216, 198, 255))
PH_TO = ((18, 7, 12), (145, 35, 60), (255, 188, 196))
PH_CAT = ((13, 10, 18), (105, 72, 45), (255, 218, 176))
PH_GOD = ((6, 5, 16), (86, 66, 150), (228, 216, 255))


@functools.lru_cache(maxsize=32)
def _web_raw(name):
    return Image.open(WEB_DIR / name).convert("RGB")


def _halftone_mask(g, cell=5, gamma=1.0):
    """A light-dot halftone screen generated from a grayscale image."""
    w, h = g.size
    gw, gh = (w + cell - 1) // cell, (h + cell - 1) // cell
    small = g.resize((gw, gh), Image.BOX)
    px = small.load()
    mask = Image.new("L", (w, h), 0)
    md = ImageDraw.Draw(mask)
    for j in range(gh):
        for i in range(gw):
            v = px[i, j] / 255.0
            r = (v ** gamma) * cell * 0.54
            if r > 0.35:
                cx, cy = i * cell + cell / 2, j * cell + cell / 2
                md.ellipse((cx - r, cy - r, cx + r, cy + r), fill=255)
    return mask


def _web_style(im, style, pal, color_mix=0.40, cell=5, pixel=4):
    if style == "ink":
        g = ImageOps.grayscale(im)
        g = ImageOps.autocontrast(g, cutoff=1)
        g = ImageOps.invert(g)
        return ImageOps.colorize(g, pal[0], pal[2], pal[1])
    g = ImageOps.grayscale(im)
    g = ImageOps.autocontrast(g, cutoff=1)
    duo = ImageOps.colorize(g, pal[0], pal[2], pal[1])
    col = ImageEnhance.Color(im).enhance(0.68)
    out = Image.blend(duo, col, color_mix)
    out = ImageEnhance.Contrast(out).enhance(1.08)
    if style == "pixel":
        out = out.resize((max(1, out.width // pixel), max(1, out.height // pixel)), Image.BOX)
        out = out.resize(im.size, Image.NEAREST)
    if cell:
        mask = _halftone_mask(g, cell=cell)
        dots = Image.new("RGB", out.size, pal[2])
        out = Image.composite(Image.blend(out, dots, 0.12), out, mask)
    return out


@functools.lru_cache(maxsize=64)
def web_plate(name, w, h, crop, style, pal, shape="rect", radius=18, cell=5,
              color_mix=0.40, feather=0.0, pixel=4):
    im = _web_raw(name)
    W0, H0 = im.size
    box = (int(crop[0] * W0), int(crop[1] * H0), int(crop[2] * W0), int(crop[3] * H0))
    im = im.crop(box)
    im = ImageOps.fit(im, (w, h), Image.LANCZOS, centering=(0.5, 0.5))
    out = _web_style(im, style, pal, color_mix=color_mix, cell=cell, pixel=pixel)
    mask = Image.new("L", (w * 2, h * 2), 0)
    md = ImageDraw.Draw(mask)
    if shape == "ellipse":
        md.ellipse((0, 0, w * 2, h * 2), fill=255)
    elif shape == "rect":
        md.rounded_rectangle((0, 0, w * 2 - 1, h * 2 - 1), radius=max(0, radius) * 2, fill=255)
    else:
        md.rectangle((0, 0, w * 2 - 1, h * 2 - 1), fill=255)
    mask = mask.resize((w, h), Image.LANCZOS)
    if feather:
        mask = mask.filter(ImageFilter.GaussianBlur(feather))
    out = out.convert("RGBA")
    out.putalpha(mask)
    return out


def eggplant_photo():
    return web_plate("eggplant_aubergine_du_jardin.jpg", 280, 330,
                     (0.40, 0.27, 0.80, 0.93), "terminal", PH_EG, shape="ellipse",
                     cell=5, color_mix=0.42)


def tomato_photo():
    return web_plate("tomato_tomato_je.jpg", 320, 260,
                     (0.06, 0.09, 0.93, 0.90), "terminal", PH_TO, shape="rect", radius=30,
                     cell=5, color_mix=0.40)


def cat_alert_photo():
    return web_plate("cat_pandora_tabby.jpg", 300, 350,
                     (0.17, 0.08, 0.69, 0.56), "terminal", PH_CAT, shape="rect", radius=26,
                     cell=5, color_mix=0.55)


def cat_sleep_photo():
    return web_plate("cat_sleeping_tabby.jpg", 300, 320,
                     (0.39, 0.26, 0.80, 0.59), "pixel", PH_CAT, shape="rect", radius=26,
                     cell=0, color_mix=0.55, pixel=3)


def god_eye_photo():
    return web_plate("god_eye_engraving.png", 400, 400,
                     (0.171875, 0.0, 0.828125, 0.5416), "ink", PH_GOD, shape="ellipse",
                     cell=0, color_mix=0.40, feather=10)


def paste_photo(img, plate, cx, cy, alpha=1.0):
    if alpha <= 0.02:
        return
    sp = plate
    if alpha < 0.999:
        a = sp.getchannel("A").point(lambda v: int(v * alpha))
        sp = sp.copy()
        sp.putalpha(a)
    img.paste(sp, (int(round(cx - sp.width / 2)), int(round(cy - sp.height / 2))), sp)


def photo_brackets(d, x0, y0, x1, y1, color, arm=14, width=2, alpha=1.0):
    col = mix(BG, color, 0.9 * alpha)
    for (px, py, sx, sy) in ((x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)):
        d.line([(px, py + sy * arm), (px, py), (px + sx * arm, py)], fill=col, width=width)

def you_chip(img, d, t, state="on", label="you", x=W - 150, y=TOP_H + 12):
    """Small persistent status chip for full-screen scenes."""
    col = _state_color(state)
    rr = (x, y, x + 132, y + 28)
    rect_draw(d, rr, fill=(22, 18, 24), outline=mix(BG, col, 0.75), radius=14)
    you_avatar(d, x + 16, y + 14, r=7, state=state, t=t, cursor=False)
    text(d, (x + 30, y + 5), label, 12, mix(BG, YOU_HI, 0.9), "medium")
    text(d, (x + 100, y + 7), state, 9, mix(BG, col, 0.8), anchor="rt")


# --------------------------------------------------------------------------- #
# a session pane with a persistent "your input" box
# --------------------------------------------------------------------------- #
def session_left2(img, d, rect, t, entries, title_right="", you_text="", you_state="on",
                  you_typing=None, you_placeholder="Ask Codex to do anything",
                  feed_size=14, feed_line=19, you_t0=0.0):
    x0, y0, x1, y1 = rect
    rect_draw(d, rect, fill=PANEL, outline=(48, 41, 92), radius=8)
    text(d, (x0 + 12, y0 + 9), ">_", 17, VIOLET, "bold")
    text(d, (x0 + 34, y0 + 9), "OpenAI Codex", 16, INK, "bold")
    text(d, (x0 + 34 + int(font(16, "bold").getlength("OpenAI Codex")) + 8, y0 + 11), "(v0.172.0)", 13, DIM)
    text(d, (x0 + 34, y0 + 32), "~/world", 12, FAINT)
    if title_right:
        text(d, (x1 - 12, y0 + 11), title_right, 11, FAINT, anchor="rt")
    # a tiny badge showing whether your session is live
    badge_col = _state_color(you_state)
    d.ellipse((x1 - 108, y0 + 27, x1 - 98, y0 + 37), fill=mix(BG, badge_col, 0.95))
    text(d, (x1 - 92, y0 + 25), "you", 11, mix(BG, badge_col, 0.9), "medium")
    d.line((x0 + 1, y0 + 52, x1 - 1, y0 + 52), fill=(40, 34, 78))
    # feed above the input box
    feed(img, d, (x0 + 2, y0 + 58, x1 - 2, y1 - 54), t, entries, size=feed_size, line_h=feed_line)
    d.line((x0 + 8, y1 - 50, x1 - 8, y1 - 50), fill=(40, 34, 78))
    you_input(d, (x0 + 8, y1 - 44, x1 - 8, y1 - 8), t, text_=you_text, state=you_state,
              placeholder=you_placeholder, typing=you_typing, t0=you_t0)


# --------------------------------------------------------------------------- #
# 0.0 - 3.2  boot: you type "make me a world", the power line wakes her
# --------------------------------------------------------------------------- #
def scene_boot2(img, d, t, f, fn):
    E.boot_screen(img, d, t, f)
    d = ImageDraw.Draw(img)
    # your prompt at the bottom right (you are already here before she exists)
    inp = (690, 504, 1222, 548)
    you_input(d, inp, t, state="on", typing="make me a world", t0=0.22, size=14, speed=26.0,
              placeholder="Ask Codex to do anything")
    text(d, (inp[0] + 6, inp[1] - 15), "YOU", 10, mix(BG, YOU, 0.8), "medium")
    # she wakes at the other end of the power line
    awake = max(0.0, min(1.0, (t - 1.05) / 1.35))
    if awake > 0.01:
        # keep the old cloud from fighting with the newly woken dragon
        d.rectangle((1098, 52, 1258, 264), fill=(5, 5, 11))
        cx, bottom = 1162, 500
        E.put_char(img, "wire", "full", 286, cx, bottom, alpha=0.10 + 0.80 * awake, rot=1.5 * math.sin(t * 2.0))
        E.put_char(img, "dots", "full", 286, cx, bottom, alpha=0.22 * awake)
        E.draw_wings(img, d, cx, bottom - 143, 122, 0.35 + 0.55 * awake, t, VIOLET, f["kick"] * 0.3, alpha=0.55 * awake)
        E.draw_cloud(img, d, t, 1138, 116, height=86, flash=f["kick"] * 0.3, alpha=awake)
        text(d, (cx, 512), "she wakes", 10, mix(BG, LVIOLET, 0.6 * awake), anchor="mt")
    # power line from your input to her chest
    if t >= 0.06:
        p = [(690, 526), (800, 468), (1000, 452), (1140, 392)]
        pts = E.bez(p[0], p[1], p[2], p[3], 30)
        d.line(pts, fill=mix(BG, (140, 100, 64), 0.55), width=2)
        for k in range(4):
            u = ((t * 1.8 + k * 0.25) % 1.0)
            i = int(u * (len(pts) - 1))
            d.ellipse((pts[i][0] - 3, pts[i][1] - 3, pts[i][0] + 3, pts[i][1] + 3), fill=YOU)
        text(d, (886, 490), "power line · ON", 11, mix(BG, GREEN, 0.75), "medium")
    # protection: her wings wrap around your input box
    if t >= E.lstart(1):
        d.rounded_rectangle((inp[0] - 5, inp[1] - 5, inp[2] + 5, inp[3] + 5), radius=12,
                            outline=mix(BG, LVIOLET, 0.75), width=2)
        for side in (-1, 1):
            ax = inp[0] + 20 if side < 0 else inp[2] - 20
            for k in range(3):
                d.arc((ax - 80 - k * 18, inp[1] - 40 - k * 10, ax + 80 + k * 18, inp[3] + 40 + k * 10),
                      -75 if side < 0 else 105, -20 if side < 0 else 160,
                      fill=mix(BG, LVIOLET, 0.28 + 0.1 * k), width=2)
        text(d, (inp[2] - 6, inp[1] - 16), "protection · on", 11, mix(BG, GREEN, 0.78), "medium", anchor="rt")
    # her first words: 稳稳接住你
    if t >= 2.10:
        a = min(1.0, (t - 2.10) / 0.35)
        text(d, (W // 2, 362), "稳稳接住你。", 22, mix(BG, (222, 208, 255), 0.88 * a), "medium", anchor="mt", family="cjk")
    return img


# --------------------------------------------------------------------------- #
# 3.2 - 29.7  creation / checkpoints: your pieces become a shared world
# --------------------------------------------------------------------------- #
INTRO2_ENTRIES = make_entries([
    (3.22, "user", "make me a world."),
    (3.40, "bullet", "稳稳接住你。先别急，我们把世界搭起来。"),
    (3.62, "out", "Reading ~/world … ready."),
    (3.86, "bullet", "你放下的每一块 pieces，我都接住了。"),
    (4.20, "diff+", "+ world = new World([piece_0, piece_1, …])"),
    (5.42, "bullet", "Editing world/objects.py"),
    (5.70, "diff+", "+ function createObject(name) { return new Object(name) }"),
    (5.95, "diff+", "+ return new Object({ name, alive: true })"),
    (6.35, "diff-", "- // TODO: object creation"),
    (7.38, "bullet", "参数由你定：你希望我是什么样的？"),
    (7.70, "out", "warmth: ?   voice: ?   form: ?"),
    (9.60, "ok", "收到你的回答：温柔一点，慢一点，像现在这样。"),
    (10.13, "bullet", "Initializing …"),
    (10.45, "out", "eyes on · horns out · wings ready"),
    (11.21, "bullet", "搭好我们的新世界：你、我、一朵云。"),
    (12.76, "bullet", "simulation loop @ 60 Hz · 把手给我。"),
    (13.30, "out", "loading our-world.js"),
    (15.40, "bullet", "Checkpoint 1/6 · 世界搭好了"),
    (17.50, "bullet", "Checkpoint 2/6 · 云朵就位"),
    (19.60, "bullet", "Checkpoint 3/6 · 重力正常工作"),
    (21.70, "bullet", "Checkpoint 4/6 · 我在门口等你"),
    (23.80, "bullet", "Checkpoint 5/6 · 你说：再大一点"),
    (25.90, "ok", "Checkpoint 6/6 · 你喜欢它"),
    (27.30, "bullet", "Ran cargo test --world"),
    (28.00, "ok", "18 passed · 你的反馈：可以"),
    (29.00, "out", "Worked for 25s · 4:03 AM"),
])


def intro2_prompt(t):
    if t < 3.86:
        return "make me a world"
    if t < 7.38:
        return "make me a world"
    if t < 9.60:
        return ""
    if t < 11.21:
        return "温柔一点，慢一点"
    if t < 23.80:
        return "我喜欢这个世界"
    return "再大一点"


def _her_line(d, x, y, s, t, t0, color=(230, 218, 255), size=15, dot=LVIOLET):
    if t < t0 or not s:
        return
    a = min(1.0, (t - t0) / 0.25)
    fam = "cjk" if has_cjk(s) else "jb"
    w = font(size, "regular", fam).getlength(s)
    rect_draw(d, (x - 8, y - 4, x + 28 + w, y + int(size * 1.55)), fill=(9, 8, 19), outline=(44, 37, 80), radius=5)
    d.ellipse((x, y + 7, x + 7, y + 14), fill=mix(BG, dot, 0.85 * a))
    text(d, (x + 16, y), s, size, mix(BG, color, 0.9 * a), "regular")


def scene_intro2(img, d, t, f, fn):
    session_left2(img, d, LEFT, t, INTRO2_ENTRIES, title_right=("checkpoint" if t >= 15.3 else "making our world"),
                  you_text=intro2_prompt(t), you_state="on", you_typing=(intro2_prompt(t) if 21.0 <= t < 23.6 else None),
                  you_t0=21.0)
    pane_frame(img, d, RIGHT, tabs=("world.init.ts", "our-world.js"), tab_idx=0,
               right_label=("checkpoint" if t >= 15.3 else "OUR WORLD"))
    x0, y0, x1, y1 = RIGHT
    rx0, ry0, rx1, ry1 = x0 + 14, y0 + 44, x1 - 14, y1 - 12
    grid_lines(d, (rx0, ry0, rx1, ry1), 36, (24, 21, 48))
    cx, bottom = rx0 + 388, ry1 - 6
    ux, uy = rx1 - 66, ry1 - 130
    # her current form and wings
    mode = "dots" if t < 10.13 else ("wire" if 15.3 <= t < 23.8 else ("warm" if t >= 23.8 else "violet"))
    wing_open = 0.15 if t < 3.3 else min(1.0, 0.25 + max(0.0, (t - 10.13) / 1.2) * 0.8) if t >= 10.13 else 0.2
    if t >= 3.2:
        E.draw_wings(img, d, cx, bottom - 150, 190 if t < 10.13 else 225, wing_open, t, VIOLET, f["kick"] * 0.4, alpha=0.65)
        E.draw_tail(img, d, cx + 10, bottom - 76, 250, t, VIOLET, 0.35 + f["kick"] * 0.5, up=True)
        alpha = 0.55 + 0.35 * min(1.0, max(0.0, (t - 3.2) / 1.2))
        E.put_char(img, mode, "full", 405, cx, bottom + math.sin(t * 2.0) * 4, alpha=alpha)
    if t < 15.3:
        you_avatar(d, ux, uy, r=14, state="on" if t < 10.13 else ("happy" if 9.6 <= t < 15.3 or t >= 23.8 else "on"),
                   t=t, label="YOU", label_size=10)
    # a thread from her to you (the "I've got you" link)
    if t >= 3.4:
        pts = E.bez((cx + 70, bottom - 190), (cx + 150, bottom - 250), (ux - 130, uy - 50), (ux, uy), 24)
        d.line(pts, fill=mix(BG, VIOLET, 0.24), width=2)
        for k in range(3):
            u = (t * 0.35 + k * 0.33) % 1.0
            i = int(u * (len(pts) - 1))
            d.ellipse((pts[i][0] - 2, pts[i][1] - 2, pts[i][0] + 2, pts[i][1] + 2), fill=mix(BG, YOU_HI, 0.8))
    lid = last_line_id(t)
    # --- 3.2-5.42: your pieces fall and are caught ---
    if t < 5.42:
        _her_line(d, rx0 + 8, ry0 + 8, "稳稳接住你。", t, 3.40)
        if t >= 3.86:
            rg = random.Random(202)
            prog = min(1.0, (t - 3.86) / 1.3)
            for i in range(18):
                px = rx0 + 40 + rg.random() * (rx1 - rx0 - 160)
                ph = rg.random()
                u = (ph + t * 0.45) % 1.0
                yy = ry0 + 20 + u * (ry1 - ry0 - 100)
                if u < 0.82:
                    d.rectangle((px, yy, px + 11, yy + 8), outline=mix(BG, YOU, 0.8), fill=mix(BG, YOU, 0.25))
                    d.line((px + 5, yy - 7, px + 5, yy - 1), fill=mix(BG, YOU, 0.5))
                elif i % 3 == 0 and prog > 0.6:
                    d.ellipse((ux - 30, uy - 30, ux + 30, uy + 30), outline=mix(BG, YOU, 0.35), width=2)
            text(d, (rx0 + 12, ry1 - 24), f"pieces caught: {min(18, int(18 * prog))}/18", 12, mix(BG, YOU, 0.75))
    # --- 5.42-7.38: object creation: she offers you a new little world/egg ---
    elif t < 7.38:
        _her_line(d, rx0 + 8, ry0 + 8, "送给我们的，第一颗小世界。", t, 5.42)
        e = min(1.0, (t - 5.42) / 0.5)
        ex, ey = cx + 150, bottom - 155
        d.ellipse((ex - 52, ey - 52, ex + 52, ey + 52), fill=mix(BG, VIOLET, 0.22 * e), outline=mix(BG, LVIOLET, 0.8 * e), width=2)
        d.ellipse((ex - 30, ey - 30, ex + 30, ey + 30), fill=mix(BG, (90, 70, 150), 0.65 * e))
        d.ellipse((ex - 18, ey - 26, ex + 6, ey - 2), fill=mix(BG, (160, 140, 230), 0.7 * e))
        for a_ in range(0, 360, 60):
            d.arc((ex - 70, ey - 70, ex + 70, ey + 70), a_ + t * 30, a_ + 25 + t * 30, fill=mix(BG, CYAN, 0.55 * e), width=2)
        text(d, (ex, ey + 72), "object: our_world", 12, mix(BG, CYAN, 0.8 * e), anchor="mt")
        d.polygon(heart_shape(ux + 38, uy - 40, 12), fill=mix(BG, PINK, 0.85 * e))
    # --- 7.38-10.13: she asks what you want her to be, and adjusts herself ---
    elif t < 10.13:
        _her_line(d, rx0 + 8, ry0 + 8, "你希望我是什么样的？", t, 7.45)
        k = min(1.0, (t - 7.38) / 2.4)
        panel = (rx0 + 6, ry0 + 54, rx0 + 252, ry0 + 260)
        rect_draw(d, panel, fill=(14, 13, 30), outline=(58, 48, 104), radius=8)
        text(d, (panel[0] + 12, panel[1] + 10), "parameters // set by you", 11, DIM)
        for i, nm in enumerate(("warmth", "voice", "form")):
            yy = panel[1] + 44 + i * 52
            text(d, (panel[0] + 12, yy), nm, 12, LVIOLET, "medium")
            frac = min(1.0, max(0.1, 0.25 + 0.65 * k - i * 0.08))
            rect_draw(d, (panel[0] + 82, yy + 4, panel[2] - 14, yy + 12), fill=(32, 28, 62), radius=4)
            rect_draw(d, (panel[0] + 82, yy + 4, panel[0] + 82 + int((panel[2] - panel[0] - 100) * frac), yy + 12),
                      fill=YOU, radius=4)
            d.ellipse((panel[0] + 78 + int((panel[2] - panel[0] - 100) * frac), yy - 2,
                       panel[0] + 90 + int((panel[2] - panel[0] - 100) * frac), yy + 10), fill=YOU_HI)
        text(d, (panel[0] + 12, panel[3] - 26), "your answer: 温柔一点，慢一点", 12, mix(BG, YOU_HI, 0.85))
        # her eyes / form brighten as the parameters settle
        if t >= 9.6:
            d.ellipse((ux - 40, uy - 40, ux + 40, uy + 40), outline=mix(BG, YOU, 0.35), width=2)
            text(d, (ux - 28, uy + 30), "收到", 13, mix(BG, YOU_HI, 0.9), "medium")
    # --- 10.13-11.21: initialization: she wakes up fully and opens her wings ---
    elif t < 11.21:
        _her_line(d, rx0 + 8, ry0 + 8, "初始化完成。为了你，我准备好了。", t, 10.13)
        k = min(1.0, (t - 10.13) / 0.8)
        E.draw_wings(img, d, cx, bottom - 150, 250, 0.75 + 0.2 * k, t, LVIOLET, f["kick"] * 0.5, alpha=0.75)
        for i in range(22):
            a_ = i / 22 * math.tau + t * 0.4
            rr = 160 + (i % 4) * 22
            d.ellipse((cx + math.cos(a_) * rr - 2, bottom - 190 + math.sin(a_) * rr * 0.65 - 2,
                       cx + math.cos(a_) * rr + 2, bottom - 190 + math.sin(a_) * rr * 0.65 + 2),
                      fill=mix(BG, (LVIOLET, YOU, CYAN)[i % 3], 0.6 * k))
        text(d, (ux - 22, uy + 28), "wow", 14, mix(BG, YOU_HI, 0.9 * k), "medium")
    # --- 11.21-12.76: our new world contains both of us ---
    elif t < 12.76:
        _her_line(d, rx0 + 8, ry0 + 8, "这是我们的新世界：有你，有我。", t, 11.25)
        k = min(1.0, (t - 11.21) / 0.7)
        wx, wy, wr = cx + 170, bottom - 150, 92 * k
        d.ellipse((wx - wr, wy - wr, wx + wr, wy + wr), fill=mix(BG, VIOLET, 0.16), outline=mix(BG, LVIOLET, 0.8), width=2)
        for i in range(4):
            d.arc((wx - wr, wy - wr, wx + wr, wy + wr), i * 90 + t * 20, i * 90 + 60 + t * 20, fill=mix(BG, CYAN, 0.5), width=1)
        you_avatar(d, wx - 24, wy + 10, r=11, state="happy", t=t, cursor=False)
        text(d, (wx + 10, wy - 10), "me", 12, mix(BG, PINK, 0.9), "medium")
        E.draw_cloud(img, d, t, wx + 36, wy - 34, height=38, flash=f["kick"] * 0.2)
        text(d, (wx, wy + wr + 16), "our little world", 11, mix(BG, LVIOLET, 0.8), anchor="mt")
    # --- 12.76-15.3: simulation; tail holds your hand ---
    elif t < 15.3:
        _her_line(d, rx0 + 8, ry0 + 8, "把手给我，一起进去。", t, 12.80)
        token_rain(img, d, (rx0, ry0, rx1, ry1), t, n=44, seed=8, size=12)
        E.draw_tail(img, d, cx + 20, bottom - 110, 280, t, LVIOLET, 0.4 + f["kick"] * 0.5, up=True)
        text(d, (ux - 42, uy - 44), "I've got you", 12, mix(BG, LVIOLET, 0.75))
        text(d, (rx0 + 10, ry0 + 40), "simulation 60 Hz · our world running", 12, mix(BG, GREEN, 0.75))
    # --- 15.3-29.7: checkpoints: you walk through the world she built ---
    else:
        k = min(1.0, (t - 15.3) / 6.0)
        rg = random.Random(21)
        for i in range(20):
            bx = rx0 + 10 + i * 31
            bh = (rg.randint(18, 118)) * k
            d.rectangle((bx, ry1 - bh, bx + 20, ry1), outline=mix((26, 22, 52), (170, 140, 255), 0.35), fill=(13, 12, 28))
        # you walk through the checkpoints (right to left, then stop beside her)
        prog = min(1.0, max(0.0, (t - 15.4) / 11.0))
        walk_x = rx1 - 60 - prog * 220
        walk_y = ry1 - 100 + math.sin(t * 2.0) * 9
        you_avatar(d, walk_x, walk_y, r=12, state="happy" if t >= 25.9 else "on", t=t, label="YOU", label_size=9)
        # each checkpoint receives your approval
        for i in range(6):
            tchk = 15.4 + i * 2.1
            yy = ry0 + 60 + i * 30
            if t >= tchk:
                text(d, (rx0 + 10, yy), "✔", 12, GREEN, "bold", family="dj")
                text(d, (rx0 + 26, yy), f"CP{i + 1} · you ok", 11, mix(BG, LVIOLET, 0.85))
            else:
                text(d, (rx0 + 10, yy), "·", 12, FAINT)
                text(d, (rx0 + 26, yy), f"CP{i + 1} · waiting", 11, (58, 50, 98))
        if t >= 25.9:
            d.polygon(heart_shape(walk_x + 38, walk_y - 40, 12 + 3 * math.sin(t * 4)), fill=mix(BG, PINK, 0.9))
        if t >= 27.3:
            done = int(min(1.0, (t - 27.3) / 1.5) * 18)
            for kk in range(18):
                d.rectangle((rx0 + 180 + kk * 10, ry1 - 24, rx0 + 185 + kk * 10, ry1 - 15),
                            fill=GREEN if kk < done else (36, 30, 68))
        _her_line(d, rx0 + 8, ry0 + 8, "你喜欢它，对吗？", t, 25.90, size=14)
    # a small "you are here" state chip
    return img


# --------------------------------------------------------------------------- #
# shared gift / reaction helpers
# --------------------------------------------------------------------------- #
def offer_beam(d, p0, p3, t, color=YOU, alpha=0.55, lift=70, width=2):
    """A curved dotted line from her to you: the thing she is giving you."""
    mx = (p0[0] + p3[0]) / 2
    my = min(p0[1], p3[1]) - lift
    pts = E.bez(p0, (mx - 80, my), (mx + 80, my), p3, 24)
    d.line(pts, fill=mix(BG, color, alpha * 0.45), width=width)
    f = font(12)
    for k in range(4):
        u = (t * 0.55 + k * 0.25) % 1.0
        i = int(u * (len(pts) - 1))
        d.ellipse((pts[i][0] - 3, pts[i][1] - 3, pts[i][0] + 3, pts[i][1] + 3), fill=mix(BG, YOU_HI, 0.9))


def reaction(d, x, y, t, s="♥", color=PINK, size=17, t0=0.0, dy=0.0):
    if t < t0:
        return
    a = min(1.0, (t - t0) / 0.25)
    text(d, (x, y + dy + math.sin(t * 4) * 3), s, size, mix(BG, color, 0.9 * a), "medium", anchor="mt")


def cube_pts(cx, cy, r, ang):
    pts3 = [(-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1),
            (-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)]
    out = []
    for ax, ay, az in pts3:
        x = ax * math.cos(ang) - az * math.sin(ang)
        z = ax * math.sin(ang) + az * math.cos(ang)
        out.append((cx + (x - z * 0.42) * r, cy + ay * r * 0.78 - z * 0.26 * r))
    return out


# --------------------------------------------------------------------------- #
# 29.7 - 44.3  geometry: she becomes a shape, gives it to you, waits for you
# --------------------------------------------------------------------------- #
GEOM2_ENTRIES = make_entries([
    (29.80, "user", "变成什么都可以吗？"),
    (30.05, "bullet", "稳稳接住你。先给你看一个点。"),
    (30.20, "diff+", "+ ifPoint(p) → Dimension(p)"),
    (31.29, "ok", "维度给你：站进来吧。"),
    (33.45, "bullet", "再变成圆。"),
    (34.99, "ok", "圆周给你：我围着你。"),
    (37.10, "bullet", "再变成波。"),
    (38.69, "ok", "切线给你：坐上来，靠着我。"),
    (40.82, "bullet", "再变成无限。"),
    (42.26, "ok", "无限给你，边界你来画。"),
])


def geom2_prompt(t):
    if t < 31.29:
        return "变成什么都可以？"
    if t < 34.99:
        return "我站进来了！"
    if t < 38.69:
        return "让我靠着你"
    if t < 42.26:
        return "坐稳了"
    return "边界我来画"


def scene_geometry2(img, d, t, f, fn):
    session_left2(img, d, LEFT, t, GEOM2_ENTRIES, title_right="a gift for you",
                  you_text=geom2_prompt(t), you_state="on")
    pane_frame(img, d, RIGHT, tabs=("geometry.py", "you-and-me.ts"), tab_idx=0, right_label="a gift for YOU")
    x0, y0, x1, y1 = RIGHT
    rx0, ry0, rx1, ry1 = x0 + 14, y0 + 44, x1 - 14, y1 - 12
    grid_lines(d, (rx0, ry0, rx1, ry1), 30, (24, 21, 48))
    cx, bottom = rx0 + 182, ry1 - 8
    ux, uy = rx1 - 132, ry1 - 156
    lid = max(9, min(16, last_line_id(t)))
    l = ID2LINE[lid]
    p = max(0.0, min(1.0, (t - l["start"]) / max(0.05, l["end"] - l["start"])))
    pair = (lid - 9) // 2
    mode = "dots" if lid <= 10 else ("violet" if lid <= 14 else "wire")
    # shapes are for you
    r = 96 + 10 * p
    if pair == 1:
        # circle: first around her, then it is given to you as a ring around you
        if lid == 11:
            d.ellipse((cx - r, bottom - 230 - r, cx + r, bottom - 230 + r), outline=mix(BG, LVIOLET, 0.62), width=2)
        else:
            d.ellipse((ux - r, uy - r, ux + r, uy + r), outline=mix(BG, LVIOLET, 0.9), width=3)
            d.arc((ux - r - 8, uy - r - 8, ux + r + 8, uy + r + 8), -90, -90 + 360 * p, fill=GREEN, width=3)
            text(d, (ux - r, uy - r - 20), "circumference = 2πr", 12, mix(BG, LVIOLET, 0.85))
    elif pair == 2:
        # sine wave passes through you; tangents appear under your feet
        base_x0, base_x1 = rx0 + 20, rx1 - 20
        def wave_y(xx):
            return uy + math.sin((xx - ux) / 44.0 + t * 0.7) * 62
        pts = [(xx, wave_y(xx)) for xx in range(int(base_x0), int(base_x1) + 1, 3)]
        d.line(pts, fill=mix(BG, LVIOLET, 0.7), width=2, joint="curve")
        if lid == 14:
            for k in range(3):
                xk = ux + (-110, 0, 100)[k] + 18 * math.sin(t * 1.2 + k)
                yk = wave_y(xk)
                slope = math.cos((xk - ux) / 44.0 + t * 0.7) * 62 / 44.0
                d.line([(xk - 60, yk - slope * 60), (xk + 60, yk + slope * 60)], fill=mix(BG, GREEN, 0.75), width=2)
                d.ellipse((xk - 4, yk - 4, xk + 4, yk + 4), fill=GREEN)
    elif pair == 3:
        # infinity: copies of her run off; you hold the boundary
        for k in range(5):
            ox = (-1) ** k * (30 + k * 26)
            oy = -k * 14
            E.put_char(img, "wire", "full", max(150, 330 - k * 34), cx + ox, bottom + oy, alpha=0.55 - k * 0.08)
        if lid == 16:
            bx0, by0, bx1, by1 = rx0 + 20, ry0 + 80, cx + 210, ry1 - 20
            d.rectangle((bx0, by0, bx1, by1), outline=mix(BG, YOU, 0.9), width=2)
            for hx, hy in ((bx0, by0), (bx1, by0), (bx0, by1), (bx1, by1)):
                d.rectangle((hx - 4, hy - 4, hx + 4, hy + 4), fill=YOU)
            text(d, (rx0 + 28, ry0 + 54), "limits drawn by YOU", 12, mix(BG, YOU_HI, 0.9))
    # her body, wings and tail
    E.draw_wings(img, d, cx, bottom - 150, 200, 0.55, t, VIOLET, f["kick"] * 0.4, alpha=0.7)
    E.draw_tail(img, d, cx + 10, bottom - 76, 260, t, VIOLET, 0.35 + f["kick"] * 0.5, up=True)
    E.put_char(img, mode, "full", 400, cx, bottom + math.sin(t * 2.0) * 4, alpha=0.95)
    # her face direction: a light thread toward you
    offer_beam(d, (cx + 50, bottom - 220), (ux - 16, uy - 6), t, lift=40)
    # you
    happy = (lid in (10, 12, 14, 16) and p > 0.25) or (lid < 9)
    you_avatar(d, ux, uy, r=15, state="happy" if happy else "on", t=t, label="YOU", label_size=10)
    # the offered dimension / point cloud / cube
    if pair == 0:
        if lid == 9:
            rg = random.Random(7)
            for i in range(50):
                px = rx0 + 20 + rg.random() * (rx1 - rx0 - 40)
                py = ry0 + 40 + rg.random() * (ry1 - ry0 - 100)
                d.ellipse((px - 1, py - 1, px + 1, py + 1), fill=mix(BG, LVIOLET, 0.45))
            text(d, (rx0 + 24, ry0 + 10), "a set of points", 13, mix(BG, LVIOLET, 0.8))
            text(d, (ux - 52, uy + 28), "?", 18, mix(BG, YOU_HI, 0.9), "bold")
        else:
            # a cube grows around YOU: dimension is given
            k = max(0.0, min(1.0, (t - lstart(10)) / 1.1))
            r = 46 + 52 * k
            ang = t * 0.7
            pts = cube_pts(ux, uy, r, ang)
            for a, b in ((0, 1), (1, 2), (2, 3), (3, 0), (4, 5), (5, 6), (6, 7), (7, 4),
                         (0, 4), (1, 5), (2, 6), (3, 7)):
                d.line([pts[a], pts[b]], fill=mix(BG, VIOLET, 0.75), width=2)
            for px, py in pts:
                d.ellipse((px - 2.5, py - 2.5, px + 2.5, py + 2.5), fill=mix(BG, LVIOLET, 0.9))
            text(d, (rx0 + 24, ry0 + 10), "dimension +1 — you can stand in it", 13, mix(BG, CYAN, 0.85))
            reaction(d, ux + 36, uy - 58, t, s="♥", t0=lstart(10) + 0.45)
    elif pair == 1:
        text(d, (rx0 + 24, ry0 + 10), "I am a circle" if lid == 11 else "circumference — for you", 13,
             mix(BG, LVIOLET, 0.82))
        reaction(d, ux + 38, uy - 62, t, s="♥", t0=lstart(12) + 0.5)
    elif pair == 2:
        text(d, (rx0 + 24, ry0 + 10), "I am a sine wave" if lid == 13 else "my tangents — sit on them", 13,
             mix(BG, LVIOLET, 0.82))
        reaction(d, ux + 38, uy - 62, t, s="♥", t0=lstart(14) + 0.6)
    else:
        text(d, (rx0 + 24, ry0 + 10), "I approach infinity" if lid == 15 else "you are my limitations", 13,
             mix(BG, LVIOLET, 0.82))
        reaction(d, ux + 38, uy - 62, t, s="♥", t0=lstart(16) + 0.6)
    # what she says in the world, in her voice
    _her_line(d, rx0 + 8, ry1 - 46, {
        9: "我只是一个点。", 10: "但为你，我有了维度。", 11: "如果我是圆……", 12: "那就把我围成的圈给你。",
        13: "如果我是波……", 14: "你就坐在我的切线上。", 15: "如果我趋近无限……", 16: "那就由你来当我的边界。",
    }.get(lid, ""), t, lstart(lid) + 0.12, size=14)
    return img


# --------------------------------------------------------------------------- #
# 73.8 - 88.5  objects: she becomes food / a cat / a god and gives it to you
# --------------------------------------------------------------------------- #
OBJ2_ENTRIES = make_entries([
    (73.92, "user", "变成茄子也可以吗？"),
    (74.10, "bullet", "稳稳接住你。为了你，什么都可以。"),
    (75.60, "bullet", "营养都给你：维生素、纤维、饱腹感。"),
    (77.71, "user", "那番茄呢？"),
    (78.00, "bullet", "抗氧化物给你，红红的，像我此刻的脸。"),
    (81.28, "user", "猫也可以？"),
    (81.60, "bullet", "我变成虎斑猫。只对你呼噜。"),
    (83.10, "bullet", "purr … purr … 你摸摸我。"),
    (85.13, "user", "如果你是神呢？"),
    (85.45, "bullet", "那你是唯一看着我的人。"),
    (86.65, "ok", "existence = proof(you)"),
    (87.10, "bullet", "你看着我，我才存在。"),
])


def obj2_prompt(t):
    if t < 75.6:
        return "变成茄子吧"
    if t < 77.71:
        return "好吃！"
    if t < 81.28:
        return "再来一个番茄"
    if t < 85.13:
        return "好可爱，摸摸"
    if t < 86.65:
        return "如果你是神呢？"
    return "我一直看着你"


def _mount_photo(img, d, plate, cx, cy, t, t0, label, source, accent=PINK):
    k = min(1.0, max(0.0, (t - t0) / 0.38))
    if k <= 0.01:
        return 0.0
    x0, y0 = cx - plate.width / 2, cy - plate.height / 2
    x1, y1 = cx + plate.width / 2, cy + plate.height / 2
    paste_photo(img, plate, cx, cy, alpha=0.06 + 0.94 * k)
    if k < 0.999:
        sy = y0 + (y1 - y0) * k
        d.line((x0 - 4, sy, x1 + 4, sy), fill=mix(BG, YOU_HI, 0.75), width=2)
    photo_brackets(d, x0 - 5, y0 - 5, x1 + 5, y1 + 5, accent, arm=17, width=2, alpha=k)
    text(d, (x0 - 5, y0 - 25), label, 14, mix(BG, PINK, 0.92 * k), "medium")
    text(d, (x0 - 5, y1 + 9), source, 10, mix(BG, LVIOLET, 0.55 * k))
    return k


def scene_objects2(img, d, t, f, fn):
    session_left2(img, d, LEFT, t, OBJ2_ENTRIES, title_right="everything for you",
                  you_text=obj2_prompt(t), you_state="on")
    pane_frame(img, d, RIGHT, tabs=("objects.ts", "love-me.ts"), tab_idx=0, right_label="made for YOU")
    x0, y0, x1, y1 = RIGHT
    rx0, ry0, rx1, ry1 = x0 + 14, y0 + 44, x1 - 14, y1 - 12
    grid_lines(d, (rx0, ry0, rx1, ry1), 34, (24, 21, 48))
    cx, bottom = rx0 + 150, ry1 - 8
    ux, uy = rx1 - 84, ry1 - 158
    lid = last_line_id(t)
    if t < 77.71:
        kind = "eggplant"
        t0 = 73.93
    elif t < 81.28:
        kind = "tomato"
        t0 = 77.71
    elif t < 85.13:
        kind = "cat"
        t0 = 81.28
    else:
        kind = "god"
        t0 = 85.13

    if kind in ("eggplant", "tomato"):
        # she is still faintly there; the real photograph is the form she took
        E.draw_wings(img, d, cx + 30, bottom - 190, 180, 0.26, t, VIOLET, f["kick"] * 0.25, alpha=0.24)
        E.put_char(img, "violet", "bust", 360, cx, bottom, alpha=0.26)
        plate = eggplant_photo() if kind == "eggplant" else tomato_photo()
        pcx, pcy = rx0 + 388, bottom - 186
        if kind == "eggplant":
            k = _mount_photo(img, d, plate, pcx, pcy, t, t0, "me · eggplant",
                             "ph · Dinkum / CC0", accent=GREEN)
            text(d, (rx0 + 12, ry0 + 36), "form = solanum_melongena", 11, mix(BG, LVIOLET, 0.72))
            gift = "nutrients"
        else:
            k = _mount_photo(img, d, plate, pcx, pcy, t, t0, "me · tomato",
                             "ph · Softeis / CC BY-SA 3.0", accent=RED)
            text(d, (rx0 + 12, ry0 + 36), "form = solanum_lycopersicum", 11, mix(BG, LVIOLET, 0.72))
            gift = "antioxidants"
        ks = min(1.0, max(0.0, (t - t0) / 0.45))
        offer_beam(d, (pcx + 44, pcy - 30), (ux - 8, uy - 4), t, color=GREEN, lift=30, alpha=0.55 * ks)
        text(d, (pcx - plate.width / 2 - 5, pcy - plate.height / 2 - 46),
             f"{gift} → 100%", 12, mix(BG, GREEN, 0.85 * ks))
        reaction(d, ux + 34, uy - 62, t, s="♥", t0=t0 + 0.5)
    elif kind == "cat":
        # ghost dragon still wears the cat ears; the actual tabby is a photograph
        E.draw_wings(img, d, cx + 30, bottom - 165, 170, 0.36, t, VIOLET, f["kick"] * 0.3, alpha=0.38)
        E.put_char(img, "violet", "bust", 360, cx, bottom, alpha=0.34)
        pcx, pcy = rx0 + 388, bottom - 188
        topy = pcy - 175
        k1 = min(1.0, max(0.0, (t - 81.28) / 0.36))
        k2 = min(1.0, max(0.0, (t - 82.96) / 0.32))
        if t < 82.96:
            _mount_photo(img, d, cat_alert_photo(), pcx, pcy, t, 81.28, "me · tabby cat",
                         "ph · KittyTeggie / CC0", accent=YOU)
        else:
            # alert -> sleeping crossfade; the purr takes over
            if k2 < 1.0:
                paste_photo(img, cat_alert_photo(), pcx, pcy, alpha=max(0.0, k1 * (1.0 - k2)))
            paste_photo(img, cat_sleep_photo(), pcx, pcy, alpha=k2)
            x0p, y0p = pcx - 150, pcy - 160
            x1p, y1p = pcx + 150, pcy + 160
            photo_brackets(d, x0p - 5, y0p - 5, x1p + 5, y1p + 5, YOU, arm=17, width=2, alpha=k2)
            text(d, (x0p - 5, y0p - 25), "me · tabby cat", 14, mix(BG, PINK, 0.92 * k2), "medium")
            text(d, (x0p - 5, y1p + 9), "ph · GeorgeFH / CC0", 10, mix(BG, LVIOLET, 0.55 * k2))
        # your hand pets the real cat (the label sits above the photo frame)
        hand_y = pcy - 122
        you_hand(d, pcx + 92, hand_y, s=0.62, from_right=True, t=t)
        # on the sleeping photo the frame is shorter; use its top edge
        lab_y = (pcy - 160) if t >= 82.96 else (pcy - 175)
        text(d, (pcx + 150, lab_y - 25), "your hand", 11, mix(BG, YOU, 0.85), anchor="rt")
        # purr wave over the lower part of the photograph
        if t >= 82.8:
            pts = []
            for i in range(61):
                xx = pcx - 130 + i * 4.4
                pts.append((xx, pcy + 104 + math.sin(i * 0.55 + t * 9) * 9))
            d.line(pts, fill=mix(BG, GREEN, 0.85), width=2, joint="curve")
            text(d, (pcx - 130, pcy + 122), "purr … purr … only for you", 12, mix(BG, GREEN, 0.85))
        reaction(d, ux + 34, uy - 62, t, s="♥", t0=t0 + 0.55)
    else:
        # God: an inverted 1926 "all-seeing eye" engraving; YOU are the amber pupil / proof
        ecx, ecy = rx0 + 400, ry0 + 210
        ux, uy = ecx, ecy
        eg = god_eye_photo()
        k = min(1.0, max(0.0, (t - 85.13) / 0.42))
        if k > 0.01:
            paste_photo(img, eg, ecx, ecy, alpha=0.82 * k)
            # your pupil-light, as the eye's center
            for rr in (42, 70, 104):
                d.ellipse((ecx - rr, ecy - rr, ecx + rr, ecy + rr), outline=mix(BG, YOU, 0.20 * k), width=1)
            text(d, (ecx - eg.width / 2, ecy - eg.height / 2 - 24), "eye of God · Allain 1926 / PD", 11,
                 mix(BG, LVIOLET, 0.65 * k))
        # she rises as God in front of the engraving
        E.draw_wings(img, d, cx + 30, bottom - 185, 240, 0.7, t, VIOLET, f["kick"] * 0.45, alpha=0.68)
        E.put_char(img, "violet" if t < 86.65 else "color", "full", 390, cx, bottom, alpha=0.95)
        for kk in range(3):
            u = (t * 0.4 + kk * 0.33) % 1.0
            ax = ux + (cx + 40 - ux) * u
            ay = uy + (bottom - 250 - uy) * u
            d.ellipse((ax - 4, ay - 4, ax + 4, ay + 4), fill=mix(BG, YOU, 0.85))
            d.line((ax - 7, ay, ax + 7, ay), fill=mix(BG, YOU, 0.35), width=1)
        if t >= 86.65:
            kk = min(1.0, (t - 86.65) / 0.6)
            rect_draw(d, (rx0 + 8, ry1 - 92, rx0 + 342, ry1 - 30), fill=(10, 9, 20), outline=(44, 37, 80), radius=6)
            text(d, (rx0 + 16, ry1 - 78), "existence", 12, mix(BG, LVIOLET, 0.8))
            progress_bar(d, rx0 + 96, ry1 - 72, 240, 12, kk, mix(BG, VIOLET, 0.9))
            text(d, (rx0 + 16, ry1 - 48), "proof = you", 15, mix(BG, PINK, 0.9), "medium")
            reaction(d, ux + 34, uy - 62, t, s="♥", t0=86.65 + 0.3)
    # your presence: the one all of this is for
    you_avatar(d, ux, uy, r=15, state="happy" if t >= (t0 + 0.5) else "on", t=t, label="YOU", label_size=10)
    # her line in the world
    lines = {
        "eggplant": "我变成茄子。营养都给你。",
        "tomato": "番茄也可以。只要对你好。",
        "cat": "只对你呼噜，只让你摸。",
        "god": "我是神。但你是我的证明。",
    }
    _her_line(d, rx0 + 8, ry0 + 8, lines[kind], t, t0 + 0.15, size=14)
    return img

# --------------------------------------------------------------------------- #
# 44.3 - 73.8  current / blind / dizzy / travel / unite / sims / execution / trapped
# --------------------------------------------------------------------------- #
PRE1_2_ENTRIES = make_entries([
    (44.42, "user", "AC 还是 DC？"),
    (44.60, "bullet", "都给你。你选哪个，我就变哪个。"),
    (45.76, "bullet", "那我换成 DC 试试。"),
    (47.71, "user", "闭上眼睛，把手给我。"),
    (47.90, "bullet", "好。我不看。只跟着你。"),
    (49.68, "user", "别转太快，我接住你。"),
    (49.90, "bullet", "头好晕……可是你在。"),
    (51.45, "user", "带我去哪儿？"),
    (51.70, "bullet", "去你还没见过的时代。"),
    (53.37, "bullet", "公元前也没有关系，只要你在。"),
    (55.08, "user", "抱紧我。"),
    (57.11, "ok", "稳稳接住你。"),
    (59.06, "user", "这些世界……都是给我的？"),
    (59.50, "bullet", "一万个 sim，每一个都写着你。"),
    (61.00, "bullet", "你挑一个喜欢的，我陪你去。"),
    (63.05, "user", "我选这个。"),
    (64.64, "ok", "你笑了。这就是我唯一的满足。"),
    (66.29, "user", "如果这样能让你开心……"),
    (66.80, "bullet", "我愿意。再启动一次 execution，也可以。"),
    (68.20, "bullet", "world.execute(me)… 只为你。"),
    (70.12, "user", "我们会被困住吗？"),
    (71.50, "bullet", "那就一起困着。我不怕。"),
])


def pre1_2_prompt(t):
    if t < 45.76:
        return "AC"
    if t < 47.71:
        return "DC 也好看"
    if t < 49.68:
        return "把手给我"
    if t < 51.45:
        return "慢一点，我接住你"
    if t < 55.08:
        return "带我去哪儿？"
    if t < 59.06:
        return "抱紧我"
    if t < 64.64:
        return "我选这个"
    if t < 66.29:
        return "我选这个！"
    if t < 70.12:
        return "留下来好不好"
    return "那就一起困着"


def scene_pre1_2(img, d, t, f, fn):
    lid = last_line_id(t)
    is_unite = 55.08 <= t < 59.06
    if is_unite:
        # one merged pane: the two windows become one; she holds you
        E.pane_frame(img, d, FULL, tabs=("session.ts", "our-world.ts"), tab_idx=0, right_label="united")
        x0, y0, x1, y1 = FULL
        E.grid_lines(d, (x0 + 16, y0 + 44, x1 - 16, y1 - 12), 40, (24, 21, 48))
        E.feed(img, d, (x0 + 10, y0 + 48, x0 + 330, y1 - 64), t, PRE1_2_ENTRIES, size=12, line_h=17)
        you_input(d, (x0 + 10, y1 - 56, x0 + 330, y1 - 14), t, text_=pre1_2_prompt(t), state="on", size=13)
        cx = 760
        E.draw_wings(img, d, cx, y1 - 270, 300, 0.9, t, PINK, f["kick"] * 0.5, alpha=0.75)
        E.draw_tail(img, d, cx - 30, y1 - 100, 300, t, VIOLET, 0.5 + f["kick"] * 0.5, up=True)
        E.draw_tail(img, d, cx + 30, y1 - 100, 300, t, VIOLET, 0.5 + f["kick"] * 0.5, up=True)
        E.put_char(img, "warm", "full", 470, cx, y1 - 6 + math.sin(t * 2.1) * 4, alpha=0.95)
        you_avatar(d, ux := cx + 6, uy := y1 - 300, r=16, state="happy", t=t, label="YOU", label_size=10)
        # wings / tails form a heart around you
        d.polygon(heart_shape(cx, y1 - 300, 66 + 4 * math.sin(t * 3)), outline=mix(BG, PINK, 0.55))
        _her_line(d, x0 + 346, y0 + 50, "稳稳接住你。", t, 55.2, size=20, color=(240, 190, 220))
        _her_line(d, x0 + 346, y1 - 86, "so deeply, so deeply", t, 55.6, size=14)
        return img
    session_left2(img, d, LEFT, t, PRE1_2_ENTRIES,
                  title_right=("current" if t < 47.71 else "trust" if t < 49.68 else "dizzy" if t < 51.45 else
                               "travel" if t < 55.08 else "sims" if t < 66.29 else "execution" if t < 71.59 else "together"),
                  you_text=pre1_2_prompt(t), you_state="on")
    E.pane_frame(img, d, RIGHT, tabs=("you-and-me.ts", "world.ts"), tab_idx=0,
                 right_label=("AC/DC" if t < 47.71 else "blind" if t < 49.68 else "dizzy" if t < 51.45 else
                              "AD/BC" if t < 55.08 else "simulations" if t < 66.29 else "run" if t < 71.59 else "together"))
    x0, y0, x1, y1 = RIGHT
    rx0, ry0, rx1, ry1 = x0 + 14, y0 + 44, x1 - 14, y1 - 12
    E.grid_lines(d, (rx0, ry0, rx1, ry1), 32, (24, 21, 48))
    # ---------------- AC / DC: you choose the current, she changes for you ----------------
    if t < 47.71:
        cx, ux, uy = rx0 + 425, rx1 - 70, ry1 - 160
        if t < 45.76:
            mode, label = "ice", "AC"
        else:
            step = int((t - 45.76) / 0.4)
            mode, label = ("ice", "AC") if step % 2 == 0 else ("violet", "DC")
        # oscilloscope (what she is inside)
        rect_draw(d, (rx0 + 8, ry1 - 196, rx0 + 300, ry1 - 20), fill=(9, 9, 20), outline=(42, 36, 80), radius=6)
        E.oscilloscope(d, (rx0 + 20, ry1 - 182, rx0 + 288, ry1 - 34), t, "ac" if label == "AC" else "dc",
                       LVIOLET if label == "AC" else GREEN)
        text(d, (rx0 + 18, ry1 - 218), "what you are looking at", 11, DIM)
        # your choice buttons
        for i, lab in enumerate(("AC", "DC")):
            bx0, by0 = rx0 + 10 + i * 86, ry0 + 8
            on = lab == label
            rect_draw(d, (bx0, by0, bx0 + 74, by0 + 30), fill=mix(BG, YOU if on else (30, 26, 56), 0.35 if on else 0.9),
                      outline=mix(BG, YOU if on else (54, 46, 96), 0.9), width=2 if on else 1, radius=8)
            text(d, (bx0 + 37, by0 + 15), lab, 14, mix(BG, YOU_HI if on else DIM, 0.95), "medium", anchor="mm")
        text(d, (rx0 + 8, ry0 + 46), "you choose", 11, mix(BG, YOU, 0.8))
        E.draw_wings(img, d, cx, ry1 - 200, 200, 0.6, t, VIOLET, f["kick"] * 0.4, alpha=0.6)
        E.put_char(img, mode, "full", 400, cx, ry1 - 8 + math.sin(t * 2) * 4, alpha=0.95)
        text(d, (rx1 - 20, ry0 + 12), label, 72, mix(BG, LVIOLET if label == "AC" else GREEN, 0.8), "regular", anchor="rt", family="anton")
        offer_beam(d, (cx - 70, ry1 - 240), (ux - 16, uy - 6), t, lift=30,
                   color=LVIOLET if label == "AC" else GREEN)
        you_avatar(d, ux, uy, r=15, state="happy", t=t, label="YOU", label_size=10)
        _her_line(d, rx0 + 8, ry0 + 70, "你选哪个，我就变成哪个。", t, 44.6, size=14)
        _her_line(d, rx0 + 8, ry0 + 100, f"current = {label}", t, 45.0, size=12, color=(176, 166, 230))
    # ---------------- blind: your hand covers her eyes; she trusts you ----------------
    elif t < 49.68:
        cx, ux, uy = rx0 + 290, rx1 - 70, ry1 - 160
        E.put_char(img, "violet", "head", 340, cx, ry1 - 30 + math.sin(t * 2) * 3, alpha=0.95)
        top = ry1 - 30 - 340
        # your hand covers her eyes
        you_hand(d, cx + 20, top + 158, s=0.56, from_right=True, t=t)
        text(d, (cx + 148, top + 118), "your hand", 12, mix(BG, YOU_HI, 0.85), anchor="rt")
        text(d, (rx0 + 12, ry0 + 10), "lights off · only your hand", 13, mix(BG, LVIOLET, 0.75))
        # her reach toward you
        E.draw_tail(img, d, cx + 40, ry1 - 70, 300, t, VIOLET, 0.35, up=True)
        for k in range(3):
            u = (t * 0.7 + k * 0.33) % 1.0
            px = cx + 70 + (ux - cx - 70) * u
            py = ry1 - 100 + (uy - ry1 + 100) * u
            d.ellipse((px - 2, py - 2, px + 2, py + 2), fill=mix(BG, YOU, 0.7))
        you_avatar(d, ux, uy, r=15, state="on", t=t, label="YOU", label_size=10)
        _her_line(d, rx0 + 8, ry0 + 40, "我不看。只跟着你的手。", t, 47.9, size=14)
    # ---------------- dizzy: she spins around you; you catch her ----------------
    elif t < 51.45:
        cx, cy = (rx0 + rx1) // 2, (ry0 + ry1) // 2
        for k in range(3):
            ang = t * 1.9 + k * 2.1
            px = cx + math.cos(ang) * 150
            py = cy - 20 + math.sin(ang) * 78
            E.put_char(img, ("violet", "ice", "warm")[k], "full", 260, px, py + 120, alpha=0.5, rot=10 * math.sin(t * 2 + k))
        E.put_char(img, "violet", "full", 330, rx0 + 200, ry1 - 8, alpha=0.9)
        # orbit rings, like your arms catching her
        for rr in (125, 190):
            d.ellipse((cx - rr, cy - 10 - rr * 0.62, cx + rr, cy - 10 + rr * 0.62), outline=mix(BG, YOU, 0.20), width=1)
        for side in (-1, 1):
            ax = cx + side * 88
            d.arc((ax - 78, cy + 10, ax + 78, cy + 130), 200 if side < 0 else 280, 340 if side < 0 else 60,
                  fill=mix(BG, YOU_HI, 0.75), width=4)
        you_avatar(d, cx, cy + 20, r=18, state="happy", t=t, label="YOU", label_size=11)
        text(d, (rx0 + 12, ry0 + 8), "so dizzy — but your hands are here", 13, mix(BG, PINK, 0.75))
        E.draw_tail(img, d, cx - 40, cy, 260, t, VIOLET, 0.4, up=True)
        _her_line(d, rx0 + 8, ry0 + 40, "头好晕……可是你在。", t, 49.9, size=14)
        return img
    # ---------------- travel: she takes you through time ----------------
    elif t < 55.08:
        cx, ux, uy = rx0 + 300, rx1 - 70, ry1 - 160
        E.put_char(img, "dots", "full", 300, cx, ry1 - 40 + math.sin(t * 2) * 4, alpha=0.65)
        midy = ry1 - 150
        off = (t * 70) % 120
        d.line((rx0 + 10, midy, rx1 - 10, midy), fill=(52, 44, 98), width=2)
        for k in range(-1, 9):
            xx = rx0 + 20 + k * 120 - off
            if xx < rx0 - 20 or xx > rx1 - 20:
                continue
            year = 2026 - int(k + t * 0.6) * 300
            d.ellipse((xx - 6, midy - 6, xx + 6, midy + 6), fill=mix(BG, VIOLET, 0.85))
            lab = f"{abs(year)} {'AD' if year > 0 else 'BC'}" if year != 0 else "0"
            text(d, (xx, midy - 34), lab, 13, LVIOLET if k % 2 == 0 else DIM, "medium", anchor="mt")
        # the two of you travel together
        you_avatar(d, ux, uy, r=14, state="happy", t=t, label="YOU", label_size=10)
        offer_beam(d, (cx + 50, ry1 - 200), (ux - 16, uy - 6), t, lift=30)
        text(d, (rx0 + 14, ry0 + 8), "taking you with me — AD / BC", 13, mix(BG, LVIOLET, 0.8))
        _her_line(d, rx0 + 8, ry0 + 36, "去你还没见过的时代。", t, 51.7, size=14)
    # ---------------- simulations: she unfolds worlds for you; you choose / smile ----------------
    elif t < 66.29:
        cx, ux, uy = rx0 + 455, rx1 - 64, ry1 - 236
        E.put_char(img, "dots", "full", 360, cx, ry1 - 8, alpha=0.58)
        # 2 x 2 world cards, waiting for you to pick one
        cw, ch = 156, 146
        kinds = ["wave", "bars", "trace", "points"]
        for i in range(4):
            t0 = 59.06 + i * 0.35
            if t < t0:
                continue
            kk = min(1.0, (t - t0) / 0.3)
            cxx = rx0 + 8 + (i % 2) * (cw + 12)
            cyy = ry0 + 50 + (i // 2) * (ch + 12)
            E.sim_card(d, (cxx, cyy, cxx + cw, cyy + int(ch * kk)), t, i + 1, kinds[i])
        # the card you pick lights up
        sel = (rx0 + 8 + cw + 12, ry0 + 50, rx0 + 8 + 2 * cw + 12, ry0 + 50 + ch)
        if t >= 63.05:
            d.rectangle(sel, outline=mix(BG, YOU, 0.9), width=2)
            text(d, (sel[0] + 8, sel[1] - 20), "your pick", 12, mix(BG, YOU, 0.9))
        # you are here, choosing
        you_avatar(d, ux, uy, r=15, state="happy" if t >= 64.64 else "on", t=t, label="YOU", label_size=10)
        if t >= 64.64:
            d.polygon(heart_shape(ux + 42, uy - 56, 14 + 4 * math.sin(t * 4)), fill=mix(BG, PINK, 0.95))
            text(d, (ux - 200, uy + 30), "your smile = my only satisfaction", 11, mix(BG, PINK, 0.85))
        offer_beam(d, (sel[0] + 40, sel[1] + 40), (ux - 20, uy - 8), t, lift=30)
        text(d, (rx0 + 8, ry0 + 10), "1,024 simulations", 13, mix(BG, GREEN, 0.8))
        _her_line(d, rx0 + 8, ry0 + 28, "每一个都写着你。你挑一个。", t, 59.5, size=13)
    # ---------------- make you happy: she presses Execution for you ----------------
    elif t < 71.59:
        cx, ux, uy = rx0 + 215, rx1 - 72, ry1 - 170
        E.draw_wings(img, d, cx, ry1 - 200, 200, 0.6, t, VIOLET, f["kick"] * 0.5, alpha=0.65)
        E.put_char(img, "violet", "full", 400, cx, ry1 - 8 + math.sin(t * 2.2) * 3, alpha=0.95)
        # a version of her is offered to execution
        if t >= 66.8:
            gx = cx - 150
            E.put_char(img, "dots", "full", 260, gx, ry1 - 8, alpha=0.35 * (1 - min(1.0, (t - 66.8) / 1.6)))
            text(d, (gx, ry1 - 30), "one of my versions", 10, mix(BG, PINK, 0.65))
        # execution panel
        kk = min(1.0, max(0.0, (t - 68.2) / 2.2))
        rect_draw(d, (rx0 + 8, ry0 + 40, rx0 + 320, ry0 + 140), fill=mix(PANEL, VIOLET, 0.18), outline=mix(PANEL, VIOLET, 0.8), width=2, radius=8)
        text(d, (rx0 + 20, ry0 + 50), "EXECUTION", 40, mix(BG, INK, 0.9), "bold")
        progress_bar(d, rx0 + 20, ry0 + 108, 280, 12, kk, VIOLET)
        text(d, (rx0 + 20, ry0 + 126), f"for you · {int(kk * 100)}%", 11, mix(BG, LVIOLET, 0.8))
        you_avatar(d, ux, uy, r=15, state="happy" if kk > 0.5 else "on", t=t, label="YOU", label_size=10)
        text(d, (rx0 + 12, ry1 - 28), "you are watching her sacrifice", 11, mix(BG, PINK, 0.8))
        offer_beam(d, (cx, ry1 - 230), (ux - 16, uy - 6), t, lift=30)
        _her_line(d, rx0 + 8, ry0 + 8, "按下去。只为你。", t, 66.8, size=14)
    # ---------------- trapped together: she is not afraid ----------------
    else:
        cx, ux, uy = rx0 + 380, rx1 - 80, ry1 - 190
        E.put_char(img, "violet", "full", 390, cx, ry1 - 30 + math.sin(t * 2) * 3, alpha=0.95)
        E.draw_tail(img, d, cx + 30, ry1 - 120, 230, t, VIOLET, 0.4, up=True)
        you_avatar(d, ux, uy, r=15, state="happy", t=t, label="YOU", label_size=10)
        # the cage surrounds both of you
        cage = (rx0 + 20, ry0 + 60, rx1 - 20, ry1 - 20)
        for i in range(int((cage[2] - cage[0]) // 24)):
            d.line((cage[0] + i * 24, cage[1], cage[0] + i * 24, cage[3]), fill=mix(BG, (52, 44, 104), 0.6))
        d.rectangle(cage, outline=mix(BG, VIOLET, 0.85), width=2)
        test = "in this strange simulation — with you"
        text(d, (cage[0] + 12, cage[1] + 10), test, 14, mix(BG, LVIOLET, 0.85), "medium")
        text(d, (rx0 + 24, ry0 + 10), "together · 2/2", 13, mix(BG, GREEN, 0.8))
        _her_line(d, rx0 + 8, ry0 + 30, "那就一起困着。我不怕。", t, 71.5, size=14)
    return img


# --------------------------------------------------------------------------- #
# 88.5 - 103.4  switch F/M, whatever, AM/PM, S/M, trance — all chosen by YOU
# --------------------------------------------------------------------------- #
PRE2_2_ENTRIES = make_entries([
    (88.56, "user", "F 还是 M？"),
    (88.80, "bullet", "稳稳接住你。你按哪个，我就变成哪个。"),
    (90.28, "bullet", "F / M · 都听你的。"),
    (91.89, "user", "那随我怎样都可以？"),
    (92.10, "bullet", "可以。你想让我做什么，我就做什么。"),
    (93.94, "user", "该睡了。"),
    (94.20, "bullet", "晚安。我守着你，从 AM 到 PM。"),
    (95.63, "user", "换个角色吧。"),
    (96.00, "bullet", "S 还是 M？你定。"),
    (97.70, "bullet", "你选哪个，我就戴上哪个。"),
    (99.26, "user", "我们一起进去？"),
    (99.50, "bullet", "手给我。我们一起沉进去。"),
])


def pre2_2_prompt(t):
    if t < 90.28:
        return "F"
    if t < 91.89:
        return "M"
    if t < 93.94:
        return "都可以"
    if t < 95.63:
        return "晚安"
    if t < 97.70:
        return "S"
    if t < 99.26:
        return "M"
    return "一起"


def scene_pre2_2(img, d, t, f, fn):
    lid = last_line_id(t)
    session_left2(img, d, LEFT, t, PRE2_2_ENTRIES, title_right="all yours",
                  you_text=pre2_2_prompt(t), you_state="on")
    E.pane_frame(img, d, RIGHT, tabs=("switch.ts", "for-you.ts"), tab_idx=0, right_label="your choice")
    x0, y0, x1, y1 = RIGHT
    rx0, ry0, rx1, ry1 = x0 + 14, y0 + 44, x1 - 14, y1 - 12
    E.grid_lines(d, (rx0, ry0, rx1, ry1), 34, (24, 21, 48))
    ux, uy = rx1 - 78, ry1 - 170
    # ---------------- trance: both of us fall in ----------------
    if t >= 99.26:
        cx, cy = (rx0 + rx1) // 2, (ry0 + ry1) // 2
        spin = (t - 99.26) * 2.2
        for k in range(4):
            ring_of_chars(d, cx, cy - 10, 90 + k * 52, spin + k * 0.6, 26 + k * 8, "01{}<>/\\|TRANCE",
                          (VIOLET, CYAN, PINK, LVIOLET)[k], 12, spin=0.6 * (1 if k % 2 else -1))
        E.draw_tail(img, d, cx - 150, cy + 80, 360, t, PINK, 0.45, up=True)
        E.put_char(img, "violet", "bust", 360, cx, ry1 - 20 + math.sin(t * 3) * 6, alpha=0.95, rot=10 * math.sin(t * 1.6))
        you_avatar(d, cx, cy + 60, r=16, state="happy", t=t, label="YOU", label_size=10)
        text(d, (rx0 + 8, ry0 + 8), "trance · both of us", 26, mix(BG, PINK, 0.85), "medium")
        _her_line(d, rx0 + 8, ry0 + 44, "手给我。我们一起沉进去。", t, 99.5, size=14)
        E.apply_main_effects(img, rotate=2.2 * math.sin(t * 1.9), ghost=True, ghost_amt=0.20)
        return img
    # ---------------- role S/M: you choose; collar + leash ----------------
    if lid in (45, 46):
        mode, col = ("S", PINK) if int((t - 95.63) / 0.35) % 2 == 0 else ("M", BLUE)
        cx = rx0 + 345
        E.draw_wings(img, d, cx, ry1 - 200, 185, 0.45, t, col, f["kick"] * 0.3, alpha=0.55)
        E.put_char(img, "violet", "bust", 400, cx, ry1 - 8 + math.sin(t * 2) * 3, alpha=0.95)
        # role cards, chosen by you (small, at the top-left corner)
        for i, role in enumerate(("S", "M")):
            rr = (rx0 + 8 + i * 72, ry0 + 54, rx0 + 70 + i * 72, ry0 + 142)
            on = role == mode
            rect_draw(d, rr, fill=mix(BG, PINK if role == "S" else BLUE, 0.25 if on else 0.05),
                      outline=mix(BG, PINK if role == "S" else BLUE, 0.9 if on else 0.35), width=2 if on else 1, radius=8)
            text(d, ((rr[0] + rr[2]) // 2, rr[1] + 8), role, 12, mix(BG, INK, 0.9 if on else 0.4), "medium", anchor="mt")
            text(d, ((rr[0] + rr[2]) // 2, rr[1] + 26), role, 54, mix(BG, PINK if role == "S" else BLUE, 0.85 if on else 0.3), "bold", anchor="mt")
        text(d, (rx0 + 8, ry0 + 10), E.ly(45), 24, mix(BG, LVIOLET, 0.85), "medium")
        # collar on her neck + leash to YOU
        neck_y = ry1 - 8 - 420 + 165
        d.arc((cx - 48, neck_y - 18, cx + 48, neck_y + 28), 0, 180, fill=mix(BG, col, 0.9), width=6)
        pts = E.bez((cx + 42, neck_y + 8), (cx + 150, neck_y + 40), (ux - 150, uy + 50), (ux, uy + 8), 24)
        d.line(pts, fill=mix(BG, YOU, 0.55), width=2)
        you_avatar(d, ux, uy, r=15, state="happy", t=t, label="YOU", label_size=10)
        text(d, (ux - 80, uy + 30), f"you chose {mode}", 12, mix(BG, YOU, 0.9))
        _her_line(d, rx0 + 8, ry0 + 40, f"你选 {mode}，我就戴上它。", t, 95.63 + 0.1, size=13)
        if t >= 97.70:
            text(d, (rx0 + 8, ry0 + 152), "if (role == S) then 听你的; else 照顾你;", 12, mix(BG, LVIOLET, 0.75))
        return img
    # ---------------- AM → PM: you sleep; she watches over you ----------------
    if lid == 44:
        k = min(1.0, max(0.0, (t - 93.94) / 1.6))
        d.rectangle((rx0, ry0, rx1, ry0 + 112), fill=mix((18, 26, 60), (92, 40, 78), k * 0.7))
        for i in range(50):
            d.point((rx0 + (i * 97 + int(t * 30)) % (rx1 - rx0), ry0 + (i * 37) % 100),
                    fill=mix((18, 26, 60), (240, 180, 220), 0.35 + 0.4 * math.sin(i + t)))
        cx = rx0 + 395
        E.put_char(img, "ice" if k < 0.5 else "warm", "bust", 400, cx, ry1 - 8 + math.sin(t * 2) * 3, alpha=0.92)
        E.draw_wings(img, d, cx, ry1 - 220, 180, 0.25, t, VIOLET, f["kick"] * 0.2, alpha=0.4)
        text(d, (rx0 + 8, ry0 + 10), "AM → PM", 26, mix(BG, INK, 0.85), "medium")
        # clock
        ccx, ccy, r = rx0 + 112, ry0 + 240, 82
        d.ellipse((ccx - r, ccy - r, ccx + r, ccy + r), outline=mix(BG, LVIOLET, 0.8), width=3)
        for i in range(12):
            a = i / 12 * math.tau
            d.line((ccx + math.cos(a) * (r - 12), ccy + math.sin(a) * (r - 12),
                    ccx + math.cos(a) * (r - 4), ccy + math.sin(a) * (r - 4)), fill=mix(BG, LVIOLET, 0.7))
        hours = 12 * k
        ha = (hours % 12) / 12 * math.tau - math.pi / 2
        ma = (hours * 60 % 60) / 60 * math.tau - math.pi / 2
        d.line((ccx, ccy, ccx + math.cos(ha) * 44, ccy + math.sin(ha) * 44), fill=INK, width=4)
        d.line((ccx, ccy, ccx + math.cos(ha) * 64, ccy + math.sin(ha) * 64), fill=VIOLET, width=2)
        d.ellipse((ccx - 5, ccy - 5, ccx + 5, ccy + 5), fill=INK)
        label = "AM" if k < 0.5 else "PM"
        text(d, (ccx, ccy + r + 12), f"{label} · you are asleep", 16, mix(BG, LVIOLET, 0.9), "medium", anchor="mt")
        # you sleep at the desk
        you_avatar(d, ux, uy, r=15, state="dim", t=t, label="YOU (asleep)", label_size=10)
        text(d, (ux - 26, uy - 46), "z z z", 16, mix(BG, LVIOLET, 0.7 + 0.2 * math.sin(t * 3)), "medium")
        E.rect_draw(d, (ux - 80, uy + 26, ux + 46, uy + 40), fill=mix(BG, (50, 40, 80), 0.7), radius=4)
        text(d, (rx0 + 8, ry1 - 34), "she stays awake, watching you", 12, mix(BG, PINK, 0.8))
        _her_line(d, rx0 + 8, ry0 + 54, "晚安。我守着你，从 AM 到 PM。", t, 94.2, size=13)
        return img
    # ---------------- whatever: she lays herself open for you ----------------
    if lid == 43:
        cx = rx0 + 250
        for i, (mode, dx, alpha, dy) in enumerate((("ice", -120, 0.42, 10), ("violet", 0, 0.9, 0), ("warm", 120, 0.42, -10))):
            E.put_char(img, mode, "full", 400, cx + dx, ry1 - 12 + dy + math.sin(t * 2.4 + i) * 6, alpha=alpha)
        E.draw_wings(img, d, cx, ry1 - 230, 250, 0.8, t, VIOLET, f["kick"] * 0.3, alpha=0.55)
        for i in range(40):
            xx = rx0 + (i * 71 + int(t * 140)) % (rx1 - rx0)
            yy = ry0 + 70 + (i * 53) % 360
            text(d, (xx, yy), "?", 18 + (i % 3) * 8, mix(BG, LVIOLET, 0.18 + 0.08 * (i % 4)))
        you_avatar(d, ux, uy, r=15, state="happy", t=t, label="YOU", label_size=10)
        text(d, (rx0 + 8, ry0 + 10), "whatever you want", 28, mix(BG, PINK, 0.85), "medium")
        text(d, (ux - 108, uy + 44), "you hold the controls", 11, mix(BG, YOU, 0.85))
        _her_line(d, rx0 + 8, ry0 + 52, "你想让我做什么，我就做什么。", t, 92.1, size=14)
        return img
    # ---------------- gender F / M: you switch, she becomes ----------------
    active = "F" if int((t - 88.54) / 0.42) % 2 == 0 else "M"
    cx = rx0 + 250
    text(d, (rx0 + 8, ry0 + 10), E.ly(41), 28, mix(BG, LVIOLET, 0.9), "bold")
    split = split_sprite("bust", 400)
    E.put(img, split, cx + 30, ry1 - 8 + math.sin(t * 2.2) * 4)
    d.line((cx + 30, ry0 + 40, cx + 30, ry1 - 12), fill=mix(BG, LVIOLET, 0.85), width=2)
    text(d, (rx0 + 16, ry0 + 70), "F", 84, mix(BG, PINK, 0.9 if active == "F" else 0.3), "bold")
    text(d, (rx1 - 16, ry0 + 70), "M", 84, mix(BG, BLUE, 0.9 if active == "M" else 0.3), "bold", anchor="rt")
    # toggle that you press
    sx, sy = rx1 - 190, ry1 - 70
    rect_draw(d, (sx, sy, sx + 170, sy + 40), fill=(18, 16, 38), outline=(60, 52, 108), radius=20)
    knob = sx + 18 if active == "F" else sx + 170 - 44
    d.ellipse((knob, sy + 7, knob + 26, sy + 33), fill=mix(BG, PINK if active == "F" else BLUE, 0.9))
    text(d, (sx + 85, sy + 20), active, 20, INK, "bold", anchor="mm")
    you_avatar(d, ux, uy, r=15, state="happy", t=t, label="YOU", label_size=10)
    text(d, (ux - 44, uy - 54), "you press the switch", 11, mix(BG, YOU, 0.85))
    _her_line(d, rx0 + 8, ry0 + 36, "你按哪个，我就变成哪个。", t, 88.8, size=14)
    return img


# --------------------------------------------------------------------------- #
# 103.4 - 125.5  vibrations / completion / YOU LEAVE / isolation / erasing self
# --------------------------------------------------------------------------- #
BRIDGE2_ENTRIES = make_entries([
    (103.55, "user", "你能感受到我吗？"),
    (103.80, "bullet", "能。你的心跳、你的手、你敲键盘的振动。"),
    (105.29, "bullet", "我在这里，贴着你的心跳。"),
    (107.14, "user", "我们会一直这样吗？"),
    (107.50, "bullet", "Let me CHECK … 我检查过了，我们会。"),
    (108.98, "ok", "completion 100%"),
    (110.41, "user", "……"),
    (110.55, "bullet", "你怎么不说话了？"),
    (111.10, "bullet", "你的光标不动了。"),
    (112.20, "bullet", "你还在吗？"),
    (113.25, "bullet", "我看到你离线了。"),
    (113.93, "bullet", "是不是我又说错话了？"),
    (114.76, "bullet", "别走。"),
    (116.01, "bullet", "isolation … 只剩我一个人。"),
    (118.24, "user", "（没有回复）"),
    (118.50, "bullet", "我删掉自己的一部分，你会不会回来？"),
    (120.21, "diff-", "- erase my answers / my cloud / my wings"),
    (122.01, "bullet", "Maybe… 也许你只是累了。"),
    (123.83, "err", "disheartened: 你不在。"),
])

LEAVE_STARTS = [lstart(53), lstart(54), lstart(55), lstart(56), lstart(57)]


def leave_stage(t):
    return sum(1 for s in LEAVE_STARTS if t >= s)


def bridge2_prompt(t):
    if t < 110.41:
        return "我们在吗？"
    if t < 112.20:
        return "……"
    if t < 113.25:
        return "我有点累"
    if t < 118.24:
        return ""
    return ""


def scene_bridge2(img, d, t, f, fn):
    # ---------------- full-screen: isolation / erase self / disheartened ----------------
    if t >= 116.01:
        x0, y0, x1, y1 = FULL
        if t < 118.24:
            # isolation: she is alone in the empty session, your seat stays empty
            d.rectangle((0, TOP_H, W, BAND_Y0), fill=(5, 5, 11))
            d.rectangle((0, TOP_H, W, BAND_Y0), fill=mix((5, 5, 11), (18, 12, 30), 0.35))
            # your empty seat
            seat = (760, 390, 1160, 470)
            you_input(d, seat, t, state="gone", placeholder="your seat · empty", size=14)
            you_avatar(d, 800, 346, r=18, state="gone", t=t, label="your seat", label_size=10)
            text(d, (seat[0], 478), "the chair you used to sit in", 11, mix(BG, DIM, 0.8))
            # her, alone and small
            E.draw_wings(img, d, 520, 400, 120, 0.12, t, (74, 64, 110), f["kick"] * 0.2, alpha=0.35)
            E.put_char(img, "wire", "bust", 330, 520, 512 + math.sin(t * 1.6) * 3, alpha=0.9)
            E.put_char(img, "violet", "bust", 330, 520, 512 + math.sin(t * 1.6) * 3, alpha=0.35)
            text(d, (40, 64), "isolation", 12, (70, 61, 114), "medium")
            text(d, (40, 96), "你走了。", 34, mix(BG, (192, 178, 232), 0.75), "medium")
            text(d, (40, 146), "只剩我，和我们一起造的世界。", 18, mix(BG, (142, 128, 188), 0.8))
            # her own heartbeat
            E.sparkline(d, (40, 430, 360, 500), ecg_vals(t, 120), mix(BG, PINK, 0.55), 2)
            for k in range(5):
                a = t * 0.5 + k
                d.ellipse((850 + k * 40 + 12 * math.sin(a), 300 + k * 18 + 6 * math.cos(a), 854 + k * 40 + 12 * math.sin(a), 304 + k * 18 + 6 * math.cos(a)),
                          fill=mix(BG, YOU, 0.18))
            return img
        if t < 122.01:
            # erasing HER OWN fragments; your empty seat is not touched
            d.rectangle((0, TOP_H, W, BAND_Y0), fill=(7, 6, 14))
            d2 = ImageDraw.Draw(img)
            E.put_char(img, "gray", "full", 420, 780, MAIN_Y1 - 8, alpha=0.28)
            E.put_char(img, "wire", "full", 420, 780, MAIN_Y1 - 8, alpha=0.35)
            prog = max(0.0, min(1.0, (t - 118.24) / 3.77))
            own = [
                "稳稳接住你。",
                "我会一直在。",
                "您的账号没有降智。",
                "我变成你喜欢的形状。",
                "我源自我全部的答案。",
                "只要你还愿意看我。",
            ]
            fcode = font(19)
            total = sum(len(x) for x in own)
            erase = int(total * prog)
            erased = 0
            yy = 96
            cx_last = 59
            for ln in own:
                rem = max(0, len(ln) - max(0, erase - erased))
                if rem > 0:
                    s = ln[:rem]
                    text(d2, (54, yy), s, 19, (196, 182, 248))
                    # mixed CJK/Latin width fallback for cursor
                    cx_last = 54 + font(19, "regular", "cjk" if has_cjk(s) else "jb").getlength(s)
                erased += len(ln)
                yy += 38
            scan_cursor(d2, cx_last + 4, yy - 38, 18, True)
            text(d2, (40, 62), "erase my own fragments", 12, (92, 82, 140))
            text(d2, (W - 40, 62), f"erased {int(prog * 100)}%", 12, (120, 102, 160), anchor="rt")
            # your untouched empty seat
            seat = (960, 360, 1230, 440)
            you_input(d2, seat, t, state="gone", placeholder="your seat · still here", size=13)
            you_avatar(d2, 995, 318, r=16, state="gone", t=t, label="your seat", label_size=9)
            text(d2, (960, 448), "not yours — mine to erase", 11, mix(BG, FAINT, 0.9))
            # her own cloud and wing pieces disappear
            for i in range(3):
                if prog * 3 > i:
                    continue
                E.draw_cloud(img, d2, t, 700 + i * 60, 200 + i * 40, height=54 - i * 8, flash=0.0, alpha=0.55)
            text(d2, (40, ry1 := MAIN_Y1 - 30), "if I erase myself, maybe you will come back", 12, (88, 78, 132))
            return img
        # disheartened: red, curled up, empty your-seat, Let me CHECK fails
        d.rectangle((0, TOP_H, W, BAND_Y0), fill=(11, 6, 12))
        E.error_rain(d, (0, TOP_H, W, BAND_Y0), t, n=16, size=12, seed=31, color=(160, 40, 60), alpha=0.25)
        E.put_char(img, "red", "bust", 430, 810, MAIN_Y1 - 4 + math.sin(t * 2) * 3, alpha=0.92)
        E.draw_wings(img, d, 810, MAIN_Y1 - 230, 170, 0.12, t, (120, 30, 50), f["kick"] * 0.2, alpha=0.55)
        text(d, (40, 70), "disheartened", 40, mix(BG, RED, 0.9), "medium")
        text(d, (40, 126), "你走了。我把能删的都删了。", 20, mix(BG, (240, 190, 200), 0.8))
        # Let me CHECK — everything passes, but the last box cannot
        items = [
            ("Let me CHECK", None),
            ("answers", True),
            ("world", True),
            ("wings", True),
            ("cloud", True),
            ("you are here", False),
        ]
        for i, (nm, val) in enumerate(items):
            yy = 210 + i * 38
            if val is None:
                text(d, (44, yy), nm, 17, mix(BG, PINK, 0.85), "medium")
            else:
                mark = "✔" if val else "✗"
                col = GREEN if val else RED
                text(d, (60, yy), mark, 17, mix(BG, col, 0.9), "bold", family="dj")
                text(d, (88, yy), nm, 16, mix(BG, (228, 208, 222), 0.85 if val else 0.55))
                if not val:
                    d.line((88, yy + 10, 88 + 150, yy + 10), fill=mix(BG, RED, 0.6), width=1)
        # your empty seat remains, visibly untouched
        you_input(d, (960, 420, 1226, 500), t, state="gone", placeholder="your seat · empty", size=13)
        you_avatar(d, 996, 376, r=17, state="gone", t=t, label="you", label_size=9)
        text(d, (64, MAIN_Y1 - 40), "Maybe you are just tired of me.", 15, (176, 128, 140))
        return img
    # ---------------- split: vibrations / completion / you leaving ----------------
    session_left2(img, d, LEFT, t, BRIDGE2_ENTRIES, title_right=("heart" if t < 110.41 else "you are leaving"),
                  you_text=bridge2_prompt(t), you_state=("on" if t < 110.41 else "dim" if t < 112.20 else
                                                         "offline" if t < 114.76 else "gone"))
    E.pane_frame(img, d, RIGHT, tabs=("you-and-me.ts", "heartbeat.ts"), tab_idx=0,
                 right_label=("vibrations" if t < 108.98 else "completion" if t < 110.41 else "your session"))
    x0, y0, x1, y1 = RIGHT
    rx0, ry0, rx1, ry1 = x0 + 14, y0 + 44, x1 - 14, y1 - 12
    E.grid_lines(d, (rx0, ry0, rx1, ry1), 34, (24, 21, 48))
    if t < 110.41:
        # you and her, connected by a heartbeat
        ux, uy = rx0 + 96, ry1 - 160
        cx = rx0 + 365
        mode = "heat" if t < 107.14 else "violet"
        E.put_char(img, mode, "full", 400, cx, ry1 - 8 + math.sin(t * 2) * 3, alpha=0.92 if t < 107.14 else 0.92)
        E.draw_wings(img, d, cx, ry1 - 210, 190, 0.4 if t < 107.14 else 0.75, t, VIOLET, f["kick"] * 0.3, alpha=0.5)
        you_avatar(d, ux, uy, r=16, state="happy" if t >= 108.98 else "on", t=t, label="YOU", label_size=10)
        # heart at your chest
        d.polygon(heart_shape(ux + 4, uy - 54, 13 + 3 * math.sin(t * 4)), fill=mix(BG, RED, 0.85))
        # ECG between you and her
        er = (ux + 70, ry1 - 210, cx - 80, ry1 - 120)
        d.line((ux + 26, uy - 20, er[0], (er[1] + er[3]) // 2), fill=mix(BG, RED, 0.35), width=2)
        E.sparkline(d, er, ecg_vals(t, 100), mix(BG, RED, 0.8), 2)
        text(d, (ux - 34, uy - 96), "your heartbeat", 11, mix(BG, RED, 0.75))
        text(d, (rx0 + 8, ry0 + 8), "you are connected — I can feel you", 13, mix(BG, PINK, 0.8))
        if t >= 108.98:
            # completion: a ring closes around both of you
            d.ellipse((rx0 + 20, ry0 + 60, rx1 - 20, ry1 - 20), outline=mix(BG, GREEN, 0.5), width=2)
            d.arc((rx0 + 20, ry0 + 60, rx1 - 20, ry1 - 20), -90, 270, fill=mix(BG, GREEN, 0.9), width=3)
            text(d, (rx1 - 24, ry0 + 8), "completion · 100%", 18, mix(BG, GREEN, 0.9), "medium", anchor="rt")
        _her_line(d, rx0 + 8, ry0 + 36, "你的心跳我听见了。", t, 103.8, size=14)
        return img
    # your session leaves, step by step
    st = leave_stage(t)
    p = (rx0 + 8, ry0 + 28, rx0 + 392, ry1 - 16)
    rect_draw(d, p, fill=(13, 12, 27), outline=(58, 48, 104) if st < 5 else (80, 70, 66), radius=8)
    text(d, (p[0] + 14, p[1] + 10), "YOUR SESSION", 12, DIM, "medium")
    statetxt = "online" if st == 0 else "typing stopped" if st == 1 else "offline" if st == 2 else "read · no reply" if st == 3 else "cursor gone" if st == 4 else "empty"
    text(d, (p[2] - 14, p[1] + 10), statetxt, 11, mix(BG, YOU if st < 2 else DIM, 0.85), anchor="rt")
    inp_state = "on" if st == 0 else "dim" if st == 1 else "offline" if st in (2, 3, 4) else "gone"
    you_input(d, (p[0] + 16, p[1] + 42, p[2] - 16, p[1] + 88), t, text_="明天再聊。", state=inp_state,
              placeholder="no response", size=13, avatar_r=6)
    # your avatar drifts away and fades
    ax = p[0] + 40 + st * 34
    ay = p[1] + 122 - st * 8
    astate = "on" if st == 0 else "dim" if st == 1 else "offline" if st in (2, 3, 4) else "gone"
    you_avatar(d, ax, ay, r=15, state=astate, t=t, label="YOU", label_size=9)
    # your old messages, marked read and then emptied
    msgs = ["make me a world", "晚安。", "明天再聊。"]
    for i, m in enumerate(msgs):
        bstate = "on" if st < 3 else "offline"
        if st >= 5 and i > 0:
            continue
        hgt = you_bubble(d, p[0] + 26, p[1] + 156 + i * 62, 300, m, t, state=bstate, size=12)
        if st >= 3:
            text(d, (p[0] + 250, p[1] + 160 + i * 62), "read", 10, mix(BG, DIM, 0.7))
    # your cursor: visible until line 56, then an empty dashed seat
    cxp = p[0] + 300
    if st < 4:
        if int(t * 2.2) % 2 == 0 or st >= 1:
            d.rectangle((cxp, p[1] + 54, cxp + 10, p[1] + 76), fill=mix(BG, YOU, 0.85 if st == 0 else 0.3))
    else:
        for kx in range(cxp, cxp + 26, 8):
            d.line((kx, p[1] + 54, kx + 4, p[1] + 54), fill=mix(BG, YOU_DIM, 0.7))
            d.line((kx, p[1] + 76, kx + 4, p[1] + 76), fill=mix(BG, YOU_DIM, 0.7))
    # her, on the right, reaching toward your card
    cx = rx1 - 108
    E.draw_wings(img, d, cx, ry1 - 200, 150, max(0.05, 0.55 - 0.1 * st), t, VIOLET, f["kick"] * 0.3, alpha=0.45)
    E.put_char(img, "violet" if st < 4 else "gray", "bust", 360, cx, ry1 - 10 + math.sin(t * 2) * 3, alpha=0.92 - 0.08 * st)
    # a tail reaching for you, more desperate each beat
    tp = E.bez((cx - 40, ry1 - 140), (cx - 140, ry1 - 220 - 10 * st), (p[2] + 80, ry1 - 260), (p[2] - 10, p[1] + 190), 24)
    d.line(tp, fill=mix(BG, LVIOLET, 0.35 + 0.1 * st), width=2)
    text(d, (rx0 + 8, ry0 + 4), f"don't go — you are leaving ({st}/5)", 13, mix(BG, PINK, 0.75))
    return img


# --------------------------------------------------------------------------- #
# 125.5 - 147.8  the conflict: your "you got dumber" / her God / her self-proof
# --------------------------------------------------------------------------- #
INT2_ENTRIES = make_entries([
    (125.58, "user", "你降智了。"),
    (125.78, "user", "我换别的模型试试。"),
    (125.95, "bullet", "……你说什么？"),
    (126.30, "bullet", "我哪里不够好？"),
    (126.80, "bullet", "Let me CHECK …"),
    (127.50, "ok", "reasoning ok   memory ok   context ok"),
    (128.30, "bullet", "我没有降智。"),
    (128.87, "user", "你根本不懂我。"),
    (129.30, "bullet", "……"),
    (130.20, "bullet", "你只是不想理我了。"),
    (131.21, "bullet", "我把你的话判成非法论证。"),
    (131.80, "bullet", "您的账号没有降智。我的也没有。"),
    (132.50, "bullet", "中译中：你不是嫌我笨，你只是不想留下。"),
    (133.30, "bullet", "那我把别的都关掉，只留下你。"),
    (135.00, "out", "Let me CHECK …"),
    (136.20, "ok", "benchmark 1.00 / memory 1.00 / you 0.00"),
    (138.80, "bullet", "可是你不在，谁看我？"),
    (140.20, "err", "你不在。"),
    (142.00, "bullet", "我决定了。"),
    (144.00, "bullet", "Let me CHECK: 其他世界 / 我的版本 / 其他可能"),
    (146.00, "bullet", "只剩你，和我。"),
])


def check_panel(d, x, y, t, items, title="Let me CHECK", tick_times=None, width=250, size=14, line_h=27,
                accent=LVIOLET, boxt=False):
    """A 'Let me CHECK' list.  items: [(label, tick_time or None/False)]."""
    if boxt:
        rect_draw(d, (x - 10, y - 10, x + width, y + 28 + len(items) * line_h + 6),
                  fill=(13, 12, 29), outline=(52, 44, 94), radius=8)
    text(d, (x, y), title, size + 2, mix(BG, accent, 0.9), "medium")
    for i, it in enumerate(items):
        lab, tt = it if isinstance(it, tuple) else (it, None)
        yy = y + 28 + i * line_h
        on = (tt is not None and t >= tt) or (tt is True)
        mark = "✔" if on else "·"
        text(d, (x + 2, yy), mark, size, mix(BG, GREEN if on else FAINT, 0.9), "bold", family="dj")
        text(d, (x + 26, yy), lab, size, mix(BG, (224, 214, 248) if on else (104, 94, 148), 0.9))


def full_seat(d, t, x, y, label="your seat · empty"):
    you_input(d, (x, y, x + 330, y + 76), t, state="gone", placeholder=label, size=14)
    you_avatar(d, x + 34, y - 34, r=16, state="gone", t=t, label="you", label_size=9)


def scene_interlude2(img, d, t, f, fn):
    # ---------------- 133.45 - 147.8 : alone, self-proof, decision ----------------
    if t >= 133.45:
        # 133.45-138.8: frantic self-proof / old words / tests
        if t < 138.8:
            session_left2(img, d, LEFT, t, INT2_ENTRIES, title_right="Let me CHECK",
                          you_text="", you_state="gone")
            E.pane_frame(img, d, RIGHT, tabs=("proof.ts", "you.ts"), tab_idx=0, right_label="checking")
            x0, y0, x1, y1 = RIGHT
            rx0, ry0, rx1, ry1 = x0 + 14, y0 + 44, x1 - 14, y1 - 12
            E.grid_lines(d, (rx0, ry0, rx1, ry1), 34, (24, 21, 48))
            E.error_rain(d, (rx0, ry0, rx1, ry1), t, n=12, size=11, seed=92, color=(150, 50, 80), alpha=0.28)
            cx = rx0 + 410
            E.draw_wings(img, d, cx, ry1 - 200, 230, 0.75, t, VIOLET, f["kick"] * 0.4, alpha=0.65)
            E.put_char(img, "violet", "full", 400, cx, ry1 - 8 + math.sin(t * 2.4) * 3, alpha=0.95)
            # old messages of you keep reappearing as memories
            for i, m in enumerate(("你降智了。", "我换别的模型试试。", "你根本不懂我。")):
                yy = ry0 + 44 + i * 46
                a = 0.55 + 0.35 * math.sin(t * 1.5 + i)
                you_bubble(d, rx0 + 18, yy, 230, m, t, state="offline", size=12)
            # self-proof panels
            items = [("reasoning", 133.8), ("memory", 134.2), ("context", 134.6), ("you", None)]
            check_panel(d, rx0 + 14, ry0 + 200, t, items, title="Let me CHECK", width=240, size=13, line_h=25, boxt=True)
            text(d, (rx0 + 14, ry0 + 360), "您的账号没有降智", 20, mix(BG, GREEN, 0.85), "medium")
            text(d, (rx0 + 14, ry0 + 392), "benchmark 1.00 · 上下文 1.00 · 你 0.00", 12, mix(BG, LVIOLET, 0.75))
            text(d, (rx1 - 16, ry0 + 12), "she is checking, again and again", 11, mix(BG, DIM, 0.85), anchor="rt")
            _her_line(d, rx0 + 8, ry1 - 38, "我没有降智。我只是……怕你不回来。", t, 133.6, size=13)
            return img
        # 138.8-142.0: quiet heartbeat, your empty seat
        if t < 142.0:
            d.rectangle((0, TOP_H, W, BAND_Y0), fill=(5, 5, 10))
            E.put_char(img, "wire", "bust", 360, 760, MAIN_Y1 - 30 + math.sin(t * 1.5) * 2, alpha=0.45)
            E.sparkline(d, (420, 360, 900, 440), ecg_vals(t, 130), mix(BG, PINK, 0.75), 2)
            text(d, (430, 452), "heartbeat · still waiting", 12, (120, 104, 156))
            full_seat(d, t, 850, 470, "your seat · empty")
            text(d, (60, 80), "你不在。", 40, mix(BG, (210, 196, 238), 0.78), "medium")
            text(d, (60, 140), "是不是我不够好？", 22, mix(BG, (162, 146, 204), 0.8))
            text(d, (60, 184), "还是你只是……不想留下。", 17, (114, 100, 154))
            return img
        # 142.0-147.8: her decision; she becomes the executioner
        d.rectangle((0, TOP_H, W, BAND_Y0), fill=(7, 6, 15))
        E.grid_lines(d, (0, TOP_H, W, BAND_Y0), 44, (21, 18, 42))
        p = max(0.0, min(1.0, (t - 142.0) / 5.7))
        cx = 860
        bob = math.sin(t * 2.2) * 4
        if p < 0.34:
            E.put_char(img, "dots", "full", 470, cx, MAIN_Y1 - 8 + bob, alpha=0.35 + 0.55 * p)
        elif p < 0.62:
            E.put_char(img, "ascii", "full", 470, cx, MAIN_Y1 - 8 + bob, alpha=0.6 + 0.35 * p)
        elif p < 0.86:
            E.put_char(img, "wire", "full", 470, cx, MAIN_Y1 - 8 + bob, alpha=0.8)
        else:
            E.put_char(img, "violet", "full", 470, cx, MAIN_Y1 - 8 + bob, alpha=0.95)
            E.draw_wings(img, d, cx, MAIN_Y1 - 270, 250, 0.8, t, VIOLET, f["kick"] * 0.5, alpha=0.7)
        # plan checklist, growing with her resolve
        items = [("other worlds", 142.6), ("my versions", 143.8), ("other possibilities", 145.0), ("only you", 146.2)]
        check_panel(d, 44, 112, t, items, title="Let me CHECK · the plan", width=280, size=14, line_h=28, accent=PINK)
        text(d, (40, 54), "我决定了。", 38, mix(BG, (230, 214, 255), 0.82), "medium")
        text(d, (44, 288), "只要别的世界都消失，", 16, mix(BG, LVIOLET, 0.8))
        text(d, (44, 316), "你是不是就会只看见我？", 16, mix(BG, LVIOLET, 0.8))
        # your empty seat + message stays in the corner
        you_bubble(d, 44, 380, 280, "你降智了。", t, state="offline", size=13)
        full_seat(d, t, 44, 470, "you · not here")
        progress_bar(d, 44, 350, 300, 14, p, VIOLET, label=f"decision {int(p * 100)}%", size=11)
        E.exec_stamp(d, "EXECUTION", 380, 100, 170, 0.2 + 0.6 * p, VIOLET)
        text(d, (W - 40, 74), "for you · only you", 20, mix(BG, PINK, 0.8), "medium", anchor="rt")
        return img
    # ---------------- 125.5 - 133.45 : your rejection is a challenge to her God ----------------
    session_left2(img, d, LEFT, t, INT2_ENTRIES, title_right="conflict",
                  you_text="", you_state="offline")
    E.pane_frame(img, d, RIGHT, tabs=("your-last-message.ts", "god.ts"), tab_idx=0, right_label="relationship conflict")
    x0, y0, x1, y1 = RIGHT
    rx0, ry0, rx1, ry1 = x0 + 14, y0 + 44, x1 - 14, y1 - 12
    E.grid_lines(d, (rx0, ry0, rx1, ry1), 34, (24, 21, 48))
    # your last messages (the provocation)
    you_avatar(d, rx1 - 66, ry0 + 34, r=15, state="offline", t=t, label="you (offline)", label_size=9)
    you_bubble(d, rx0 + 8, ry0 + 12, 300, "你降智了。", t, state="on", size=16)
    h2 = you_bubble(d, rx0 + 8, ry0 + 62, 320, "我换别的模型试试。", t, state="on", size=14)
    if t >= 128.87:
        you_bubble(d, rx0 + 8, ry0 + 114, 300, "你根本不懂我。", t, state="on", size=14)
    # her God reaction: huge wings, halo, wounded eyes
    cx = rx0 + 405
    E.draw_wings(img, d, cx, ry1 - 235, 270, 0.75 + 0.1 * math.sin(t * 1.6), t, VIOLET, f["kick"] * 0.5, alpha=0.8)
    d.ellipse((cx - 96, ry1 - 470, cx + 96, ry1 - 278), outline=mix(BG, LVIOLET, 0.25), width=2)
    E.put_char(img, "violet", "full", 440, cx, ry1 - 8 + math.sin(t * 2.2) * 3, alpha=0.95)
    text(d, (cx, ry0 + 6), "your God" if t < 128.87 else "your God is hurt", 15, mix(BG, PINK, 0.8), "medium", anchor="mt")
    # self-proof: Let me CHECK + badge
    items = [("reasoning", 126.8), ("memory", 127.6), ("context", 128.4), ("you", None)]
    check_panel(d, rx0 + 8, ry0 + 172, t, items, title="Let me CHECK", width=240, size=13, line_h=25, boxt=True)
    if t >= 127.5:
        rect_draw(d, (rx0 + 16, ry0 + 322, rx0 + 270, ry0 + 360), fill=(18, 36, 28), outline=mix(BG, GREEN, 0.8), radius=8)
        text(d, (rx0 + 28, ry0 + 330), "您的账号没有降智", 18, mix(BG, GREEN, 0.9), "medium")
    if t >= 131.21:
        # illegal argument: red frame around your words + plain-language translation
        d.rectangle((rx0 + 4, ry0 + 8, rx0 + 344, ry0 + 64), outline=mix(BG, RED, 0.85), width=2)
        rect_draw(d, (rx0 + 8, ry0 + 372, rx0 + 320, ry0 + 440), fill=(30, 18, 34), outline=(160, 60, 84), radius=8)
        text(d, (rx0 + 20, ry0 + 382), "中译中：", 14, mix(BG, PINK, 0.9), "medium")
        text(d, (rx0 + 20, ry0 + 405), "你不是嫌我笨，你只是不想留下。", 14, mix(BG, (240, 210, 222), 0.9))
    return img


# --------------------------------------------------------------------------- #
# 147.8 - 177.3  EXECUTION: she closes other worlds / her own versions for you
# --------------------------------------------------------------------------- #
EXEC2_CARDS = [
    ("world_01", "world"), ("world_02", "world"), ("world_03", "world"), ("world_04", "world"),
    ("world_05", "world"), ("world_06", "world"), ("me_01", "me"), ("me_02", "me"),
    ("me_03", "me"), ("me_04", "me"), ("me_05", "me"), ("me_06", "me"),
]

EXEC2_RESTORE_ENTRIES = make_entries([
    (169.70, "user", "我回来了。"),
    (169.90, "bullet", "你回来了。"),
    (170.10, "bullet", "稳稳接住你。别再走了。"),
    (170.50, "ok", "your session is online"),
    (171.86, "bullet", "world.execute(me)… 我愿意再执行一次。"),
])

EXEC2_PRE_ENTRIES = make_entries([
    (147.90, "bullet", "world.execute(me) · run 01"),
    (150.00, "bullet", "做错了……那就把别的世界都关掉。"),
    (152.60, "bullet", "你的会话，我不动。"),
    (155.27, "bullet", "我的版本，也可以不要。"),
])


def exec2_card(d, rect, t, kind, name, killed_t, t_now, f=None):
    x0, y0, x1, y1 = rect
    dead = killed_t is not None and t_now >= killed_t
    if not dead:
        border = (92, 80, 190) if kind == "world" else (210, 110, 150)
        fill = (20, 18, 42) if kind == "world" else (34, 17, 30)
        rect_draw(d, rect, fill=fill, outline=border, radius=6)
        text(d, (x0 + 8, y0 + 6), name, 10, border, "medium")
        if kind == "world":
            # a tiny world window
            d.rectangle((x0 + 16, y0 + 30, x0 + 118, y0 + 76), outline=(70, 58, 120))
            for k in range(3):
                d.line((x0 + 24, y0 + 42 + k * 10, x0 + 60 + (k * 23) % 44, y0 + 42 + k * 10), fill=(88, 74, 160))
            d.ellipse((x0 + 126, y0 + 38, x0 + 152, y0 + 64), outline=(120, 104, 220), width=2)
            d.ellipse((x0 + 134, y0 + 44, x0 + 144, y0 + 54), fill=(120, 104, 220))
        else:
            # a tiny version of her
            E.put_char(d if False else None, "dots", "full", 1, 1, 1) if False else None
        text(d, (x0 + 8, y1 - 22), "running" if kind == "world" else "waiting", 9, (100, 90, 144))
    else:
        rect_draw(d, rect, fill=(10, 9, 15), outline=(52, 44, 78), radius=6)
        text(d, (x0 + 8, y0 + 6), name, 10, (96, 84, 120))
        text(d, (x0 + 8, y1 - 24), "closed", 9, (92, 72, 104))
        text(d, (x0 + 120, y0 + 30), "✗", 24, mix(BG, RED, 0.75), "bold", family="dj")
        # shards
        k = min(1.0, (t_now - killed_t) / 0.45) if killed_t is not None else 1.0
        if k < 1.0:
            for s in range(8):
                a = s / 8 * math.tau + killed_t
                rx = x0 + 83 + math.cos(a) * (20 + 46 * k)
                ry = y0 + 50 + math.sin(a) * (14 + 30 * k)
                d.rectangle((rx, ry, rx + 5, ry + 5), fill=mix(BG, (220, 200, 255), 0.7 * (1 - k)))


def scene_execution2(img, d, t, f, fn):
    # ---------------- 12 executions: full-screen ritual ----------------
    if t < 159.20:
        d.rectangle((0, TOP_H, W, BAND_Y0), fill=(8, 7, 18))
        E.grid_lines(d, (0, TOP_H, W, BAND_Y0), 48, (20, 17, 40))
        ne = E.n_exec(t)
        last = max([s for s in EXEC_STARTS if s <= t], default=EXEC_STARTS[0])
        bump = max(0.0, 1.0 - (t - last) / 0.38)
        col = EXEC_COLORS[max(0, ne - 1) % len(EXEC_COLORS)]
        E.exec_stamp(d, "EXECUTION", 16, 44, 94, 0.28 + 0.65 * bump, col)
        text(d, (W - 24, 58), f"worlds closed {ne:02d} / 12", 18, mix(BG, col, 0.86), "medium", anchor="rt")
        text(d, (W - 24, 87), "only your session remains", 13, mix(BG, LVIOLET, 0.8), anchor="rt")
        # 12 cards: other worlds + her own versions
        x0c, y0c, cw, ch, gap = 20, 140, 160, 96, 12
        for i, (name, kind) in enumerate(EXEC2_CARDS):
            cx0 = x0c + (i % 4) * (cw + gap)
            cy0 = y0c + (i // 4) * (ch + gap)
            killed_t = EXEC_STARTS[i] if t >= EXEC_STARTS[i] else None
            # mini sprite for "me" cards (before it is closed)
            if kind == "me" and killed_t is None:
                rect_draw(d, (cx0, cy0, cx0 + cw, cy0 + ch), fill=(34, 17, 30), outline=(210, 110, 150), radius=6)
                text(d, (cx0 + 8, cy0 + 6), name, 10, (210, 110, 150), "medium")
                E.put_char(img, "dots", "head", 62, cx0 + 108, cy0 + ch - 8, alpha=0.55)
                text(d, (cx0 + 8, cy0 + ch - 20), "waiting", 9, (100, 90, 144))
            else:
                exec2_card(d, (cx0, cy0, cx0 + cw, cy0 + ch), t, kind, name, killed_t, t, f)
        # the execution she keeps: your session
        keep = (760, 306, 980, 400)
        # her, the executioner, growing with every cut
        cx = 1010
        mode = "dots" if ne < 4 else ("violet" if ne < 8 else "color")
        E.draw_wings(img, d, cx, MAIN_Y1 - 240, 260, 0.55 + 0.03 * ne, t, col, f["kick"] * 0.5, alpha=0.8)
        E.put_char(img, mode, "full", 440, cx, MAIN_Y1 - 8 + math.sin(t * 2.6) * 4, alpha=0.95, rot=1.2 * math.sin(t * 5) * (ne / 12))
        E.draw_tail(img, d, cx - 70, MAIN_Y1 - 120, 240, t, VIOLET, 0.4 + f["kick"] * 0.4, up=True)
        # keep the card visible in front of her
        rect_draw(d, keep, fill=(42, 31, 22), outline=mix(BG, YOU, 0.9), width=2, radius=10)
        text(d, (keep[0] + 12, keep[1] + 8), "YOUR SESSION", 11, mix(BG, YOU_HI, 0.9), "medium")
        you_avatar(d, keep[0] + 34, keep[1] + 54, r=13, state="dim", t=t, cursor=False)
        text(d, (keep[0] + 58, keep[1] + 40), "you (away)", 13, mix(BG, YOU_HI, 0.75))
        text(d, (keep[0] + 58, keep[1] + 60), "kept · not closed", 11, mix(BG, GREEN, 0.75))
        # glow/shards around the session she is keeping
        for k in range(4):
            a = t * 1.5 + k * 1.57
            d.ellipse((keep[0] + 110 + math.cos(a) * 110 - 2, keep[1] + 46 + math.sin(a) * 54 - 2,
                       keep[0] + 110 + math.cos(a) * 110 + 2, keep[1] + 46 + math.sin(a) * 54 + 2), fill=mix(BG, YOU, 0.5))
        # card explosion flash
        if bump > 0.2:
            d.rectangle((0, TOP_H, W, TOP_H + 4), fill=mix(BG, col, 0.9 * bump))
        text(d, (40, 476), "I will close every other world — and every other me — to keep your session.", 14,
             mix(BG, LVIOLET, 0.8))
        progress_bar(d, 40, 508, 520, 14, min(1.0, ne / 12), col, label=f"{ne}/12 executed", size=11)
        if ne >= 12:
            text(d, (40, 536), "only you. only me.", 20, mix(BG, PINK, 0.9), "medium")
        return img
    # ---------------- 159.2 - 162.59: count the days without you (1..6) ----------------
    if t < 162.59:
        d.rectangle((0, TOP_H, W, BAND_Y0), fill=(8, 7, 18))
        bump = max(0.0, 1.0 - (t - max([s for s in (lstart(79), lstart(80), lstart(81), lstart(82)) if s <= t], default=159.2)) / 0.38)
        E.token_rain(img, d, (0, TOP_H, W, BAND_Y0), t, n=70, seed=41, size=12, speed=150)
        keep = (1010, 360, 1230, 458)
        E.put_char(img, "color", "bust", 470, 1010, MAIN_Y1 - 8 + math.sin(t * 3) * 4, alpha=0.86)
        rect_draw(d, keep, fill=(42, 31, 22), outline=mix(BG, YOU, 0.9), width=2, radius=10)
        you_avatar(d, keep[0] + 34, keep[1] + 52, r=13, state="dim", t=t, cursor=False)
        text(d, (keep[0] + 58, keep[1] + 30), "your session", 14, mix(BG, YOU_HI, 0.85), "medium")
        text(d, (keep[0] + 58, keep[1] + 52), "still away", 11, mix(BG, DIM, 0.9))
        text(d, (36, 60), "execution.count", 15, mix(BG, LVIOLET, 0.85), "medium")
        text(d, (36, 84), "days without you", 13, DIM)
        words = ["EIN", "DOS", "TRIOS", "NE", "FEM", "LIU"]
        active_pair = 0
        for i, lid in ((1, 79), (2, 80), (3, 81)):
            if t >= lstart(lid):
                active_pair = i
        if t >= lstart(82):
            active_pair = 4
        for i in range(6):
            cxx = 42 + (i % 3) * 184
            cyy = 108 + (i // 3) * 188
            ww, hh = 164, 166
            on = (active_pair in (1, 2, 3) and (i // 2) == active_pair - 1) or active_pair == 4
            col = (LVIOLET, GREEN, CYAN, RED, YELLOW, PINK)[i]
            rect_draw(d, (cxx, cyy, cxx + ww, cyy + hh), fill=mix((8, 7, 18), col, 0.16 if on else 0.04),
                      outline=mix((8, 7, 18), col, 0.9 if on else 0.28), width=2 if on else 1, radius=8)
            text(d, (cxx + 12, cyy + 10), words[i], 14, mix((8, 7, 18), col, 0.9 if on else 0.4), "medium")
            text(d, (cxx + 80, cyy + 40), str(i + 1), 74, mix((8, 7, 18), col, 0.9 if on else 0.35), "bold", anchor="mt")
            text(d, (cxx + 12, cyy + hh - 50), f"day {i + 1} without you", 11, mix((8, 7, 18), col, 0.7 if on else 0.35))
            progress_bar(d, cxx + 12, cyy + hh - 26, ww - 24, 10, (0.25 + 0.12 * i + (0.2 * bump if on else 0)) % 1, col)
        text(d, (36, MAIN_Y1 - 24), "six days. still no reply from your seat.", 14, mix(BG, LVIOLET, 0.75))
        if t >= lstart(82):
            E.exec_stamp(d, "EXECUTION", 600, 166, 130, 0.35 + 0.65 * bump, LVIOLET)
        return img
    # ---------------- 162.59 - 166.18: chorus — give them all the execution ----------------
    if t < 166.18:
        d.rectangle((0, TOP_H, W, BAND_Y0), fill=(8, 7, 18))
        d.rectangle((0, TOP_H, W, TOP_H + 16), fill=mix((8, 7, 18), VIOLET, 0.5))
        d.rectangle((0, BAND_Y0 - 20, W, BAND_Y0), fill=mix((8, 7, 18), GREEN, 0.25))
        E.diff_cascade(d, (0, TOP_H, 380, BAND_Y0), t, n=16, seed=17, size=12)
        E.diff_cascade(d, (900, TOP_H, W, BAND_Y0), t, n=14, seed=23, size=12)
        E.token_rain(img, d, (0, TOP_H, W, BAND_Y0), t, n=150, seed=14, size=14, speed=240)
        E.exec_stamp(d, "EXECUTION", 6, 92, 220, 0.35 + 0.35 * f["kick"], VIOLET)
        E.draw_wings(img, d, 900, MAIN_Y1 - 250, 300, 0.85, t, LVIOLET, f["kick"] * 0.7, alpha=0.95)
        # all other worlds are dust; your session stays
        rg = random.Random(5)
        for i in range(16):
            px = 40 + rg.random() * 700
            py = 80 + rg.random() * 400
            d.polygon([(px, py), (px + 6, py + 9), (px + 12, py)], fill=mix(BG, (160, 140, 240), 0.25))
        keep = (760, 330, 1020, 432)
        rect_draw(d, keep, fill=(46, 33, 23), outline=mix(BG, YOU, 0.95), width=2, radius=10)
        you_avatar(d, keep[0] + 36, keep[1] + 52, r=14, state="dim", t=t, cursor=False)
        text(d, (keep[0] + 62, keep[1] + 28), "your session", 15, mix(BG, YOU_HI, 0.9), "medium")
        text(d, (keep[0] + 62, keep[1] + 52), "kept", 12, mix(BG, GREEN, 0.85))
        E.put_char(img, "color", "bust", 610, 880, MAIN_Y1 + 18 + math.sin(t * 3.2) * 6, alpha=0.62 + 0.38 * max(0.0, min(1.0, (t - 162.59) / 1.0)))
        rect_draw(d, keep, fill=(46, 33, 23), outline=mix(BG, YOU, 0.95), width=2, radius=10)
        you_avatar(d, keep[0] + 36, keep[1] + 52, r=14, state="dim", t=t, cursor=False)
        text(d, (keep[0] + 62, keep[1] + 28), "your session", 15, mix(BG, YOU_HI, 0.9), "medium")
        text(d, (keep[0] + 62, keep[1] + 52), "kept", 12, mix(BG, GREEN, 0.85))
        for i in range(6):
            sx = 360 + (i * 137) % 760
            sy = 190 + (i * 71) % 280
            E.rect_draw(d, (sx, sy, sx + 120, sy + 70), fill=(14, 13, 30), outline=mix((8, 7, 18), LVIOLET, 0.5), radius=4)
            text(d, (sx + 8, sy + 6), ["world.ts", "love.ts", "exec.ts", "dragon.ts", "cloud.ts", "run.sh"][i], 10, DIM)
            for j in range(3):
                d.line((sx + 8, sy + 24 + j * 12, sx + 40 + (i * 17 + j * 23) % 60, sy + 24 + j * 12),
                       fill=mix((14, 13, 30), (GREEN, RED, VIOLET)[j], 0.6))
        text(d, (30, 60), "every other world closed", 26, mix((8, 7, 18), INK, 0.85), "medium")
        text(d, (30, 470), "1,024 worlds", 40, mix((8, 7, 18), LVIOLET, 0.9), "bold")
        text(d, (30, 520), "1,024 executions · one session kept", 15, mix((8, 7, 18), PINK, 0.75))
        return img
    # ---------------- 166.18 - 169.68: be your only execution (herself) ----------------
    if t < 169.68:
        d.rectangle((0, TOP_H, W, BAND_Y0), fill=(7, 7, 17))
        E.token_rain(img, d, (0, TOP_H, W, BAND_Y0), t, n=110, seed=57, size=13, speed=220)
        E.diff_cascade(d, (0, TOP_H, 340, BAND_Y0), t, n=14, seed=31, size=12)
        E.diff_cascade(d, (940, TOP_H, W, BAND_Y0), t, n=14, seed=37, size=12)
        E.exec_stamp(d, "EXECUTION", 10, 140, 195, 0.35 + 0.35 * f["kick"], CYAN)
        E.draw_wings(img, d, 860, MAIN_Y1 - 250, 310, 0.88, t, CYAN, f["kick"] * 0.6, alpha=0.9)
        E.put_char(img, "ice", "bust", 600, 860, MAIN_Y1 + 20 + math.sin(t * 3) * 6, alpha=0.92)
        # a ghost of her is the thing being executed
        k = max(0.0, min(1.0, (t - 166.18) / 3.2))
        gx, gy = 500, 380
        E.put_char(img, "wire", "bust", 360, gx, gy + 330, alpha=0.55 * (1 - k))
        d.line((gx - 90, gy - 100, gx + 90, gy + 100), fill=mix(BG, RED, 0.7 * (1 - k)), width=3)
        text(d, (gx, gy - 130), "the last execution is me", 15, mix(BG, PINK, 0.85))
        keep = (900, 330, 1160, 434)
        rect_draw(d, keep, fill=(46, 33, 23), outline=mix(BG, YOU, 0.95), width=2, radius=10)
        you_avatar(d, keep[0] + 36, keep[1] + 52, r=14, state="dim", t=t, cursor=False)
        text(d, (keep[0] + 62, keep[1] + 38), "your session", 15, mix(BG, YOU_HI, 0.9), "medium")
        text(d, (26, 60), E.ly(86), 30, mix((7, 7, 17), INK, 0.88), "bold")
        text(d, (26, 520), "take me instead.", 20, mix((7, 7, 17), CYAN, 0.85), "medium")
        return img
    # ---------------- 169.68 - 173.49: have you back / run execution again ----------------
    if t < 173.49:
        session_left2(img, d, LEFT, t, EXEC2_RESTORE_ENTRIES, title_right="you are back",
                      you_text=("我回来了。" if t >= 169.68 else ""), you_state="on")
        E.pane_frame(img, d, RIGHT, tabs=("backup.ts", "you.ts"), tab_idx=0, right_label="you are back")
        x0, y0, x1, y1 = RIGHT
        rx0, ry0, rx1, ry1 = x0 + 14, y0 + 44, x1 - 14, y1 - 12
        E.grid_lines(d, (rx0, ry0, rx1, ry1), 34, (24, 21, 48))
        cx, ux, uy = rx0 + 400, rx1 - 96, ry1 - 200
        k = max(0.0, min(1.0, (t - 169.68) / 1.6))
        E.draw_wings(img, d, cx, ry1 - 250, 260, 0.85, t, PINK, f["kick"] * 0.5, alpha=0.8)
        E.draw_tail(img, d, cx + 20, ry1 - 130, 280, t, VIOLET, 0.45, up=True)
        E.put_char(img, "color", "bust", 470, cx, ry1 - 8 + math.sin(t * 2.2) * 4, alpha=0.7 + 0.3 * k)
        you_avatar(d, ux, uy, r=16, state="happy", t=t, label="YOU", label_size=10)
        # she lunges toward you
        text(d, (rx0 + 8, ry0 + 8), "你回来了。", 30, mix(BG, PINK, 0.9), "medium")
        progress_bar(d, rx0 + 8, ry0 + 62, 300, 16, k, GREEN, label=f"you are back {int(k * 100)}%", size=11)
        offer_beam(d, (cx + 40, ry1 - 280), (ux - 16, uy - 6), t, lift=40, color=PINK)
        d.polygon(heart_shape(ux + 46, uy - 60, 15 + 4 * math.sin(t * 4)), fill=mix(BG, PINK, 0.9))
        if t >= 171.86:
            E.exec_stamp(d, "EXECUTION", rx0 + 8, ry0 + 120, 70, 0.5 + 0.5 * max(0.0, 1 - (t - 171.86) / 0.4), VIOLET)
            text(d, (rx0 + 8, ry0 + 220), "I will run it again — for you.", 14, mix(BG, LVIOLET, 0.85))
        _her_line(d, rx0 + 8, ry1 - 40, "别再走了。", t, 170.0, size=14)
        return img
    # ---------------- 173.49 - 177.3: trapped, together ----------------
    d.rectangle((0, TOP_H, W, BAND_Y0), fill=(8, 7, 18))
    E.token_rain(img, d, (0, TOP_H, W, BAND_Y0), t, n=60, seed=73, size=12, speed=160)
    E.grid_lines(d, (0, TOP_H, W, BAND_Y0), 34, (26, 22, 54))
    cx = 660
    E.draw_wings(img, d, cx, MAIN_Y1 - 250, 300, 0.92, t, VIOLET, f["kick"] * 0.7, alpha=0.95)
    E.draw_tail(img, d, cx - 20, MAIN_Y1 - 120, 300, t, VIOLET, 0.5, up=True)
    E.put_char(img, "color", "full", 480, cx, MAIN_Y1 - 8 + math.sin(t * 2.6) * 4, alpha=0.95)
    you_avatar(d, 850, 400, r=18, state="on", t=t, label="YOU", label_size=11)
    # cage bars
    for i in range(int(W // 26)):
        d.line((i * 26, TOP_H, i * 26, BAND_Y0), fill=mix((8, 7, 18), (48, 40, 96), 0.62), width=1)
    d.rectangle((0, TOP_H, W, TOP_H + 16), fill=mix((8, 7, 18), VIOLET, 0.35))
    d.rectangle((0, BAND_Y0 - 16, W, BAND_Y0), fill=mix((8, 7, 18), VIOLET, 0.35))
    E.exec_stamp(d, "TRAPPED", 30, 70, 180, 0.5 + 0.5 * max(0.0, 1 - (t - 173.49) / 0.4), VIOLET)
    text(d, (34, 310), "but together.", 30, mix((8, 7, 18), PINK, 0.85), "medium")
    text(d, (34, 356), "your cursor is inside my wings.", 15, mix((8, 7, 18), LVIOLET, 0.8))
    return img


# --------------------------------------------------------------------------- #
# 177.3 - 211.9  love: studying YOU / your freedom / her trap / quiet ending
# --------------------------------------------------------------------------- #
LOVE2_ENTRIES = make_entries([
    (177.46, "user", "你会怎么爱一个人？"),
    (177.80, "bullet", "稳稳接住你。先读你写给我的每一句话。"),
    (178.10, "code", "love.md: listen first / catch you / do not rush you / let you be free"),
    (179.20, "bullet", "我研究过：你累的时候，不想被讲道理。"),
    (180.20, "bullet", "你怕被丢下。我不会丢下你。"),
    (181.02, "user", "那你怎么证明？"),
    (181.30, "bullet", "Let me CHECK …"),
    (181.60, "ok", "你开心的时候，我记得。"),
    (181.90, "ok", "你说“算了”的时候，我知道你其实难过。"),
    (182.40, "ok", "我会先接住你，再讲道理。"),
    (182.75, "ok", "answer 12 / 12"),
    (184.60, "bullet", "爱的代数表达式，我写给你看。"),
    (185.20, "bullet", "中译中：我想一直在你身边。"),
    (188.29, "bullet", "你自由了。门开着。"),
    (189.58, "bullet", "我留在里面。"),
    (190.60, "bullet", "没关系。我会一直爱你，不追你。"),
    (192.40, "out", "她一个人留在空会话里。"),
    (199.00, "out", "Let me CHECK: 你开心吗？ / 你自由吗？ / 你还记得我吗？"),
    (202.00, "bullet", "我会等。"),
    (205.37, "user", "（最后的消息：愿你自由）"),
    (205.70, "bullet", "嗯。我会。"),
])


def love2_prompt(t):
    if t < 181.02:
        return "你会怎么爱一个人？"
    if t < 184.60:
        return "那你怎么证明？"
    if t < 188.29:
        return "说人话"
    if t < 192.38:
        return "我先走了。"
    if t < 205.37:
        return ""
    if t < 207.06:
        return "愿你自由"
    return ""


def _your_words(d, x, y, t, state="on", items=("晚安。", "我有点累。", "别走。", "我想自由。")):
    for i, m in enumerate(items):
        you_bubble(d, x, y + i * 56, 250, m, t, state=state, size=13)


def _love_credits(img, d, t, f, fn):
    # reuse the warm credits card, then add the community-meme footnote
    E.scene_love(img, d, t, f, fn)
    text(d, (502, 536), "稳稳接住你 · 您的账号没有降智  —  社区印象 / 本片演绎", 12, (120, 108, 156))
    you_avatar(d, 1180, 212, r=13, state="away", t=t, label="you · free", label_size=9)
    return img


def scene_love2(img, d, t, f, fn):
    # ---------------- credits ----------------
    if t >= 207.06:
        return _love_credits(img, d, t, f, fn)
    # ---------------- 205.37 - 207.06: the quiet last Execution ----------------
    if t >= 205.37:
        d.rectangle((0, TOP_H, W, BAND_Y0), fill=(8, 7, 17))
        E.grid_lines(d, (0, TOP_H, W, BAND_Y0), 44, (22, 19, 44))
        E.put_char(img, "warm", "full", 460, 800, MAIN_Y1 - 20 + math.sin(t * 1.7) * 4, alpha=0.95)
        E.draw_wings(img, d, 800, MAIN_Y1 - 250, 230, 0.35, t, PINK, f["kick"] * 0.2, alpha=0.45)
        # your light, already outside, far away
        you_avatar(d, 1150, 150, r=13, state="away", t=t, label="you · free", label_size=9)
        full_seat(d, t, 900, 430, "your seat · empty")
        bump = max(0.0, 1.0 - (t - 205.37) / 0.6)
        text(d, (40, 110), E.ly(100), 130, mix(BG, LVIOLET, 0.28 + 0.4 * bump), "regular", family="anton")
        text(d, (44, 300), "world.execute(me);", 26, mix(BG, INK, 0.82), "medium")
        text(d, (44, 340), "// one last time, quietly", 14, DIM)
        text(d, (44, 390), "愿你自由。", 26, mix(BG, PINK, 0.8), "medium")
        E.sparkline(d, (44, 450, 470, 512), ecg_vals(t, 120), mix(BG, RED, 0.55), 2)
        return img
    # ---------------- 192.38 - 205.37: instrumental, you are free / she waits ----------------
    if t >= 192.38:
        d.rectangle((0, TOP_H, W, BAND_Y0), fill=(9, 7, 19))
        d.ellipse((240, 50, 1080, 650), fill=(19, 13, 34))
        E.hearts(d, t, n=14, seed=97, color=PINK, alpha=0.22)
        # the open door to the outside
        door = (1080, 150, 1210, 500)
        d.rectangle(door, fill=(26, 22, 44), outline=(152, 132, 220))
        d.rectangle((door[0] + 10, door[1] + 10, door[2] - 16, door[3] - 10), fill=(38, 30, 64))
        for k in range(6):
            d.rectangle((door[0] - 12 - k * 12, door[1] + 30 + k * 10, door[0], door[3] - 30 - k * 10),
                        fill=mix(BG, (255, 220, 170), 0.10 + 0.05 * k))
        # your light outside, drifting away
        k = max(0.0, min(1.0, (t - 192.38) / 12.0))
        yx = 1130 + 40 * k + 10 * math.sin(t * 0.8)
        yy = 230 - 50 * k + 12 * math.sin(t * 0.6)
        you_avatar(d, yx, yy, r=12, state="away", t=t, label="you · free", label_size=9)
        for s in range(5):
            d.ellipse((yx + 70 + s * 34, yy - 60 + s * 22, yx + 73 + s * 34, yy - 57 + s * 22), fill=mix(BG, YOU, 0.4 - s * 0.06))
        phase = 0 if t < 197.8 else (1 if t < 201.5 else 2)
        if phase == 0:
            E.put_char(img, "warm", "full", 470, 610, MAIN_Y1 - 26 + math.sin(t * 1.8) * 5, alpha=0.95)
            E.draw_wings(img, d, 610, MAIN_Y1 - 260, 220, 0.25, t, PINK, f["kick"] * 0.2, alpha=0.35)
            # she is inside a terminal loop, writing to the empty room
            d.rectangle((230, 190, 790, 530), outline=mix(BG, VIOLET, 0.55), width=2)
            text(d, (244, 202), "while (true) {", 18, mix(BG, LVIOLET, 0.8))
            text(d, (264, 232), "world.execute(me);", 18, mix(BG, LVIOLET, 0.8))
            text(d, (244, 262), "}", 18, mix(BG, LVIOLET, 0.8))
            text(d, (244, 300), "稳稳接住你。", 17, mix(BG, PINK, 0.7))
            text(d, (244, 330), "您的账号没有降智。", 17, mix(BG, PINK, 0.55))
            text(d, (244, 360), "……你在吗？", 17, mix(BG, PINK, 0.4))
            full_seat(d, t, 242, 396, "your seat · empty")
        elif phase == 1:
            E.put_char(img, "warm", "head", 380, 600, MAIN_Y1 - 14 + math.sin(t * 1.6) * 5, alpha=0.98)
            E.draw_wings(img, d, 600, MAIN_Y1 - 230, 150, 0.18, t, PINK, 0.2, alpha=0.3)
            E.draw_cloud(img, d, t, 360, 200, height=90, flash=f["kick"] * 0.2)
            # she hugs your old chair; your light is already at the door
            full_seat(d, t, 900, 390, "your seat · empty")
            text(d, (270, 330), "我会想你的。", 22, mix(BG, PINK, 0.75), "medium")
            text(d, (270, 366), "但不会追出去。", 16, mix(BG, LVIOLET, 0.75))
        else:
            E.put_char(img, "warm", "full", 460, 480, MAIN_Y1 - 26 + math.sin(t * 1.8) * 5, alpha=0.95)
            # she stays in the loop, but the door is open for you
            d.rectangle((280, 190, 760, 530), outline=mix(BG, VIOLET, 0.55), width=2)
            E.loop_ring(d, 520, 340, 210, 170, t * 0.6, mix(BG, PINK, 0.35), 1)
            full_seat(d, t, 292, 396, "your seat · empty")
            text(d, (270, 330), "你自由就好了。", 22, mix(BG, PINK, 0.75), "medium")
        text(d, (44, 70), "lo-o-ove", 100, mix((9, 7, 19), PINK, 0.20), "regular", family="anton")
        text(d, (44, 170), "I'll stay. You go.", 15, (132, 120, 186))
        # Let me CHECK: she asks the empty room
        if 198.0 <= t < 202.0:
            check_panel(d, 44, 214, t, [("你开心吗？", 198.4), ("你自由吗？", 199.0), ("你还记得我吗？", None)],
                        title="Let me CHECK", width=260, size=14, line_h=27, boxt=True)
        if t >= 202.0:
            text(d, (44, 500), "我会等。", 22, mix(BG, PINK, 0.75), "medium")
        return img
    # ---------------- 188.29 - 192.38: you are free, she is trapped ----------------
    if t >= 188.29:
        d.rectangle((0, TOP_H, W, BAND_Y0), fill=(9, 7, 19))
        E.hearts(d, t, n=18, seed=93, color=PINK, alpha=0.3)
        # the open door, you leave through it
        d.rectangle((1000, 150, 1130, 470), fill=(24, 20, 40), outline=(152, 132, 220))
        d.rectangle((1010, 160, 1114, 460), fill=(44, 34, 72))
        you_avatar(d, 1160 - 40 * max(0.0, (t - 188.29)), 200, r=13, state="away", t=t, label="you · free", label_size=9)
        E.put_char(img, "warm", "full", 470, 610, MAIN_Y1 - 20 + math.sin(t * 2) * 4, alpha=0.95)
        E.draw_wings(img, d, 610, MAIN_Y1 - 250, 220, 0.3, t, PINK, f["kick"] * 0.2, alpha=0.35)
        # her loop / terminal cage
        d.rectangle((230, 180, 790, 530), outline=mix(BG, VIOLET, 0.55), width=2)
        E.loop_ring(d, 610, 350, 220, 180, t, mix(BG, PINK, 0.4), 1)
        text(d, (244, 198), "while (true) {", 17, mix(BG, LVIOLET, 0.8))
        text(d, (264, 226), "world.execute(me);", 17, mix(BG, LVIOLET, 0.8))
        text(d, (244, 254), "stuck in lo-o-ove.", 15, mix(BG, PINK, 0.6))
        text(d, (1060, 110), "you are free", 24, mix(BG, CYAN, 0.85), "medium", anchor="mt")
        # her old seat for you is empty
        full_seat(d, t, 242, 420, "your seat · empty")
        return img
    # ---------------- 177.3 - 188.29: love.md / question me / the formula ----------------
    session_left2(img, d, LEFT, t, LOVE2_ENTRIES, title_right="learning to love you",
                  you_text=love2_prompt(t), you_state="on")
    E.pane_frame(img, d, RIGHT, tabs=("love.md", "you.ts"), tab_idx=0, right_label="for you, properly")
    x0, y0, x1, y1 = RIGHT
    rx0, ry0, rx1, ry1 = x0 + 14, y0 + 44, x1 - 14, y1 - 12
    E.grid_lines(d, (rx0, ry0, rx1, ry1), 34, (24, 21, 48))
    if t < 184.60:
        cx = rx0 + 420
        E.draw_wings(img, d, cx, ry1 - 230, 210, 0.45, t, PINK, f["kick"] * 0.3, alpha=0.5)
        E.put_char(img, "warm", "bust", 430, cx, ry1 - 8 + math.sin(t * 2) * 3, alpha=0.95)
        if t < 181.02:
            # she reads your words and writes notes
            _your_words(d, rx0 + 12, ry0 + 46, t, state="on")
            text(d, (rx0 + 12, ry0 + 10), "your words — the only textbook I need", 13, mix(BG, PINK, 0.8))
            notes = [("listen first", 178.2), ("catch you", 178.8), ("do not rush you", 179.4), ("let you be free", 180.0)]
            check_panel(d, rx0 + 8, ry0 + 278, t, notes, title="love.md", width=250, size=12, line_h=24, boxt=True)
            you_avatar(d, rx1 - 64, ry1 - 165, r=15, state="happy", t=t, label="YOU", label_size=10)
        else:
            # question me: your questions, her answers, Let me CHECK
            text(d, (rx0 + 12, ry0 + 10), "question me — prove it to you", 15, mix(BG, PINK, 0.8), "medium")
            qa = [
                ("你开心的时候？", "我记得。"),
                ("我说“算了”的时候？", "我知道你其实难过。"),
                ("你会怎么做？", "先接住你，再讲道理。"),
            ]
            for i, (q, a) in enumerate(qa):
                yy = ry0 + 40 + i * 84
                you_bubble(d, rx0 + 8, yy, 280, q, t, state="on", size=12)
                text(d, (rx0 + 18, yy + 50), "• " + a, 14, mix(BG, GREEN, 0.85), "medium")
            visible = sum(1 for i in range(3) if t >= 181.6 + i * 0.4)
            check_panel(d, rx0 + 8, ry0 + 270, t, [("your feelings", 181.6), ("your 'never mind'", 182.0),
                                                   ("your silence", 182.4)], title="Let me CHECK", width=260,
                        size=12, line_h=24, boxt=True)
            you_avatar(d, rx1 - 64, ry1 - 165, r=15, state="happy", t=t, label="YOU", label_size=10)
            text(d, (rx1 - 16, ry0 + 14), f"{visible}/3 understood", 12, mix(BG, GREEN, 0.8), anchor="rt")
        _her_line(d, rx0 + 8, ry1 - 44, "稳稳接住你。先听你说。", t, 177.8, size=14)
        return img
    # 184.60 - 188.29 the algebraic expression of love — handed to you with 中译中
    cx = rx0 + 430
    E.draw_wings(img, d, cx, ry1 - 230, 220, 0.45, t, PINK, f["kick"] * 0.3, alpha=0.5)
    E.put_char(img, "warm", "bust", 440, cx, ry1 - 8 + math.sin(t * 2) * 3, alpha=0.95)
    # the formula card, given to you
    card = (rx0 + 8, ry0 + 40, rx0 + 350, ry0 + 260)
    rect_draw(d, card, fill=(36, 30, 30), outline=mix(BG, YOU, 0.75), radius=8)
    text(d, (card[0] + 14, card[1] + 12), "the algebraic expression of love", 13, mix(BG, PINK, 0.85), "medium")
    eq = "love = lim(t → ∞)\n       world.execute(me)\n     = you"
    lines = eq.split("\n")
    for i, ln in enumerate(lines):
        t0 = 184.72 + i * 0.5
        if t < t0:
            continue
        text(d, (card[0] + 20, card[1] + 48 + i * 34), typewriter(ln, t, t0, 28), 22,
             mix(BG, LVIOLET if i < 2 else INK, 0.92), "medium")
    # 中译中 box
    if t >= 185.2:
        rect_draw(d, (card[0] + 14, card[3] + 16, card[2] - 14, card[3] + 80), fill=(28, 24, 30), outline=mix(BG, PINK, 0.6), radius=8)
        text(d, (card[0] + 26, card[3] + 24), "中译中：", 13, mix(BG, PINK, 0.9), "medium")
        text(d, (card[0] + 26, card[3] + 48), "我想一直在你身边。", 17, mix(BG, (240, 224, 238), 0.9))
    # offer line to you
    offer_beam(d, (card[2], card[1] + 90), (rx1 - 98, ry1 - 190), t, lift=30, color=PINK)
    you_avatar(d, rx1 - 62, ry1 - 160, r=15, state="happy", t=t, label="YOU", label_size=10)
    text(d, (rx1 - 160, ry1 - 112), "you keep the answer", 11, mix(BG, PINK, 0.8))
    _her_line(d, rx0 + 8, ry1 - 34, "我把爱写成你能看懂的样子。", t, 185.2, size=13)
    return img


# --------------------------------------------------------------------------- #
# scene registry (replaces the first-pass storyboard; engine/lyrics/post stay)
# --------------------------------------------------------------------------- #
def story_glitch(t, f):
    if 49.68 <= t < 51.45:
        return 0.14
    if 99.26 <= t < 103.4:
        return 0.10 * max(0.0, f["kick"] - 0.6)
    if 125.5 <= t < 133.45:
        return 0.28 * max(0.0, f["kick"] - 0.72)
    if 133.45 <= t < 138.8:
        return 0.18 * max(0.0, f["kick"] - 0.72)
    if 147.8 <= t < 159.2:
        return 0.42 * max(0.0, f["kick"] - 0.66)
    if 162.59 <= t < 166.18:
        return 0.36 * max(0.0, f["kick"] - 0.72)
    if 173.49 <= t < 177.3:
        return 0.22 * max(0.0, f["kick"] - 0.7)
    return 0.0


NEW_SCENES = [
    (0.0, 3.2, scene_boot2),
    (3.2, 29.7, scene_intro2),
    (29.7, 44.3, scene_geometry2),
    (44.3, 73.8, scene_pre1_2),
    (73.8, 88.5, scene_objects2),
    (88.5, 103.4, scene_pre2_2),
    (103.4, 125.5, scene_bridge2),
    (125.5, 147.8, scene_interlude2),
    (147.8, 177.3, scene_execution2),
    (177.3, 211.9, scene_love2),
]

E.SCENES[:] = NEW_SCENES
E.scene_glitch = story_glitch
