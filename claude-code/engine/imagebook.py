"""Curated photographic plates, processed into the film's three-ink / halftone look.

Sources and exact authors / licenses live in ``assets/web/SOURCES.md``.  Images
are read at build time and are not copied into this project.  Everything here
is a pure function of (name, size, crop, options) and is cached.
"""
from __future__ import annotations

from functools import lru_cache

from PIL import Image, ImageEnhance, ImageOps

from . import config as C

WEB = C.WEB


def _palette_image():
    """Three spot inks in the order paper -> orange -> ink."""
    p = Image.new("P", (3, 1))
    flat = []
    for rgb in (C.PAPER_L, C.ORANGE, C.INK):
        flat += list(rgb)
    flat += [0] * (768 - len(flat))
    p.putpalette(flat)
    return p


_PALETTE = _palette_image()


def _source(name):
    return Image.open(WEB / name)


@lru_cache(maxsize=128)
def photo_panel(name, w, h, crop=(0.0, 0.0, 1.0, 1.0), *,
                contrast=1.12, midpoint=128, ink_only=False, dither=True):
    """Return a photographic plate reduced to paper / orange / ink.

    ``crop`` is (left, top, right, bottom) as fractions of the source image.
    The photo is converted to a warm tritone and then, unless ``ink_only``, an
    ordered/dithered three-colour separation.  White studio backgrounds fall
    onto the paper colour, so the specimen sits directly on the stock.
    """
    im = ImageOps.exif_transpose(_source(name)).convert("RGB")
    x0, y0, x1, y1 = crop
    im = im.crop((int(x0 * im.width), int(y0 * im.height),
                  int(x1 * im.width), int(y1 * im.height)))
    im = ImageOps.fit(im, (int(w), int(h)), method=Image.LANCZOS)
    im = ImageEnhance.Contrast(im).enhance(contrast)
    g = ImageOps.autocontrast(ImageOps.grayscale(im), cutoff=1)
    g = ImageEnhance.Contrast(g).enhance(1.12)
    if ink_only:
        return ImageOps.colorize(g, black=C.INK, white=C.PAPER_L, mid=C.INK_MUTED,
                                 blackpoint=10, whitepoint=246, midpoint=118)
    color = ImageOps.colorize(g, black=C.INK, white=C.PAPER_L, mid=C.ORANGE,
                              blackpoint=10, whitepoint=245, midpoint=midpoint)
    if dither:
        color = color.quantize(palette=_PALETTE, dither=Image.Dither.FLOYDSTEINBERG)
        color = color.convert("RGB")
    return color


def photo_inset(img, name, box, crop=(0.0, 0.0, 1.0, 1.0), *,
                contrast=1.12, midpoint=128, ink_only=False, border=3,
                accent=True):
    """Paste a photographic plate inside a thin engraved mount."""
    x0, y0, x1, y1 = [int(v) for v in box]
    panel = photo_panel(name, x1 - x0, y1 - y0, tuple(crop), contrast=contrast,
                        midpoint=midpoint, ink_only=ink_only)
    img.paste(panel, (x0, y0))
    from . import utils as U
    from PIL import ImageDraw
    d = ImageDraw.Draw(img)
    d.rectangle((x0, y0, x1 - 1, y1 - 1), outline=C.INK, width=border)
    if accent:
        d.rectangle((x0 + border + 2, y0 + border + 2,
                     x1 - border - 3, y1 - border - 3), outline=C.ORANGE_D, width=1)
    return box


def cameo(img, name, cx, cy, w, h, crop=(0.0, 0.0, 1.0, 1.0), *,
          contrast=1.12, midpoint=128, ink_only=False, border=3):
    """An oval photographic cameo with an engraved rim."""
    from PIL import ImageDraw
    from . import utils as U
    panel = photo_panel(name, int(w), int(h), tuple(crop), contrast=contrast,
                        midpoint=midpoint, ink_only=ink_only)
    mask = Image.new("L", (int(w), int(h)), 0)
    ImageDraw.Draw(mask).ellipse((border, border, w - border - 1, h - border - 1), fill=255)
    img.paste(panel, (int(cx - w / 2), int(cy - h / 2)), mask)
    d = ImageDraw.Draw(img)
    d.ellipse((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2),
              outline=C.INK, width=border)
    d.ellipse((cx - w / 2 + border + 3, cy - h / 2 + border + 3,
               cx + w / 2 - border - 3, cy + h / 2 - border - 3),
              outline=C.ORANGE_D, width=1)
    return cx, cy, w, h

