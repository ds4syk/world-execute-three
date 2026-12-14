"""Font loading with cached FreeType objects and variable-weight selection."""
from __future__ import annotations

from functools import lru_cache

from PIL import ImageFont

from . import config

_VARIATION = {
    "mono_bold": "Bold",
    "title": "Bold",
    "title_black": "Black",
    "title_regular": "Regular",
}


@lru_cache(maxsize=256)
def get_font(kind: str, size: int) -> ImageFont.FreeTypeFont:
    if kind == "mono_bold":
        path = config.FONTS["mono"]
        kw = {}
    else:
        path = config.FONTS[kind]
        kw = {}
        if str(path).endswith(".ttc"):
            kw["index"] = 2
    f = ImageFont.truetype(str(path), int(size), **kw)
    name = _VARIATION.get(kind)
    if name:
        try:
            f.set_variation_by_name(name)
        except Exception:
            pass
    return f


def text_width(s: str, font, tracking: float = 0.0) -> float:
    if not s:
        return 0.0
    return font.getlength(s) + tracking * max(0, len(s) - 1)
