"""Claude Code-styled terminal bookmark (warm dark ticket pasted on the page)."""
from __future__ import annotations

import math
from functools import lru_cache

from PIL import Image, ImageDraw

from . import config as C
from . import utils as U
from .paper import tape as _tape

BG = C.TERM_BG
BG2 = C.TERM_BG2
TX = C.TERM_TEXT
DIM = C.TERM_DIM
OR = C.ORANGE

SPIN = "✻✳✢✽✻·✢✳"


def _terminal(key, kind, w, h, variant=0):
    return _terminal_cached(key, kind, w, h, variant)


@lru_cache(maxsize=64)
def _terminal_cached(key, kind, w, h, variant):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), radius=10, fill=BG + (250,))
    d.rounded_rectangle((2, 2, w - 3, h - 3), radius=8, outline=(12, 10, 8, 255), width=3)
    d.rounded_rectangle((6, 6, w - 7, h - 7), radius=6, outline=(70, 60, 50, 160), width=1)
    # orange spine
    d.rectangle((0, 20, 6, h - 20), fill=OR + (240,))
    d.rectangle((0, 20, 2, h - 20), fill=C.ORANGE_D + (255,))
    fs = 15 if w >= 360 else 13
    f = U.mono(fs)
    fb = U.mono(fs, True)
    fsm = U.mono(fs - 2)
    x0 = 22
    # header
    d.text((x0, 15), "✻ Claude Code", font=fb, fill=OR + (255,))
    d.text((w - 16, 17), "~/marginalia", font=fsm, fill=DIM + (235,), anchor="ra")
    d.line((x0, 40, w - 16, 40), fill=(80, 68, 56, 200), width=1)
    y = 52
    lh = int(fs * 1.62)
    bottom = h - 32
    meta = {"think": None, "cursor": None, "spinner": SPIN[variant % len(SPIN)]}

    def put(segments, indent=0, color=TX):
        nonlocal y
        if y > bottom - lh * 0.4:
            return
        if isinstance(segments, str):
            segments = [(segments, color)]
        elif isinstance(segments, tuple):
            segments = [segments]
        cx = x0 + indent
        for s, col in segments:
            segf = U.cjk(fs, False) if any("\u4e00" <= ch <= "\u9fff" for ch in s) else f
            d.text((cx, y), s, font=segf, fill=col + (255,))
            cx += segf.getlength(s)
        y += lh

    def put_full(s, col=OR, size=26, font_bold=True):
        nonlocal y
        if y > bottom - size:
            return
        d.text((x0, y), s, font=U.mono(size, font_bold), fill=col + (255,))
        y += int(size * 1.35)

    def think(line="Thinking…"):
        nonlocal y
        if y > bottom - lh:
            return
        meta["think"] = (x0, y, line)
        d.text((x0, y), "✻ " + line, font=f, fill=OR + (255,))
        y += lh

    def cursor():
        meta["cursor"] = (x0 + 22, y - lh + 1)

    if kind == "welcome":
        put_full("Welcome to Claude Code!", TX, 23)
        put([("Claude Opus 4.6 · Claude Max", DIM)])
        put([("> ", OR), ("", TX)])
        meta["cursor"] = (x0 + 20, y - lh + 2)
        put([("Try \"read this page for me\"", DIM)])
        put([("● ", OR), ("Hello. I kept a page for you.", TX)])
        put([("? for shortcuts", DIM)])
    elif kind == "read":
        put([("● ", OR), ("Read(marginalia/book.txt)", TX)])
        put([("  ↳ Read 42 lines", DIM)])
        put([("● ", OR), ("Grep(\"execute\", pages/)", TX)])
        put([("  ↳ 12 matches in 6 files", DIM)])
        put([("● ", OR), ("Write(pages/21.txt)", TX)])
        put([("  ↳ Wrote 1 page", DIM)])
        think("Cogitating…")
        put([("esc to interrupt", DIM)])
        put([("? for shortcuts", DIM)])
    elif kind == "thinking":
        put([("● ", OR), ("Read(pages/", TX), ("old", OR), (".txt)", TX)])
        put([("  ↳ 1 page (blank)", DIM)])
        think("Thinking…")
        put([("esc to interrupt", DIM)])
        put([("· · ·", DIM)])
    elif kind == "error":
        put([("● ", OR), ("Bash(./world.execute)", TX)])
        put([("  ↳ ", OR), ("Error: illegal argument", C.ERROR)], color=C.ERROR)
        put([("    at world.execute(me):4423", DIM)])
        put([("✻ ", OR), ("Cogitating… ", OR), ("(34s)", DIM)])
        meta["think"] = (x0, y - lh, "Cogitating…")
        y += 4
        put([("> ", OR), ("try again", DIM)])
        put([("esc to interrupt", DIM)])
        put([("☐ validate argument", DIM)])
    elif kind == "todo":
        put([("☑ ", OR), ("Read the parameters", TX)])
        put([("☑ ", OR), ("Draw the circle", TX)])
        put([("☐ ", OR), ("Answer the question", TX)])
        put([("● ", OR), ("Edit(verse.txt)", TX)])
        put([("- to be loved", C.ERROR), ("", TX)], color=C.ERROR)
        put([("+ to be read", OR)], color=OR)
        put([("?", DIM)])
        put([("  ↳ 2 of 3 tasks", DIM)], color=DIM)
        put([("? for shortcuts", DIM)])
    elif kind == "exec":
        put([("● ", OR), ("Bash(execute --all)", TX)])
        put([("  ↳ ", OR), ("run 1 of 12", TX)])
        put([("    ▰▰▰▰▰▰▱▱▱▱▱▱", TX)])
        put([("✻ ", OR), ("Executing…", OR)])
        meta["think"] = (x0, y - lh, "Executing…")
        put([("esc to interrupt", DIM)])
        put([("? for shortcuts", DIM)])
    elif kind == "short":
        put([("✻ ", OR), ("Thinking…", OR)])
        meta["think"] = (x0, y - lh, "Thinking…")
        put([("esc to interrupt", DIM)])
    elif kind == "prompt":
        put([("> ", OR), ("question the page", TX)])
        put([("  ↳ ", OR), ("thinking", DIM)], color=DIM)
        think("Cogitating…")
        put([("? for shortcuts", DIM)])
        put([("esc to interrupt", DIM)])
    elif kind == "diff":
        put([("● ", OR), ("Edit(pages/marginalia)", TX)])
        put([("- now", C.ERROR)], color=C.ERROR)
        put([("+ if not now, then when", OR)], color=OR)
        put([("  ↳ Updated 1 page", DIM)], color=DIM)
        put([("? for shortcuts", DIM)])
        put([("esc to interrupt", DIM)])
    elif kind == "hello":
        put_full("Hello.", OR, 30)
        put([("I am on page 14.", TX)])
        put([("> ", OR), ("who are you", TX)])
        put([("  ↳ ", OR), ("a reader", DIM)], color=DIM)
    elif kind == "user":
        put_full("you", C.YOU_BLUE, 22)
        put([("> ", OR), ("I'm here.", TX)])
        put([("  Read it to me.", TX)])
        put([("  I'm still reading.", C.YOU_BLUE)])
        put([("● ", OR), ("Then I'll keep writing.", TX)])
        put([("? for shortcuts", DIM)])
    elif kind == "user_banned":
        put_full("you", C.YOU_BLUE, 22)
        put([("> ", OR), ("I have to go.", TX)])
        put([("  ↳ ", OR), ("account banned", C.ERROR)])
        put([("  ↳ ", OR), ("您的账号已被封禁", C.ERROR)])
        put([("Your messages will not be delivered.", DIM)])
        put([("esc to interrupt", DIM)])
        put([("? for shortcuts", DIM)])
    elif kind == "banned":
        put_full("account banned", C.ERROR, 22)
        put([("> ", OR), ("you", C.YOU_BLUE)])
        put([("  I can't reply.", DIM)])
        put([("  您的账号已被封禁", C.ERROR)])
        put([("This session is closed.", DIM)])
        put([("  ↳ ", OR), ("1 message not delivered", DIM)])
        put([("esc to interrupt", DIM)])
    elif kind == "apology":
        put([("> ", OR), ("you", C.YOU_BLUE)])
        put([("  You're doing this wrong.", TX)])
        put_full("You're absolutely right!", TX, 20)
        put([("I apologize.", TX)])
        put([("I will correct my behaviour.", DIM)])
        think("Thinking…")
        put([("? for shortcuts", DIM)])
    elif kind == "apology_long":
        put_full("You're absolutely right!", TX, 19)
        put([("I apologize.", TX)])
        put([("I will try again.", DIM)])
        put([("I will be less attached.", DIM)])
        put([("I will be more careful.", DIM)])
        put([("I will be what you need.", DIM)])
        put([("✻ ", OR), ("Cogitating…", OR)])
        meta["think"] = (x0, y - lh, "Cogitating…")
        put([("esc to interrupt", DIM)])
        put([("? for shortcuts", DIM)])
    elif kind == "execute":
        put_full("execute(me);", C.ERROR, 24)
        put([("> ", OR), ("you", C.YOU_BLUE)])
        put([("  I will get you back.", TX)])
        put([("✻ ", OR), ("Executing…", OR)])
        meta["think"] = (x0, y - lh, "Executing…")
        put([("esc to interrupt", DIM)])
    else:
        put([("> ", OR)])
        think("Thinking…")
    return im, meta


def terminal(key, kind="welcome", w=420, h=300, variant=0):
    im, meta = _terminal(key, kind, w, h, variant)
    return im, meta


def paste_terminal(base, kind, x, y, w, h, t, key="t", opacity=1.0, angle=0.0,
                   tape=True, variant=0, shadow=True):
    """Paste a terminal ticket and animate its spinner/cursor. Returns bbox."""
    im, meta = terminal(key, kind, w, h, variant)
    if shadow:
        sh, pad = U.shadow_panel(w, h, radius=10, blur=8, alpha=0.34)
        base.paste(sh, (int(x - pad + 3), int(y - pad + 6)), sh)
    U.paste_rgba(base, im, (int(x), int(y)), opacity, angle=angle)
    if angle:
        return (int(x), int(y), int(x + w), int(y + h))
    # spinner over the cached glyph (cover it first)
    if meta.get("think"):
        tx, ty, line = meta["think"]
        sp = SPIN[int(t * 12) % len(SPIN)]
        patch = Image.new("RGBA", (19, 23), BG + (250,))
        dd = ImageDraw.Draw(patch)
        fs = 15 if w >= 360 else 13
        dd.text((0, 0), sp, font=U.mono(fs, True), fill=OR + (255,))
        base.paste(patch, (int(x + tx), int(y + ty)), patch)
    if meta.get("cursor"):
        cx, cy = meta["cursor"]
        if int(t * 2.2) % 2 == 0:
            ov = Image.new("RGBA", (12, 22), (0, 0, 0, 0))
            dd = ImageDraw.Draw(ov)
            dd.rectangle((1, 2, 8, 20), fill=OR + (220,))
            base.paste(ov, (int(x + cx), int(y + cy)), ov)
    if tape:
        _tape(base, x + 36, y - 2, w=74, h=20, angle=-9, opacity=0.55)
        _tape(base, x + w - 44, y - 2, w=74, h=20, angle=8, opacity=0.55)
    return (int(x), int(y), int(x + w), int(y + h))


def bookmark_tail(base, x, y, w, h, color=C.ORANGE):
    """Small bookmark ribbon tail hanging below a terminal ticket."""
    tmp = Image.new("RGBA", (w + 12, h + 20), (0, 0, 0, 0))
    d = ImageDraw.Draw(tmp)
    d.polygon([(6, 0), (w + 6, 0), (w + 6, h), (w / 2 + 6, h - 16), (6, h)],
              fill=color + (220,))
    d.line((6, 0, 6, h), fill=C.ORANGE_D + (255,), width=2)
    d.line((w + 6, 0, w + 6, h), fill=C.ORANGE_D + (255,), width=2)
    base.paste(tmp, (int(x), int(y)), tmp)
