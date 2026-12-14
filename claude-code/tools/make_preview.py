#!/usr/bin/env python
"""Cut the 30-second highlight preview from out/film.mp4 (152–182 s)."""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from engine import config as C  # noqa: E402


def ffmpeg():
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        import shutil
        return shutil.which("ffmpeg")


def main():
    src = C.OUT / "film.mp4"
    dst = C.OUT / "preview_30s.mp4"
    cmd = [
        ffmpeg(), "-y", "-hide_banner", "-loglevel", "error",
        "-ss", "152.0", "-t", "30.0", "-i", str(src),
        "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
        "-r", "24", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart",
        str(dst),
    ]
    subprocess.run(cmd, check=True)
    print(f"wrote {dst}")


if __name__ == "__main__":
    main()
