#!/usr/bin/env python
"""Verify the rendered files and write out/render_report.json.

Only checks that are actually executed are recorded; no values are invented.
"""
from __future__ import annotations

import hashlib
import json
import math
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from PIL import Image  # noqa: E402

from engine import config as C  # noqa: E402
from engine import lyrics as LY  # noqa: E402

sys.path.insert(0, str(ROOT / "tools"))
from make_contact_sheet import TIMES  # noqa: E402


def find_ffmpeg():
    import shutil
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        return shutil.which("ffmpeg")


FF = find_ffmpeg()


def info(path: Path):
    r = subprocess.run([FF, "-hide_banner", "-i", str(path)], capture_output=True, text=True)
    return r.stderr


def sha256(path: Path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def parse_info(text: str):
    out = {}
    m = re.search(r"Duration: (\d+):(\d+):(\d+\.\d+)", text)
    if m:
        out["duration_s"] = int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3))
    lines = text.splitlines()
    for line in lines:
        if "Video:" in line and "1280x720" in line:
            out["video_line"] = line.strip()
            m = re.search(r"Video: (\w+).*?, (\w+)\(", line)
            if m:
                out["video_codec"] = m.group(1)
                out["pix_fmt"] = m.group(2)
            m = re.search(r"\b(\d{3,4})x(\d{3,4})\b", line)
            if m:
                out["width"], out["height"] = int(m.group(1)), int(m.group(2))
            m = re.search(r"(\d+(?:\.\d+)?) fps", line)
            if m:
                out["fps"] = float(m.group(1))
            m = re.search(r"(\d+) kb/s", line)
            if m:
                out["video_bitrate_kbps"] = int(m.group(1))
        if "Audio:" in line:
            out["audio_line"] = line.strip()
            m = re.search(r"Audio: (\w+)", line)
            if m:
                out["audio_codec"] = m.group(1)
            m = re.search(r"(\d+) Hz", line)
            if m:
                out["audio_sample_rate"] = int(m.group(1))
            if "stereo" in line:
                out["audio_channels"] = 2
            elif "mono" in line:
                out["audio_channels"] = 1
            m = re.search(r"(\d+) kb/s", line)
            if m:
                out["audio_bitrate_kbps"] = int(m.group(1))
    return out


def count_frames(path: Path):
    # decode the video stream completely; ffmpeg reports the frame count
    r = subprocess.run([FF, "-hide_banner", "-nostats", "-i", str(path),
                        "-map", "0:v:0", "-f", "null", "-"],
                       capture_output=True, text=True)
    hits = re.findall(r"frame=\s*(\d+)", r.stdout + "\n" + r.stderr)
    # -nostats suppresses the periodic stats, so run with stats if needed
    if not hits:
        r2 = subprocess.run([FF, "-hide_banner", "-i", str(path),
                             "-map", "0:v:0", "-f", "null", "-"],
                            capture_output=True, text=True)
        hits = re.findall(r"frame=\s*(\d+)", r2.stdout + "\n" + r2.stderr)
    return (int(hits[-1]) if hits else None), r.returncode


def decode_check(path: Path):
    r = subprocess.run([FF, "-hide_banner", "-v", "error", "-i", str(path),
                        "-f", "null", "-"], capture_output=True, text=True)
    return r.returncode == 0 and not r.stderr.strip(), r.stderr.strip()[:500]


def main():
    film = C.OUT / "film.mp4"
    poster = C.OUT / "poster.png"
    sheet = C.OUT / "contact_sheet.png"
    preview = C.OUT / "preview_30s.mp4"
    report_path = C.OUT / "render_report.json"

    text = info(film)
    v = parse_info(text)
    frames, _ = count_frames(film)
    dec_ok, dec_err = decode_check(film)

    # lyric coverage at 24 fps (frames whose time t = i/24 lies in [start, display_end))
    lines = LY.lines()
    min_frames, bad = 10 ** 9, []
    total_line_frames = 0
    for ln in lines:
        i0 = int(math.ceil(ln["start"] * C.FPS - 1e-9))
        i1 = int(math.ceil(ln["display_end"] * C.FPS - 1e-9))
        n = max(0, i1 - i0)
        min_frames = min(min_frames, n)
        total_line_frames += n
        if n <= 0:
            bad.append(ln["id"])
    # overlap check between consecutive displayed lines
    ordered = sorted(lines, key=lambda x: x["start"])
    overlaps = []
    for a, b in zip(ordered, ordered[1:]):
        if b["start"] < a["display_end"] - 1e-6:
            overlaps.append([a["id"], b["id"], a["display_end"], b["start"]])
    # word join matches the line text exactly
    join_mismatch = [ln["id"] for ln in lines
                     if " ".join(w["text"] for w in ln["words"]) != ln["text"]]
    # every word start lies within the line's display interval
    word_outside = [ln["id"] for ln in lines
                    if any(not (ln["start"] - 1e-6 <= w["start"] and w["end"] <= ln["display_end"] + 1e-6)
                           for w in ln["words"])]

    # file checks
    sizes = {p.name: p.stat().st_size if p.exists() else None for p in (film, poster, sheet, preview)}
    poster_size = Image.open(poster).size if poster.exists() else None
    sheet_size = Image.open(sheet).size if sheet.exists() else None
    pinfo = parse_info(info(preview)) if preview.exists() else {}
    preview_frames, _ = count_frames(preview) if preview.exists() else (None, 1)
    preview_decode_ok, preview_dec_err = decode_check(preview) if preview.exists() else (False, "")

    checks = {
        "film_exists": film.exists(),
        "film_readable": bool(v.get("width") == C.W and v.get("height") == C.H),
        "resolution": [v.get("width"), v.get("height")],
        "fps": v.get("fps"),
        "fps_ok": v.get("fps") == C.FPS,
        "pix_fmt": v.get("pix_fmt"),
        "video_codec": v.get("video_codec"),
        "frame_count": frames,
        "frame_count_ok": frames == C.TOTAL_FRAMES,
        "duration_s": v.get("duration_s"),
        "duration_ok": bool(v.get("duration_s") and abs(v["duration_s"] - 211.9) < 0.3),
        "audio_stream_present": bool(v.get("audio_codec")),
        "audio": {
            "codec": v.get("audio_codec"),
            "sample_rate": v.get("audio_sample_rate"),
            "channels": v.get("audio_channels"),
            "bitrate_kbps": v.get("audio_bitrate_kbps"),
        },
        "decode_without_errors": dec_ok,
        "decode_stderr": dec_err,
        "size_bytes": sizes.get("film.mp4"),
        "size_mb": round((sizes.get("film.mp4") or 0) / 1e6, 2),
        "size_le_70mb": bool(sizes.get("film.mp4") and sizes["film.mp4"] <= 70 * 1_000_000),
        "sha256": sha256(film) if film.exists() else None,
        "poster": {"exists": poster.exists(), "size": poster_size},
        "poster_ok": poster_size == (C.W, C.H),
        "contact_sheet": {"exists": sheet.exists(), "size": sheet_size,
                          "timepoints": len(TIMES)},
        "contact_sheet_ok": bool(sheet.exists() and sheet_size and sheet_size[0] >= 1280
                                 and sheet_size[1] >= 720 and len(TIMES) >= 12),
        "preview_30s": {
            "exists": preview.exists(),
            "duration_s": pinfo.get("duration_s"),
            "resolution": [pinfo.get("width"), pinfo.get("height")],
            "fps": pinfo.get("fps"),
            "frames": preview_frames,
            "decode_ok": preview_decode_ok,
        },
        "lyrics": {
            "lines": len(lines),
            "all_lines_visible": not bad,
            "lines_with_no_frame": bad,
            "min_frames_per_line": min_frames,
            "line_frame_total": total_line_frames,
            "display_overlaps": overlaps,
            "word_join_mismatches": join_mismatch,
            "word_outside_line_window": word_outside,
        },
    }
    report = {
        "frames": frames,
        "fps": v.get("fps"),
        "duration_s": v.get("duration_s"),
        "video": {
            "codec": v.get("video_codec"),
            "width": v.get("width"),
            "height": v.get("height"),
            "pix_fmt": v.get("pix_fmt"),
            "bitrate_kbps": v.get("video_bitrate_kbps"),
        },
        "audio": {
            "codec": v.get("audio_codec"),
            "sample_rate": v.get("audio_sample_rate"),
            "channels": v.get("audio_channels"),
            "bitrate_kbps": v.get("audio_bitrate_kbps"),
        },
        "sha256": checks["sha256"],
        "size_bytes": sizes.get("film.mp4"),
        "checks": checks,
        "build": {
            "python": sys.version.split()[0],
            "ffmpeg": FF,
            "command": "python render.py --workers 8 --crf 22 --preset slow",
            "audio_source": "../input/song.mp3",
            "audio_source_sha256": sha256(C.SONG) if C.SONG.exists() else None,
            "lyric_timing": "../input/timing.json",
            "lyric_timing_sha256": sha256(C.TIMING) if C.TIMING.exists() else None,
            "character_art": "../assets/zipzip/claude-zipzippipe.jpg",
        },
    }
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    print(f"\nwrote {report_path}")


if __name__ == "__main__":
    main()
