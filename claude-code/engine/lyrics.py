"""Lyric typesetting and per-word highlighting for the Marginalia PV."""
from __future__ import annotations

import json
from functools import lru_cache

from PIL import Image, ImageDraw

from . import config as C
from . import utils as U

SECTION_LABEL = {
    "intro": "PROLOGUE",
    "verse1": "I. GEOMETRY",
    "pre1": "II. SIMULATION",
    "verse2": "III. NATURAL HISTORY",
    "pre2": "IV. TO F, TO M",
    "bridge": "V. ABSENCE",
    "interlude": "INTERLUDE",
    "execution": "EXECUTION",
    "love": "VI. LOVE",
}

SECTION_TITLE = {
    "intro": "PROLOGUE",
    "verse1": "I. GEOMETRY",
    "pre1": "II. SIMULATION",
    "verse2": "III. NATURAL HISTORY",
    "pre2": "IV. TO F, TO M",
    "bridge": "V. ABSENCE",
    "interlude": "INTERLUDE",
    "execution": "EXECUTION",
    "love": "VI. LOVE",
}


@lru_cache(maxsize=1)
def timing():
    with open(C.TIMING, "r", encoding="utf-8") as f:
        return json.load(f)


@lru_cache(maxsize=1)
def lines():
    return timing()["lines"]


@lru_cache(maxsize=1)
def sections():
    return timing()["sections"]


def section_at(t):
    for s in sections():
        if s["start"] <= t < s["end"]:
            return s["id"]
    return "love"


def section_label(sid):
    return SECTION_LABEL.get(sid, sid.upper())


def active(t):
    """Return (line, fade_in, fade_out) for the line whose display window contains t."""
    best = None
    for ln in lines():
        if ln["start"] <= t < ln["display_end"]:
            if best is None or ln["start"] > best["start"]:
                best = ln
    if best is None:
        return None
    fin = U.clamp((t - best["start"]) / 0.10)
    fout = U.clamp((best["display_end"] - t) / 0.16)
    return best, fin, fout


def line_by_id(i):
    for ln in lines():
        if ln["id"] == i:
            return ln
    return None


# ---------------------------------------------------------------------------
# layout
# ---------------------------------------------------------------------------

BAND_W = C.LYRIC_X1 - C.LYRIC_X0
BAND_H = C.LYRIC_BOTTOM - C.LYRIC_TOP
TEXT_X0 = 92       # left inset inside the band
TEXT_X1 = BAND_W - 92
TEXT_TOP = 32
TEXT_BOTTOM = BAND_H - 7
TEXT_W = TEXT_X1 - TEXT_X0


@lru_cache(maxsize=128)
def layout(line_id):
    """Choose font size and wrap the words for a lyric line.  Returns dict."""
    ln = line_by_id(line_id)
    text = ln["text"]
    best = None
    for size in range(49, 23, -2):
        fnt = U.serif(size, True)
        wr = U.wrap_text(text, fnt, TEXT_W)
        line_h = int(size * 1.16)
        if len(wr) <= 2 and len(wr) * line_h <= (TEXT_BOTTOM - TEXT_TOP):
            best = (size, fnt, wr, line_h)
            break
    if best is None:
        size = 24
        fnt = U.serif(size, True)
        wr = U.wrap_text(text, fnt, TEXT_W)
        best = (size, fnt, wr, int(size * 1.16))
    size, fnt, wr, line_h = best
    # assign words to wrapped rows
    rows = []
    wi = 0
    words = ln["words"]
    for row in wr:
        row_words = []
        width = 0.0
        consumed = ""
        # consume until the joined words equal the row string
        while wi < len(words):
            candidate = words[wi]["text"] if not consumed else consumed + " " + words[wi]["text"]
            # also allow a word that contains spaces? (none in this song)
            if row.startswith(candidate) or candidate == row:
                row_words.append(words[wi])
                consumed = candidate
                wi += 1
                if candidate == row:
                    break
            else:
                break
        if not row_words:  # safety fallback: one word per row
            row_words = [words[min(wi, len(words) - 1)]]
            wi += 1
        rows.append((row, row_words))
    # measure token x positions per row
    laid = []
    total_h = len(rows) * line_h
    y0 = (TEXT_TOP + TEXT_BOTTOM) / 2 - total_h / 2
    for ri, (row, rwords) in enumerate(rows):
        # use actual joined widths (same as font getlength of row)
        full_w = fnt.getlength(row)
        x = TEXT_X0 + (TEXT_W - full_w) / 2
        y = y0 + ri * line_h
        # group words with spaces; compute individual positions
        tokens = []
        cx = x
        for j, w in enumerate(rwords):
            if j > 0:
                cx += fnt.getlength(" ")
            ww = fnt.getlength(w["text"])
            tokens.append({"text": w["text"], "start": w["start"], "end": w["end"],
                           "x": cx, "w": ww, "y": y})
            cx += ww
        laid.append({"y": y, "tokens": tokens, "row": row})
    return {"size": size, "font": fnt, "line_h": line_h, "rows": laid, "total_h": total_h,
            "id": line_id}


# ---------------------------------------------------------------------------
# drawing
# ---------------------------------------------------------------------------

def draw_band(base, t, panel=True, style="paper"):
    """Draw the lyric plate (background + current line) at the bottom of base."""
    x0, y0 = C.LYRIC_X0, C.LYRIC_TOP
    w, h = BAND_W, BAND_H
    tmp = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(tmp)
    if panel:
        paper = C.PAPER_L
        d.rounded_rectangle((0, 0, w - 1, h - 1), radius=5,
                            fill=paper + (238,), outline=C.INK + (210,), width=2)
        # top/bottom corner ticks
        d.line((22, 24, 44, 24), fill=C.ORANGE_D + (200,), width=2)
        d.line((w - 44, 24, w - 22, 24), fill=C.ORANGE_D + (200,), width=2)
    act = active(t)
    sid = section_at(t)
    # small labels
    if panel:
        ln_no = None
        if act:
            ln_no = act[0]["id"]
        # numbering uses the printed line's sequence index (1-based)
        if ln_no is not None:
            idx = [l["id"] for l in lines()].index(ln_no) + 1
            lab = f"{idx:02d}"
        else:
            lab = "—"
        d.text((22, 9), lab, font=U.label(13), fill=C.INK_MUTED + (235,), anchor="la")
        d.text((w - 22, 9), section_label(sid), font=U.label(11), fill=C.INK_MUTED + (235,), anchor="ra")
    if act:
        ln, fin, fout = act
        lay = layout(ln["id"])
        fnt = lay["font"]
        alpha = int(255 * U.clamp(min(fin, fout)))
        # faded/unread words are warm grey; read words ink; the current word orange
        unread = U.mix(C.INK, C.PAPER_L, 0.40) + (alpha,)
        read = C.INK + (alpha,)
        hot = C.PAPER_L + (alpha,)
        current = None
        best_start = -1.0
        for row in lay["rows"]:
            baseline_y = row["y"] + lay["size"] * 0.80
            for tok in row["tokens"]:
                # the most recently started word stays highlighted through the
                # tiny gaps between words (so there is no flicker of nothing)
                if tok["start"] <= t and tok["start"] >= best_start:
                    current = tok
                    best_start = tok["start"]
        # clipped highlighting plate behind the current word
        if current is not None and fin > 0.2 and fout > 0.15:
            cx = current["x"] - 5
            cy = current["y"] + lay["size"] * 0.12
            d.rounded_rectangle((cx, cy, cx + current["w"] + 10, cy + lay["size"] * 0.98),
                                radius=3, fill=C.ORANGE_D + (int(alpha * 0.94),))
        for row in lay["rows"]:
            for tok in row["tokens"]:
                lit = t >= tok["start"]
                is_cur = current is not None and tok is current
                col = hot if is_cur else (read if lit else unread)
                # misregistered second ink plate gives a faint orange fringe
                if lit:
                    d.text((tok["x"] + 2, tok["y"] + 2), tok["text"], font=fnt,
                           fill=C.ORANGE + (int(alpha * 0.22),))
                d.text((tok["x"], tok["y"]), tok["text"], font=fnt, fill=col)
                if lit:
                    uy = baseline_y + 4
                    d.line((tok["x"], uy, tok["x"] + tok["w"], uy),
                           fill=C.ORANGE_D + (int(alpha * (0.95 if is_cur else 0.55)),),
                           width=4 if is_cur else 2)
    # overall fade of the text layer is baked into alpha; paste
    base.paste(tmp, (x0, y0), tmp)
    return base


def band_present(t):
    act = active(t)
    return act is not None
