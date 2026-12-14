#!/usr/bin/env python
"""Extract review frames from out/film.mp4 with ffmpeg.

Usage: python tools/extract_frames.py [--dir out/review] [time1 time2 ...]
"""
from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from engine import config as C  # noqa: E402

DEFAULT = [0.8, 2.8, 4.5, 11.0, 16.5, 23.0, 29.0, 34.0, 41.0, 48.4, 56.5, 65.0,
           71.0, 75.5, 80.5, 85.0, 86.0, 87.0, 89.0, 94.0, 99.0, 101.5, 105.0,
           112.0, 115.2, 117.0, 121.0, 127.0, 131.0, 135.0, 141.0, 145.0, 148.5,
           152.0, 160.0, 165.0, 170.0, 175.0, 180.0, 185.0, 189.0, 193.0, 197.0,
           200.0, 203.0, 205.9, 208.0, 211.5]


def ffmpeg():
    import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", default=str(C.OUT / "review"))
    ap.add_argument("--film", default=str(C.OUT / "film.mp4"))
    ap.add_argument("times", nargs="*", type=float)
    args = ap.parse_args()
    times = args.times or DEFAULT
    outdir = Path(args.dir)
    outdir.mkdir(parents=True, exist_ok=True)
    for t in times:
        out = outdir / f"t{t:07.2f}.png"
        subprocess.run([ffmpeg(), "-y", "-hide_banner", "-loglevel", "error",
                        "-ss", f"{t:.3f}", "-i", args.film, "-frames:v", "1",
                        str(out)], check=True)
        print(out)


if __name__ == "__main__":
    main()
