"""Project-wide paths and constants for the Gemini / Antigravity version.

The project is deliberately self-contained: it only *reads* the shared song
inputs and the ZipZipPipe character art that live next to this directory.
Nothing outside ``gemini-antigravity/`` is ever written.
"""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent          # gemini-antigravity/
REPO = ROOT.parent                                     # world-execute-three/
INPUT = REPO / "input"
SHARED = REPO / "shared"
ZIPZIP = REPO / "assets" / "zipzip"
WEB = REPO / "assets" / "web"
OUT = ROOT / "out"
CACHE = ROOT / ".cache"
PREVIEW = ROOT / ".preview"

# 1280x720, 24 fps, 0-211.9 s, 5086 frames.
W, H, FPS = 1280, 720, 24
N_FRAMES = 5086
DURATION = N_FRAMES / FPS                              # 211.9167 s

SONG = INPUT / "song.mp3"
TIMING = INPUT / "timing.json"
FEATURES = SHARED / "data" / "audio_features.json"
CHARACTER_SRC = ZIPZIP / "gemini-zipzippipe.jpg"

FONTS = {
    "sans": "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "sans_bold": "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "serif": "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",
    "mono": SHARED / "fonts" / "JetBrainsMono.ttf",
    "title": SHARED / "fonts" / "Orbitron.ttf",
    "title_black": SHARED / "fonts" / "Orbitron.ttf",
    "title_regular": SHARED / "fonts" / "Orbitron.ttf",
    "anton": SHARED / "fonts" / "Anton-Regular.ttf",
    "cjk": "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",       # index 2 = SC
    "cjk_bold": "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
}

# Antigravity-ish palette (deep space + aurora).  Never purple-indigo CRT.
COL = {
    "space0": (5, 8, 20),
    "space1": (11, 16, 38),
    "panel": (18, 22, 32),
    "panel_hi": (34, 38, 50),
    "ink": (232, 238, 252),
    "dim": (150, 165, 200),
    "cyan": (92, 225, 255),
    "blue": (79, 125, 255),
    "purple": (139, 92, 246),
    "pink": (255, 106, 213),
    "amber": (255, 184, 107),
    "red": (255, 86, 100),
    "green": (96, 230, 170),
}

# Visual scene boundaries (seconds).  These follow the song structure, not the
# lyric-section index ranges (which are only approximate).
SCENES = [
    ("boot", 0.0, 16.0),
    ("mission", 16.0, 29.7),
    ("geometry", 29.7, 44.3),
    ("energy", 44.3, 73.8),
    ("objects", 73.8, 88.5),
    ("switches", 88.5, 103.4),
    ("leaving", 103.4, 125.5),
    ("conflict", 125.5, 147.8),
    ("execution", 147.8, 177.3),
    ("love", 177.3, N_FRAMES / FPS),
]


def scene_at(t: float) -> str:
    for name, start, end in SCENES:
        if start <= t < end:
            return name
    return SCENES[-1][0]
