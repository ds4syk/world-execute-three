"""Objective visual QA for the three films: sample 1 fps, flag near-blank/static stretches,
and build a 3-up comparison sheet of frames at the same song times.
Usage: /home/syk/miniconda3/bin/python tools/qa_videos.py
"""
from __future__ import annotations
import subprocess, json, tempfile, sys
from pathlib import Path
import numpy as np
import imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
FF = imageio_ffmpeg.get_ffmpeg_exe()
VERS = ["gpt-codex", "claude-code", "gemini-antigravity"]
F_MONO = str(ROOT / "shared" / "fonts" / "JetBrainsMono.ttf")

def grab(film: Path, t: float, out: Path, w=640, h=360):
    r = subprocess.run([FF, "-hide_banner", "-loglevel", "error", "-ss", f"{t:.3f}", "-i", str(film),
                        "-frames:v", "1", "-vf", f"scale={w}:{h}", "-y", str(out)], capture_output=True, text=True)
    return r.returncode == 0 and out.exists()

def main():
    tmp = Path(tempfile.mkdtemp(prefix="w3-qa-"))
    report = {}
    for v in VERS:
        film = ROOT / v / "out" / "film.mp4"
        if not film.exists():
            print("missing", film); continue
        stats = []
        prev = None
        for sec in range(0, 212, 1):
            p = tmp / f"{v}_{sec:03d}.png"
            if not grab(film, sec, p, 320, 180):
                continue
            a = np.asarray(Image.open(p).convert("RGB"), dtype=np.float32)
            mean, std = float(a.mean()), float(a.std())
            small = np.asarray(Image.open(p).convert("L").resize((32, 18)), dtype=np.float32)
            diff = float(np.abs(small - prev).mean()) if prev is not None else 99.0
            prev = small
            stats.append(dict(t=sec, mean=round(mean, 1), std=round(std, 1), diff=round(diff, 2)))
        low = [s for s in stats if s["std"] < 6 or s["mean"] < 4 or s["mean"] > 250]
        static = []
        run_start = None
        for s in stats:
            if s["diff"] < 0.35:
                if run_start is None: run_start = s["t"]
            else:
                if run_start is not None and s["t"] - run_start >= 6:
                    static.append([run_start, s["t"] - 1])
                run_start = None
        if run_start is not None and 211 - run_start >= 6:
            static.append([run_start, 211])
        report[v] = dict(sampled=len(stats), near_blank=low, static_runs_ge6s=static,
                         std_min=min((s["std"] for s in stats), default=None),
                         std_median=round(float(np.median([s["std"] for s in stats])), 1),
                         mean_range=[min(s["mean"] for s in stats), max(s["mean"] for s in stats)])
        print(v, "samples", len(stats), "near_blank", len(low), "static_runs", static[:8])
    # 3-up same-time frames
    times = [4, 18, 35, 55, 80, 100, 115, 140, 152, 165, 180, 195, 208]
    W, H = 1920, len(times) * 380
    sheet = Image.new("RGB", (W, H), (10, 11, 16))
    d = ImageDraw.Draw(sheet)
    f = ImageFont.truetype(F_MONO, 18)
    for r, t in enumerate(times):
        for c, v in enumerate(VERS):
            film = ROOT / v / "out" / "film.mp4"
            p = tmp / f"cmp_{v}_{t}.png"
            if grab(film, t, p, 640, 360):
                sheet.paste(Image.open(p).convert("RGB"), (c * 640, r * 380))
            d.text((c * 640 + 8, r * 380 + 360), f"{v}  t={t}s", font=f, fill=(200, 205, 220))
    out = ROOT / "docs" / "review_compare_3up.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out)
    (ROOT / "docs" / "qa_report.json").write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
    print("wrote", out)

if __name__ == "__main__":
    main()
