#!/usr/bin/env python
"""Render the Marginalia PV (world.execute(me); — Claude Code version B).

Usage:
    python render.py                      # full film -> out/film.mp4
    python render.py --workers 8
    python render.py --still 165.0 --out out/poster.png
"""
from __future__ import annotations

import argparse
import hashlib
import os
import shutil
import subprocess
import sys
import time
from multiprocessing import get_context
from pathlib import Path

from engine import config as C


def find_ffmpeg() -> str:
    env = os.environ.get("FFMPEG")
    if env and Path(env).exists():
        return env
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        pass
    which = shutil.which("ffmpeg")
    if which:
        return which
    raise RuntimeError("ffmpeg not found: set FFMPEG or install imageio-ffmpeg")


def _init_worker():
    # make sure every worker has the derived character plates
    from engine import character as CH
    CH.ensure_assets()
    os.environ.setdefault("OMP_NUM_THREADS", "1")
    os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")


def _render_frame_bytes(i: int) -> bytes:
    from engine import scene
    return scene.render_frame(i / C.FPS).tobytes()


def render_video(out_path: Path, start: int = 0, end: int = C.TOTAL_FRAMES,
                 workers: int = 8, crf: int = 20, preset: str = "medium",
                 audio: bool = True, quiet: bool = False):
    ff = find_ffmpeg()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    dur_s = (end - start) / C.FPS
    cmd = [
        ff, "-y", "-hide_banner", "-loglevel", "error",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{C.W}x{C.H}",
        "-r", str(C.FPS), "-i", "-",
    ]
    if audio:
        cmd += ["-ss", f"{start / C.FPS:.6f}", "-t", f"{dur_s:.6f}", "-i", str(C.SONG)]
        cmd += ["-map", "0:v:0", "-map", "1:a:0", "-c:a", "aac", "-b:a", "192k",
                "-ar", "44100", "-ac", "2"]
    else:
        cmd += ["-an"]
    cmd += [
        "-c:v", "libx264", "-preset", preset, "-crf", str(crf),
        "-pix_fmt", "yuv420p", "-r", str(C.FPS),
        "-frames:v", str(end - start),
        "-movflags", "+faststart",
        "-metadata", "title=world.execute(me); — Marginalia (Claude Code version B)",
        "-metadata", "comment=Unofficial non-commercial fan work. Contains AI-generated content. Character art (c) ZipZipPipe. Song (c) Mili.",
        str(out_path),
    ]
    if not quiet:
        print(f"ffmpeg: {' '.join(cmd[:8])} ... -> {out_path}")
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    t0 = time.time()
    ctx = get_context("fork")
    n = end - start
    try:
        with ctx.Pool(processes=min(8, workers), initializer=_init_worker) as pool:
            for k, buf in enumerate(pool.imap(_render_frame_bytes, range(start, end), chunksize=4)):
                p.stdin.write(buf)
                if k % 240 == 0 or k == n - 1:
                    el = time.time() - t0
                    if not quiet:
                        print(f"  frame {start + k:4d}/{end}  {el:6.1f}s  "
                              f"({(k + 1) / max(el, 0.01):.1f} fps)", flush=True)
    finally:
        try:
            p.stdin.close()
        except Exception:
            pass
    rc = p.wait()
    if rc != 0:
        raise RuntimeError(f"ffmpeg failed with exit code {rc}")
    if not quiet:
        print(f"wrote {out_path} ({out_path.stat().st_size / 1e6:.1f} MB) in {time.time() - t0:.1f}s")


def render_still(t: float, out_path: Path):
    from engine import scene
    from engine import character as CH
    CH.ensure_assets()
    img = scene.render_frame(t)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_path)
    print(f"wrote {out_path}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(C.OUT / "film.mp4"))
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--start", type=int, default=0, help="first frame")
    ap.add_argument("--end", type=int, default=C.TOTAL_FRAMES, help="frame after the last")
    ap.add_argument("--crf", type=int, default=20)
    ap.add_argument("--preset", default="medium")
    ap.add_argument("--still", type=float, default=None, help="render one frame at time t (seconds)")
    ap.add_argument("--no-audio", action="store_true")
    args = ap.parse_args()
    if args.still is not None:
        render_still(args.still, Path(args.out))
    else:
        render_video(Path(args.out), args.start, args.end, workers=min(8, args.workers),
                     crf=args.crf, preset=args.preset, audio=not args.no_audio)


if __name__ == "__main__":
    main()
