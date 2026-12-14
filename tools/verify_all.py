"""Independently verify the three rendered PVs (no trust in their render_report.json alone).

Usage: /home/syk/miniconda3/bin/python tools/verify_all.py
Checks for each version: output files exist; ffmpeg decode; 1280x720, 24 fps, ~211.9 s, H.264 video + AAC audio,
5086 video frames; hash/size; key frame extraction for manual review; contact sheet/poster dimensions.
Also checks that no song/lyrics/oversized media were accidentally committed under world-execute-three/.
"""
from __future__ import annotations
import hashlib, json, re, subprocess, sys
from pathlib import Path
import imageio_ffmpeg
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
VERSIONS = ["gpt-codex", "claude-code", "gemini-antigravity"]
FF = imageio_ffmpeg.get_ffmpeg_exe()

def sha(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()

def run(args):
    return subprocess.run(args, capture_output=True, text=True)

def probe(path: Path) -> dict:
    r = run([FF, "-hide_banner", "-i", str(path)])
    err = r.stderr
    dur = re.search(r"Duration: (\d+):(\d+):([\d.]+)", err)
    dur_s = int(dur.group(1)) * 3600 + int(dur.group(2)) * 60 + float(dur.group(3)) if dur else None
    video = re.search(r"Stream #\d+:\d+.*?: Video: ([^,]+), ([^,]+), (\d+)x(\d+).*?, (\d+(?:\.\d+)?) fps", err)
    audio = re.search(r"Stream #\d+:\d+.*?: Audio: ([^,]+)", err)
    return dict(duration_s=dur_s, video=video.groups() if video else None, audio=audio.group(1) if audio else None)

def count_frames(path: Path) -> int:
    r = run([FF, "-hide_banner", "-i", str(path), "-map", "0:v:0", "-f", "null", "-"])
    m = re.findall(r"frame=\s*(\d+)", r.stderr)
    return int(m[-1]) if m else -1

def main() -> int:
    problems = []
    report = {}
    for v in VERSIONS:
        d = ROOT / v
        out = d / "out"
        film = out / "film.mp4"
        entry = dict(files={}, checks={})
        for name in ["film.mp4", "poster.png", "contact_sheet.png", "preview_30s.mp4", "render_report.json"]:
            p = out / name
            entry["files"][name] = dict(exists=p.exists(), bytes=p.stat().st_size if p.exists() else 0)
        if not film.exists():
            problems.append(f"{v}: missing out/film.mp4")
            report[v] = entry
            continue
        info = probe(film)
        frames = count_frames(film)
        entry["probe"] = info
        entry["frames_decoded"] = frames
        entry["sha256"] = sha(film)
        entry["checks"] = dict(
            resolution_720p=bool(info["video"] and info["video"][2] == "1280" and info["video"][3] == "720"),
            fps_24=bool(info["video"] and abs(float(info["video"][4]) - 24.0) < 0.05),
            duration_211_9=bool(info["duration_s"] and 211.0 <= info["duration_s"] <= 212.2),
            video_codec_h264=bool(info["video"] and "h264" in info["video"][0].lower()),
            audio_aac=bool(info["audio"] and "aac" in info["audio"].lower()),
            frames_5086=frames == 5086,
        )
        for name in ["poster.png", "contact_sheet.png"]:
            p = out / name
            if p.exists():
                im = Image.open(p)
                entry["checks"][f"{name}_size"] = im.size
        rr = out / "render_report.json"
        if rr.exists():
            try:
                entry["render_report_keys"] = sorted(json.loads(rr.read_text()).keys())
            except Exception as e:
                problems.append(f"{v}: bad render_report.json: {e}")
        # extract review frames for the orchestrator later
        review = ROOT.parent / "work" / "review_final" / v
        review.mkdir(parents=True, exist_ok=True)
        for t in [2, 12, 22, 34, 50, 62, 80, 100, 115, 135, 150, 160, 170, 182, 196, 208]:
            r = run([FF, "-hide_banner", "-loglevel", "error", "-ss", str(t), "-i", str(film), "-frames:v", "1", "-y", str(review / f"t{t:03d}.png")])
            if r.returncode != 0:
                problems.append(f"{v}: extract t={t} failed: {r.stderr[-200:]}")
        for k, ok in entry["checks"].items():
            if ok is False:
                problems.append(f"{v}: check failed: {k}")
        report[v] = entry
        print(v, "frames", frames, "probe", info, "size", entry["files"]["film.mp4"]["bytes"])
    # repository hygiene: no song / lyrics / huge files / unwanted art
    tracked = run(["git", "-C", str(ROOT.parent), "ls-files", "world-execute-three"]).stdout.splitlines()
    bad = [f for f in tracked if re.search(r"world-execute-three/input/|\.mp3$|\.wav$|\.m4a$|\.mp4$|/out/", f) and not f.endswith("world-execute-three/input/README.md")]
    big = [(f, (ROOT.parent / f).stat().st_size) for f in tracked if (ROOT.parent / f).exists() and (ROOT.parent / f).stat().st_size > 15_000_000]
    report["_repo"] = dict(tracked_files=len(tracked), forbidden_input_or_audio=bad, tracked_files_over_15MB=big)
    if bad:
        problems.append(f"repo: forbidden files tracked: {bad}")
    if big:
        problems.append(f"repo: large tracked files: {big}")
    out_path = ROOT / "docs" / "verify_report.json"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(dict(report=report, problems=problems), ensure_ascii=False, indent=1), encoding="utf-8")
    print("PROBLEMS:", len(problems))
    for p in problems:
        print(" -", p)
    return 1 if problems else 0

if __name__ == "__main__":
    sys.exit(main())
