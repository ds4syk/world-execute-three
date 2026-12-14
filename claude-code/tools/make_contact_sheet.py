#!/usr/bin/env python
"""Build out/contact_sheet.png (48 frames, 6x8, covering every semantic beat)."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from PIL import Image, ImageDraw  # noqa: E402

from engine import config as C  # noqa: E402
from engine import lyrics as LY  # noqa: E402
from engine import scene  # noqa: E402
from engine import utils as U  # noqa: E402

TIMES = [
    0.8, 2.8, 4.5, 11.0, 16.5, 23.0,
    29.0, 34.0, 41.0, 48.4, 56.5, 65.0,
    71.0, 75.5, 80.5, 85.0, 86.0, 87.0,
    89.0, 94.0, 99.0, 101.5, 105.0, 112.0,
    115.2, 117.0, 121.0, 127.0, 131.0, 135.0,
    141.0, 145.0, 148.5, 152.0, 160.0, 165.0,
    170.0, 175.0, 180.0, 185.0, 189.0, 193.0,
    197.0, 200.0, 203.0, 205.9, 208.0, 211.5,
]


def main():
    cols, rows = 6, 8
    tw, th = 256, 144
    label_h = 26
    header_h = 54
    cell_h = th + label_h
    W = cols * tw
    H = header_h + rows * cell_h
    sheet = Image.new("RGB", (W, H), C.TERM_BG)
    d = ImageDraw.Draw(sheet)
    d.text((18, 12), "world.execute(me); — MARGINALIA · contact sheet", font=U.serif(24, True),
           fill=C.TERM_TEXT)
    d.text((W - 18, 20), "24 fps · 1280×720 · Claude Code version B", font=U.mono(13),
           fill=C.TERM_DIM, anchor="ra")
    for i, t in enumerate(TIMES):
        img = scene.render_frame(t)
        thumb = img.resize((tw, th), Image.LANCZOS)
        col, row = i % cols, i // cols
        x, y = col * tw, header_h + row * cell_h
        sheet.paste(thumb, (x, y))
        # border and label strip
        d.rectangle((x, y, x + tw - 1, y + th - 1), outline=(52, 43, 34), width=1)
        d.rectangle((x, y + th, x + tw - 1, y + th + label_h - 1), fill=(26, 22, 18))
        mm = int(t // 60)
        ss = t - mm * 60
        lab = f"{mm:02d}:{ss:05.2f}  {LY.section_label(LY.section_at(t))}"
        d.text((x + 7, y + th + 6), lab, font=U.mono(11, True), fill=C.TERM_TEXT)
    out = C.OUT / "contact_sheet.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out)
    print(f"wrote {out} ({W}x{H})")


if __name__ == "__main__":
    main()
