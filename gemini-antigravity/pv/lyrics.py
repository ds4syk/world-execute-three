"""Bottom-centre karaoke lyrics for the zero-g cut.

Design: one readable line (auto shrink / wrap into two rows when needed),
wide tracking, unsung words translucent white, sung words gradient cyan →
purple → pink, the current word pure white with an aurora glow, a
hairline underline and a tiny four-point star.  No lyric text is ever altered.
"""
from __future__ import annotations

import math

from PIL import Image, ImageDraw

from . import config
from .fonts import get_font, text_width
from .util import clamp, gradient_color, mix

W, H = config.W, config.H

GRAD = [(0.0, config.COL["cyan"]), (0.48, config.COL["purple"]), (1.0, config.COL["pink"])]


class LyricRenderer:
    def __init__(self, store):
        self.store = store
        self.timing = store.timing
        self._layouts: dict = {}
        self.scrim = self._make_scrim()

    @staticmethod
    def _make_scrim() -> Image.Image:
        import numpy as np
        h = 176
        yy = np.arange(h, dtype=np.float32)[:, None]
        a = np.clip((yy - 8) / 70.0, 0, 1) * 0.62
        a = np.where(yy > 130, 0.62 + (yy - 130) / 46.0 * 0.15, a)
        a = np.clip(a, 0, 0.80)
        alpha = np.broadcast_to((a * 255).astype(np.uint8), (h, W))
        rgb = np.zeros((h, W, 3), dtype=np.uint8)
        rgb[..., 0] = 4
        rgb[..., 1] = 6
        rgb[..., 2] = 16
        return Image.fromarray(np.dstack([rgb, alpha]), "RGBA")

    # --- layout ------------------------------------------------------------
    def _layout(self, line):
        key = line["id"]
        if key in self._layouts:
            return self._layouts[key]
        words = line["text"].split(" ")
        maxw = 1080
        chosen = None
        for size in range(38, 20, -1):
            font = get_font("sans_bold", size)
            tracking = 1.2
            sw = font.getlength(" ") + tracking
            ww = [text_width(w, font, tracking) for w in words]
            total = sum(ww) + (len(words) - 1) * sw
            if total <= maxw:
                chosen = (size, font, tracking, sw, ww, [[0, len(words)]])
                break
            # try two rows
            if len(words) >= 3:
                best = None
                for cut in range(1, len(words)):
                    w1 = sum(ww[:cut]) + (cut - 1) * sw
                    w2 = sum(ww[cut:]) + (len(words) - cut - 1) * sw
                    if max(w1, w2) <= maxw:
                        score = max(w1, w2)
                        if best is None or score < best[0]:
                            best = (score, cut)
                if best is not None:
                    cut = best[1]
                    chosen = (size, font, tracking, sw, ww, [[0, cut], [cut, len(words)]])
                    break
        if chosen is None:
            size = 22
            font = get_font("sans_bold", size)
            tracking = 1.0
            sw = font.getlength(" ") + tracking
            ww = [text_width(w, font, tracking) for w in words]
            chosen = (size, font, tracking, sw, ww, [[0, len(words)]])
        size, font, tracking, sw, ww, rows = chosen
        layout_rows = []
        for a, b in rows:
            width = sum(ww[a:b]) + (b - a - 1) * sw
            xs = []
            x = 0.0
            for i in range(a, b):
                xs.append(x)
                x += ww[i] + (sw if i < b - 1 else 0.0)
            layout_rows.append({"a": a, "b": b, "width": width, "xs": xs})
        self._layouts[key] = {"size": size, "font": font, "tracking": tracking,
                              "words": words, "ww": ww, "rows": layout_rows}
        return self._layouts[key]

    # --- drawing -----------------------------------------------------------
    def draw(self, base: Image.Image, t: float):
        line = self.timing.active_line(t)
        if line is None:
            return
        lay = self._layout(line)
        y_row = [676] if len(lay["rows"]) == 1 else [648, 692]
        fade = min(1.0, 0.45 + (t - line["start"]) / 0.10) * clamp((line["display_end"] - t) / 0.14)
        if fade <= 0.001:
            return
        cur = self.timing.current_word(line, t)

        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ov.paste(self.scrim, (0, H - self.scrim.height), self.scrim)
        d = ImageDraw.Draw(ov)
        font = lay["font"]
        size = lay["size"]
        tracking = lay["tracking"]
        words = lay["words"]
        ww = lay["ww"]

        for row, yc in zip(lay["rows"], y_row):
            x0 = (W - row["width"]) / 2.0
            for k, i in enumerate(range(row["a"], row["b"])):
                wx = x0 + row["xs"][k]
                w = words[i]
                frac = (wx + ww[i] / 2) / max(1.0, row["width"])
                if i < cur:
                    col = gradient_color(GRAD, frac)
                    col = mix(col, (255, 255, 255), 0.30)
                    a = 255
                elif i == cur:
                    col = (255, 255, 255)
                    a = 255
                else:
                    col = (236, 242, 255)
                    a = 165
                a = int(a * fade)
                # soft shadow for legibility on any background
                d.text((wx + 1, yc + 2), w, font=font, fill=(0, 0, 0, int(185 * fade)),
                       anchor="lm")
                if i == cur:
                    glow_col = gradient_color(GRAD, frac)
                    for dx, dy in ((-2, 0), (2, 0), (0, -2), (0, 2), (-1, 1), (1, -1), (-1, -1), (1, 1)):
                        d.text((wx + dx, yc + dy), w, font=font, fill=(*glow_col, int(85 * fade)),
                               anchor="lm")
                d.text((wx, yc), w, font=font, fill=(*col, a), anchor="lm")
                if i == cur:
                    ly = yc + 21
                    lcol = gradient_color(GRAD, frac)
                    d.line((wx, ly, wx + ww[i], ly), fill=(*lcol, int(230 * fade)), width=2)
                    d.line((wx, ly + 1, wx + ww[i], ly + 1), fill=(*lcol, int(70 * fade)), width=3)
                    # tiny four-point star at the start of the word
                    sx, sy = wx - 9, yc - 14
                    r = 4.5 + 1.5 * (0.5 + 0.5 * math.sin(t * 9.0))
                    d.polygon([(sx, sy - r), (sx + r * 0.32, sy - r * 0.32), (sx + r, sy),
                               (sx + r * 0.32, sy + r * 0.32), (sx, sy + r),
                               (sx - r * 0.32, sy + r * 0.32), (sx - r, sy),
                               (sx - r * 0.32, sy - r * 0.32)],
                              fill=(*lcol, int(230 * fade)))
        base.paste(ov, (0, 0), ov)
