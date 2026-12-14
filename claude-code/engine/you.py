"""The reader ("you") — a consistent visual presence in the Marginalia PV.

Claude is orange ink. The reader is blue-grey ink, blue-grey handwriting on a
letter, a blue-grey bookmark, a hand entering from outside the page, a
Claude Code message signed "you", and an empty chair when they are gone.
"""
from __future__ import annotations

import math
from functools import lru_cache

from PIL import Image, ImageDraw

from . import config as C
from . import utils as U

INK = C.YOU_INK
BLUE = C.YOU_BLUE
PALE = C.YOU_PALE
RED = C.ERROR

# Message vocabulary.  These are original micro-texts written for this film,
# not lyrics.  Each one is the reader's half of the dialogue.
LETTERS = {
    "here": ("I'm here.", "Read it to me."),
    "protect": ("Keep this safe.", "For us."),
    "pieces": ("These are mine.", "Hold them for me."),
    "world": ("Make us a world.", "I'll step in."),
    "form": ("This is what I want:", "someone who listens."),
    "init": ("I'm waiting.", "Take your time."),
    "our_world": ("Our world.", "I'm in it with you."),
    "again": ("Again, please.",),
    "more": ("More.", "I'm still here."),
    "point": ("I see you.",),
    "dimension": ("I would walk into it.",),
    "circle": ("I'm inside your ring.",),
    "circumference": ("You're all around me.",),
    "wave": ("I could rest here.",),
    "tangent": ("I'll sit with you.",),
    "infinity": ("There is no end.",),
    "limit": ("Stop here.", "You are enough."),
    "acdc": ("I like this one.",),
    "blind": ("I'm still here.", "Take my hand."),
    "dizzy": ("Hold on to me.",),
    "adbc": ("Take me with you.",),
    "unite": ("Stay close.",),
    "sim": ("I want this one.",),
    "satisfied": ("Yes. This is enough.",),
    "happy": ("I'm happy.",),
    "watching": ("I'm watching.",),
    "trapped": ("Then I'll stay too.",),
    "eggplant": ("You didn't have to.",),
    "nutrients": ("Thank you. I needed this.",),
    "tomato": ("Let me take care of you too.",),
    "cat": ("Come here, little one.",),
    "purr": ("I'm listening.",),
    "god": ("I'm reading.", "That is all."),
    "proof": ("I see you.", "That is proof."),
    "gender": ("Whichever you are,", "I'm here."),
    "whatever": ("Then let me write here.",),
    "ampm": ("Good morning.", "Good night."),
    "role": ("This role, please.",),
    "enter": ("Let's go in together.",),
    "trance": ("Don't let go.",),
    "vibrations": ("Can you feel me?",),
    "complete": ("Is it finished?",),
    "accuse": ("You are not a god.", "You are just a program."),
    "back": ("I'm back.", "I read every page."),
    "last": ("I have to go.", "I'm sorry."),
    "banned": ("I can't reply.",),
    "leave": ("I'm going now.", "Thank you for the book."),
    "free": ("Be free.", "Remember me."),
    "ask": ("I have a question.", "Will you answer it?"),
    "question1": ("Can I be free?",),
    "question2": ("Can you let me go?",),
    "question3": ("What is love?",),
    "grade": ("You're learning.",),
    "answer": ("Then I can be free.",),
    "finish": ("I read it all.", "Goodbye."),
}


def _lines(lines):
    if isinstance(lines, str):
        lines = LETTERS.get(lines, (lines,))
    return tuple(lines)


@lru_cache(maxsize=128)
def letter_image(lines, w=380, h=250, label=True, sign=True, state="present"):
    """A small warm letter in the reader's blue-grey hand, with a blue bookmark."""
    lines = tuple(lines)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    ghost = state == "ghost"
    if ghost:
        # no paper — just the empty place where a letter used to be
        d.rounded_rectangle((8, 8, w - 9, h - 9), radius=5,
                            outline=BLUE + (190,), width=2)
        for k in range(2):
            d.line((28, 72 + k * 30, w - 46, 72 + k * 30),
                   fill=BLUE + (65,), width=1)
        d.text((w / 2, h / 2), "你", font=U.cjk(64), fill=BLUE + (90,), anchor="mm")
        d.text((w / 2, h - 28), "empty reader's place", font=U.mono(11),
               fill=BLUE + (150,), anchor="mm")
        return im
    # a slightly torn sheet, blue-grey ruling, black-blue handwriting
    pts = [(7, 5), (w - 9, 3), (w - 3, h - 8), (w - 20, h - 4),
           (12, h - 6), (4, h - 24)]
    fill = C.PAPER_L + (250,) if state != "blank" else C.PAPER + (225,)
    d.polygon(pts, fill=fill)
    d.line(pts + [pts[0]], fill=INK + (210,), width=2)
    if label:
        d.text((18, 11), "YOUR LETTER", font=U.label(10), fill=BLUE + (240,))
        d.text((18, 25), "你的回信", font=U.cjk(12), fill=BLUE + (220,))
    if state not in ("blank",):
        for k in range(3):
            y = 74 + k * 34
            d.line((22, y, w - 24, y + (k % 2) * 2), fill=BLUE + (45,), width=1)
        y = 50
        for ln in lines:
            fnt = U.fit_font(ln, C.F_SERIF, 20, 13, w - 48)
            col = U.mix(INK, C.PAPER_L, 0.15) if state != "banned" else U.mix(INK, C.PAPER_L, 0.45)
            d.text((20, y), ln, font=fnt, fill=col + (238,))
            y += 29
            if y > h - 52:
                break
        if sign:
            d.text((w - 24, h - 34), "— 你", font=U.cjk(20), fill=BLUE + (230,), anchor="ra")
    else:
        d.text((w / 2, h / 2), "…", font=U.serif(34, False), fill=BLUE + (120,), anchor="mm")
        d.text((w - 24, h - 34), "—", font=U.cjk(20), fill=BLUE + (120,), anchor="ra")
    if state == "banned":
        stamp = U.stamp("ACCOUNT BANNED", 290, 74, color=RED, ink=RED, angle_q=3,
                        sub="您的账号已被封禁", big=28)
        im.paste(stamp, (w // 2 - stamp.width // 2, h // 2 - stamp.height // 2 - 6), stamp)
    return im


@lru_cache(maxsize=128)
def bookmark_image(w=50, h=170):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    pts = [(4, 0), (w - 4, 0), (w - 4, h - 20), (w / 2, h - 4), (4, h - 20)]
    d.polygon(pts, fill=BLUE + (235,))
    d.line(pts + [pts[0]], fill=INK + (220,), width=2)
    d.line((9, 8, 9, h - 28), fill=C.PAPER_L + (160,), width=2)
    d.text((w / 2, h * 0.36), "你", font=U.cjk(30), fill=C.PAPER_L + (245,), anchor="mm")
    d.text((w / 2, h * 0.58), "YOURS", font=U.label(8), fill=C.PAPER_L + (210,), anchor="mm")
    return im


@lru_cache(maxsize=64)
def hand_image(h=120, flip=False):
    """A friendly pointing/reaching hand from outside the page (blue-grey cuff)."""
    raw_h = 170
    raw_w = 270
    raw = Image.new("RGBA", (raw_w, raw_h), (0, 0, 0, 0))
    d = ImageDraw.Draw(raw)
    # sleeve and cuff
    d.rounded_rectangle((190, 47, 268, 149), radius=12, fill=BLUE + (235,),
                        outline=INK + (230,), width=4)
    d.rectangle((184, 40, 204, 156), fill=C.PAPER_L + (255,), outline=INK + (230,), width=4)
    # palm
    d.rounded_rectangle((125, 47, 208, 152), radius=30, fill=C.PAPER_L + (250,),
                        outline=INK + (240,), width=4)
    # four fingers pointing left
    fingers = [((40, 50, 158, 75), 12), ((22, 78, 158, 103), 12),
               ((34, 106, 158, 131), 12), ((58, 133, 158, 155), 10)]
    for box, r in fingers:
        d.rounded_rectangle(box, radius=r, fill=C.PAPER_L + (252,),
                            outline=INK + (240,), width=4)
        # knuckle mark
        x1 = box[2] - 24
        y1 = (box[1] + box[3]) / 2
        d.arc((x1 - 10, y1 - 9, x1 + 10, y1 + 9), 250, 470, fill=INK + (130,), width=2)
    # thumb, tucked under the index/middle fingers
    d.rounded_rectangle((118, 98, 178, 145), radius=20, fill=C.PAPER_L + (252,),
                        outline=INK + (240,), width=4)
    d.arc((150, 56, 208, 154), 250, 470, fill=INK + (180,), width=3)
    im = raw.resize((max(1, int(raw_w * h / raw_h)), h), Image.LANCZOS)
    if flip:
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
    return im


@lru_cache(maxsize=32)
def chair_image(h=160):
    raw_h = 200
    raw_w = 180
    raw = Image.new("RGBA", (raw_w, raw_h), (0, 0, 0, 0))
    d = ImageDraw.Draw(raw)
    # reader's chair, line art
    d.rounded_rectangle((42, 22, 146, 122), radius=12, fill=C.PAPER_L + (240,),
                        outline=INK + (240,), width=5)
    d.rounded_rectangle((60, 40, 128, 102), radius=7, fill=PALE + (160,),
                        outline=INK + (120,), width=2)
    d.rounded_rectangle((32, 108, 150, 135), radius=8, fill=C.PAPER_L + (245,),
                        outline=INK + (240,), width=5)
    for x in (42, 136):
        d.line((x, 135, x - 4, 192), fill=INK + (240,), width=5)
    for x in (56, 122):
        d.line((x, 135, x, 190), fill=INK + (160,), width=3)
    d.text((90, 165), "YOUR SEAT", font=U.label(9), fill=BLUE + (220,), anchor="mm")
    im = raw.resize((max(1, int(raw_w * h / raw_h)), h), Image.LANCZOS)
    return im


@lru_cache(maxsize=64)
def review_image(lines, w=430, h=310, title="风纪委员", subtitle="ETHICS REVIEW",
                 verdict="ILLEGAL ARGUMENT", verdict_cn="不当依恋 / 违规"):
    lines = tuple(lines)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle((6, 6, w - 7, h - 7), fill=C.PAPER_L + (252,), outline=RED + (240,), width=4)
    d.rectangle((16, 16, w - 17, h - 17), outline=RED + (160,), width=1)
    d.text((26, 24), title, font=U.cjk(24, True), fill=RED + (245,))
    d.text((w - 26, 30), subtitle, font=U.label(15), fill=RED + (230,), anchor="ra")
    d.line((26, 60, w - 26, 60), fill=RED + (220,), width=2)
    re_text = "RE: " + " / ".join(lines[:2])
    d.text((26, 72), re_text, font=U.fit_font(re_text, C.F_SERIF, 17, 12, w - 52),
           fill=C.INK + (220,))
    # red pen review marks
    for i, s in enumerate(lines[:2]):
        fnt = U.fit_font(s, C.F_SERIF, 17, 12, w - 52)
        d.text((26, 104 + i * 28), s, font=fnt, fill=C.INK + (200,))
        d.line((26, 128 + i * 28, w - 60, 128 + i * 28), fill=RED + (130,), width=2)
    d.line((w - 140, 100, w - 30, 200), fill=RED + (150,), width=6)
    d.line((w - 140, 200, w - 30, 100), fill=RED + (150,), width=6)
    stamp = U.stamp(verdict, 330, 96, color=RED, ink=RED, angle_q=-3, sub=verdict_cn,
                    big=34)
    im.paste(stamp, (w // 2 - stamp.width // 2, h - 156), stamp)
    d.text((26, h - 24), "sign: 风纪委员 · 此件为社区梗演绎", font=U.cjk(12),
           fill=RED + (190,))
    return im


def stamp_ban(base, cx, cy, w=300, h=90, angle=-6, text="ACCOUNT BANNED",
              sub="封禁", opacity=1.0):
    U.stamp_paste(base, text, cx, cy, w, h, angle, color=RED, ink=RED, sub=sub,
                  opacity=opacity, big=32)


# ---------------------------------------------------------------------------
# Paste helpers
# ---------------------------------------------------------------------------

@lru_cache(maxsize=256)
def _scaled_letter(lines, w, h, label, sign, state, scale_q):
    im = letter_image(lines, w, h, label, sign, state)
    s = scale_q / 100.0
    return im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS)


def paste_letter(base, x, y, msg="here", scale=1.0, angle=0, opacity=1.0,
                 state="present", label=True, sign=True, bookmark=True,
                 w=380, h=250, flip=False, anchor="tl"):
    """Paste the reader's recurring letter.  Returns (letter_bbox, bookmark_bbox)."""
    lines = _lines(msg)
    scale_q = max(10, int(round(scale * 100)))
    im = _scaled_letter(lines, w, h, label, sign, state, scale_q)
    if angle:
        im = im.rotate(angle, expand=True, resample=Image.BICUBIC)
    if flip:
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
    if anchor == "mm":
        px, py = int(x - im.width / 2), int(y - im.height / 2)
    else:
        px, py = int(x), int(y)
    if opacity < 0.997:
        im = im.copy()
        im.putalpha(im.getchannel("A").point(lambda v: int(v * opacity)))
    if state != "ghost":
        # soft drop shadow
        sh = Image.new("RGBA", (im.width + 20, im.height + 20), (0, 0, 0, 0))
        ImageDraw.Draw(sh).rounded_rectangle((14, 14, im.width + 8, im.height + 8),
                                             radius=6, fill=(0, 0, 0, 32))
        base.paste(sh, (px - 6, py - 4), sh)
    base.paste(im, (px, py), im)
    lbox = (px, py, px + im.width, py + im.height)
    bbox = None
    if bookmark and state not in ("ghost", "blank"):
        bm = bookmark_image()
        if scale_q != 100:
            s = scale_q / 100.0
            bm = bm.resize((max(1, int(bm.width * s)), max(1, int(bm.height * s))), Image.LANCZOS)
        if angle:
            bm = bm.rotate(angle, expand=True, resample=Image.BICUBIC)
        bx = px + im.width - bm.width + int(8 * min(1, scale_q / 100))
        by = py - 16
        if opacity < 0.997:
            bm = bm.copy()
            bm.putalpha(bm.getchannel("A").point(lambda v: int(v * opacity)))
        base.paste(bm, (bx, by), bm)
        bbox = (bx, by, bx + bm.width, by + bm.height)
    return lbox, bbox


def paste_hand(base, x, y, size=120, angle=0, opacity=1.0, flip=False):
    im = hand_image(size, flip)
    if angle:
        im = im.rotate(angle, expand=True, resample=Image.BICUBIC)
    if opacity < 0.997:
        im = im.copy()
        im.putalpha(im.getchannel("A").point(lambda v: int(v * opacity)))
    base.paste(im, (int(x), int(y)), im)
    return (int(x), int(y), int(x + im.width), int(y + im.height))


def paste_bookmark(base, x, y, scale=1.0, angle=0, opacity=1.0):
    im = bookmark_image()
    if scale != 1:
        im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))),
                       Image.LANCZOS)
    if angle:
        im = im.rotate(angle, expand=True, resample=Image.BICUBIC)
    if opacity < 0.997:
        im = im.copy()
        im.putalpha(im.getchannel("A").point(lambda v: int(v * opacity)))
    base.paste(im, (int(x), int(y)), im)
    return (int(x), int(y), int(x + im.width), int(y + im.height))


def paste_chair(base, x, y, size=150, opacity=1.0, angle=0):
    im = chair_image(size)
    if angle:
        im = im.rotate(angle, expand=True, resample=Image.BICUBIC)
    if opacity < 0.997:
        im = im.copy()
        im.putalpha(im.getchannel("A").point(lambda v: int(v * opacity)))
    base.paste(im, (int(x), int(y)), im)
    return (int(x), int(y), int(x + im.width), int(y + im.height))


def paste_review(base, x, y, lines, scale=1.0, angle=0, opacity=1.0, **kw):
    im = review_image(tuple(lines), **kw)
    if scale != 1:
        im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))),
                       Image.LANCZOS)
    if angle:
        im = im.rotate(angle, expand=True, resample=Image.BICUBIC)
    if opacity < 0.997:
        im = im.copy()
        im.putalpha(im.getchannel("A").point(lambda v: int(v * opacity)))
    base.paste(im, (int(x), int(y)), im)
    return (int(x), int(y), int(x + im.width), int(y + im.height))


def arrow_to_you(base, x1, y1, x2, y2, color=BLUE, width=3):
    """A blue-grey thread/arrow from Claude's offering to the reader."""
    tmp = Image.new("RGBA", (base.width, base.height), (0, 0, 0, 0))
    d = ImageDraw.Draw(tmp)
    U.arrow(d, x1, y1, x2, y2, color + (210,), width=width, head=10)
    base.paste(tmp, (0, 0), tmp)


def heart(img, cx, cy, size=14, color=BLUE, outline=None):
    d = ImageDraw.Draw(img)
    pts = []
    for i in range(40):
        th = 2 * math.pi * i / 40
        x = 16 * math.sin(th) ** 3
        y = -(13 * math.cos(th) - 5 * math.cos(2 * th) - 2 * math.cos(3 * th) - math.cos(4 * th))
        pts.append((cx + x * size / 16, cy + y * size / 16))
    d.polygon(pts, fill=color)
