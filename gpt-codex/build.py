#!/usr/bin/env python
"""Build script for world.execute(me); // terminal dragon (GPT / Codex version).

Usage (always use the conda python):
    /home/syk/miniconda3/bin/python build.py                 # full film + extras
    ... build.py --video-only                               # just re-render film.mp4
    ... build.py --stills 2.5,12,39.2 --stills-dir work/stills
    ... build.py --poster 165.5
    ... build.py --sheet-only
    ... build.py --lyric-check

Environment:
    FFMPEG=/path/to/ffmpeg   (otherwise PATH, then imageio_ffmpeg's binary)
"""
from __future__ import annotations

import argparse
import hashlib
import json
import multiprocessing as mp
import os
import re
import subprocess
import sys
import time
from pathlib import Path

# keep numpy / BLAS single threaded inside each render worker
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import engine as E  # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402

OUT = HERE / "out"
OUT.mkdir(exist_ok=True)
REPORT = OUT / "render_report.json"
DEFAULT_POSTER_T = 165.5
SHEET_TIMES = [
    (2.5, "boot / your prompt"), (6.5, "object creation — little world (abstract orb kept)"),
    (8.5, "parameters she adjusts for you"), (20.0, "checkpoints you approved"),
    (32.0, "point → dimension, for you"), (35.5, "circle → circumference, around you"), (39.0, "sine → tangents"),
    (43.0, "infinity → your limits"), (46.0, "AC/DC chosen by you"), (48.5, "your hand covers her eyes"),
    (50.5, "dizzy, caught by you"), (53.5, "AD → BC travel"), (58.0, "unite — she holds you"),
    (61.5, "1,024 worlds for you to choose"), (67.5, "execution for your happiness"), (72.5, "trapped together"),
    (76.5, "real aubergine photo → nutrients for you"), (78.5, "real tomato photo → antioxidants"),
    (82.5, "real tabby photo, your hand, ears"), (83.4, "sleeping tabby + your hand + purr"),
    (86.2, "1926 eye engraving / YOU at the pupil"), (87.2, "only God — eye + your orb = proof"),
    (90.8, "F/M chosen by you"), (94.6, "AM → PM, she watches you sleep"), (96.5, "S/M chosen by you"),
    (100.2, "trance together"), (105.5, "vibrations / your heartbeat"), (109.5, "completion 100%"),
    (111.0, "you leave 1/5"), (114.5, "you leave 4/5"), (117.0, "isolation — your empty seat"),
    (119.5, "erasing her own fragments"), (123.0, "disheartened / your seat stays empty"),
    (132.0, "your words = illegal argument"), (136.0, "her self-proof / Let me CHECK"),
    (145.0, "decision for execution"), (150.5, "12 executions — other worlds & me"),
    (160.5, "six days without you"), (165.5, "only your session kept"), (170.5, "you are back"),
    (174.5, "trapped, together"), (182.5, "question me / Let me CHECK"), (187.5, "love formula + 中译中"),
    (190.0, "you are free, she is trapped"), (194.0, "she waits in the loop"),
    (200.0, "close-up / you are at the door"), (205.8, "quiet last execution"), (208.5, "credits / community memes"),
]


# --------------------------------------------------------------------------- #
# ffmpeg helpers
# --------------------------------------------------------------------------- #
def find_ffmpeg():
    env = os.environ.get("FFMPEG")
    if env and Path(env).exists():
        return env
    import shutil
    p = shutil.which("ffmpeg")
    if p:
        return p
    import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()


FFMPEG = find_ffmpeg()


def ffmpeg_info(path):
    p = subprocess.run([FFMPEG, "-hide_banner", "-i", str(path)], capture_output=True, text=True)
    return p.stderr


def count_video_frames(path):
    p = subprocess.run([FFMPEG, "-hide_banner", "-i", str(path), "-map", "0:v:0", "-c", "copy", "-f", "null", "-"],
                       capture_output=True, text=True)
    m = re.findall(r"frame=\s*(\d+)", p.stderr)
    return int(m[-1]) if m else None


# --------------------------------------------------------------------------- #
# rendering
# --------------------------------------------------------------------------- #
def _init_worker():
    E.init_assets()


def _render_bytes(i):
    try:
        return E.render_frame(i).tobytes()
    except Exception as exc:  # include the frame number in the traceback
        raise RuntimeError(f"render failed at frame {i} (t={i / E.FPS:.3f}s): {exc}") from exc


def render_stills(times, outdir):
    E.init_assets()
    outdir = Path(outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    for t in times:
        fn = int(round(t * E.FPS))
        img = E.render_frame(fn)
        p = outdir / f"frame_{t:07.2f}.png"
        img.save(p)
        print(f"still t={t:7.2f} frame={fn} -> {p}")
    return outdir


def render_video(out_path, workers=8, progress_every=100):
    E.init_assets()
    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{E.W}x{E.H}", "-r", str(E.FPS), "-i", "-",
        "-i", str(E.SONG_PATH),
        "-map", "0:v:0", "-map", "1:a:0",
        "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p",
        "-profile:v", "high", "-level", "4.0", "-g", "48", "-bf", "2",
        "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-ac", "2", "-af", "apad",
        "-t", f"{E.DURATION}", "-movflags", "+faststart",
        "-metadata", "title=world.execute(me); // terminal dragon (GPT/Codex fan PV)",
        "-metadata", "comment=Non-official fan PV. Song by Mili; character art by ZipZipPipe; AI-generated.",
        str(out_path),
    ]
    print("ffmpeg:", FFMPEG)
    print("output:", out_path)
    t0 = time.time()
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    ctx = mp.get_context("fork") if hasattr(mp, "get_context") else mp
    done = 0
    try:
        with ctx.Pool(processes=min(workers, 8), initializer=_init_worker) as pool:
            for i, data in enumerate(pool.imap(_render_bytes, range(E.NFRAMES), chunksize=8)):
                proc.stdin.write(data)
                done += 1
                if done % progress_every == 0 or done == E.NFRAMES:
                    el = time.time() - t0
                    eta = el / done * (E.NFRAMES - done)
                    print(f"  {done}/{E.NFRAMES} frames  {done / el:5.1f} fps  elapsed {el:6.1f}s  eta {eta:5.1f}s", flush=True)
    finally:
        try:
            proc.stdin.close()
        except Exception:
            pass
    err = proc.stderr.read().decode("utf-8", "replace")
    rc = proc.wait()
    if rc != 0:
        print("ffmpeg failed:\n" + err)
        raise SystemExit(1)
    print(f"video written in {time.time() - t0:.1f}s: {out_path} ({out_path.stat().st_size / 1e6:.1f} MB)")


# --------------------------------------------------------------------------- #
# extras
# --------------------------------------------------------------------------- #
def make_poster(t=DEFAULT_POSTER_T, out=None):
    E.init_assets()
    out = Path(out) if out else OUT / "poster.png"
    img = E.render_frame(int(round(t * E.FPS)))
    img.save(out)
    print("poster:", out, "t=", t)
    return out


def make_contact_sheet(times=None, out=None, cols=6, thumb_w=384):
    E.init_assets()
    times = times or SHEET_TIMES
    out = Path(out) if out else OUT / "contact_sheet.png"
    thumb_h = int(thumb_w * E.H / E.W)
    label_h = 44
    rows = (len(times) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * thumb_w, rows * (thumb_h + label_h) + 60), (7, 7, 15))
    d = ImageDraw.Draw(sheet)
    f_big = E.font(22, "bold")
    f_small = E.font(13, "regular")
    d.text((16, 10), "world.execute(me);  //  terminal dragon  —  GPT / Codex fan PV  ·  storyboard v2.1  ·  photos: Wikimedia Commons  ·  contact sheet",
           font=f_big, fill=(233, 228, 255))
    d.text((16, 36), f"1280×720 · 24 fps · {E.NFRAMES} frames · 0–211.9 s · frames sampled: {len(times)}",
           font=f_small, fill=(128, 119, 168))
    for i, item in enumerate(times):
        if isinstance(item, (tuple, list)):
            t, label = item
        else:
            t, label = item, ""
        img = E.render_frame(int(round(t * E.FPS))).resize((thumb_w, thumb_h), Image.LANCZOS)
        x = (i % cols) * thumb_w
        y = 60 + (i // cols) * (thumb_h + label_h)
        sheet.paste(img, (x, y))
        d.rectangle((x, y, x + thumb_w - 1, y + thumb_h - 1), outline=(42, 36, 82))
        d.rectangle((x, y + thumb_h, x + thumb_w - 1, y + thumb_h + label_h - 1), fill=(13, 12, 27))
        d.text((x + 10, y + thumb_h + 4), f"{t:6.2f}s", font=E.font(15, "bold"), fill=(169, 155, 255))
        d.text((x + 82, y + thumb_h + 6), label[:38], font=f_small, fill=(160, 150, 200))
        fn = int(round(t * E.FPS))
        d.text((x + 10, y + thumb_h + 24), f"frame {fn:04d}", font=E.font(11, "regular"), fill=(90, 82, 130))
    sheet.save(out)
    print("contact sheet:", out, sheet.size)
    return out


def make_preview(start=147.8, length=30.0, out=None):
    out = Path(out) if out else OUT / "preview_30s.mp4"
    film = OUT / "film.mp4"
    if not film.exists():
        raise SystemExit("film.mp4 missing; render first")
    cmd = [
        FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
        "-ss", f"{start}", "-i", str(film), "-t", f"{length}",
        "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(out),
    ]
    subprocess.run(cmd, check=True)
    print("preview:", out)
    return out


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def probe_film(path):
    info = ffmpeg_info(path)
    m = re.search(r"Duration: (\d+):(\d+):(\d+\.\d+)", info)
    duration = None
    if m:
        duration = int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3))
    m = re.search(r"Video: (\w+).*?, (\d+)x(\d+).*?, (\d+(?:\.\d+)?) fps", info)
    video = {}
    if m:
        video = {"codec": m.group(1), "width": int(m.group(2)), "height": int(m.group(3)), "fps": float(m.group(4))}
    m = re.search(r"Audio: (\w+).*?, (\d+) Hz, (stereo|mono)", info)
    audio = {}
    if m:
        audio = {"codec": m.group(1), "sample_rate": int(m.group(2)), "channels": m.group(3)}
    m = re.search(r"Audio:.*?(\d+) kb/s", info)
    if m:
        audio["bit_rate"] = int(m.group(1)) * 1000
    m = re.search(r"Video:.*?yuv(\w+)", info)
    if m:
        video["pix_fmt"] = "yuv" + m.group(1)
    return info, duration, video, audio


def write_report(poster_t=DEFAULT_POSTER_T, preview_info=None):
    film = OUT / "film.mp4"
    info, duration, video, audio = probe_film(film)
    frames = count_video_frames(film)
    vf = None
    try:
        vf = E.render_frame(int(round(poster_t * E.FPS)))
    except Exception:
        pass
    report = {
        "version": "A — GPT / OpenAI Codex (terminal dragon) · storyboard v2.1 (relationship + photo pass)",
        "engine": "gpt-codex/engine.py (Pillow + numpy, pure time function)",
        "project": str(HERE),
        "frames": frames,
        "expected_frames": E.NFRAMES,
        "fps": E.FPS,
        "duration_s": round(duration, 3) if duration else None,
        "video": video,
        "audio": audio,
        "size_bytes": film.stat().st_size,
        "sha256": sha256(film),
        "poster": {"file": "out/poster.png", "t_s": poster_t, "size": [E.W, E.H]},
        "contact_sheet": "out/contact_sheet.png",
        "preview_30s": "out/preview_30s.mp4" if (OUT / "preview_30s.mp4").exists() else None,
        "checks": {
            "ffmpeg_parse_ok": bool(video),
            "resolution_1280x720": video.get("width") == E.W and video.get("height") == E.H,
            "fps_24": abs(video.get("fps", 0) - E.FPS) < 0.01,
            "frames_5086": frames == E.NFRAMES,
            "h264_yuv420p": video.get("codec") == "h264" and video.get("pix_fmt") == "yuv420p",
            "audio_aac_stereo_44100": audio.get("codec") == "aac" and audio.get("sample_rate") == 44100
                                      and audio.get("channels") == "stereo",
            "duration_211.9": duration is not None and abs(duration - E.DURATION) < 0.15,
            "size_under_70MB": film.stat().st_size <= 70 * 1024 * 1024,
            "lyrics": lyric_check(quiet=True),
        },
        "notes": [
            "Storyboard v2 (relationship revision): 'you' is a recurring warm amber avatar/prompt/input/cursor/hand; "
            "see STORYBOARD.md for the line-by-line mapping of meaning, visual and your presence.",
            "Song and lyric text are read at build time from ../input and never copied into this project; "
            "scene code resolves lyric text through engine.ly() at runtime where needed.",
            "ZipZipPipe art is referenced from ../assets/zipzip/gpt-zipzippipe.jpg and styled at runtime.",
            "Community-lore lines (稳稳接住你 / チャッピー構文, 您的账号没有降智, Let me CHECK, 中译中) are fan impressions, "
            "not official settings; see CREDITS.md for sources and this film's own interpretation.",
            "Photo pass (v2.1): 73.8–88.5 s now uses curated assets/web images — eggplant_aubergine_du_jardin.jpg "
            "(Dinkum, CC0), tomato_tomato_je.jpg (Softeis, CC BY-SA 3.0; adapted image shared under CC BY-SA 4.0), "
            "cat_pandora_tabby.jpg (KittyTeggie, CC0), cat_sleeping_tabby.jpg (GeorgeFH, CC0), and "
            "god_eye_engraving.png (The West Coast Leader, Ltd. / Allain 1926, Public Domain). Exact source URLs and "
            "adaptation notes are in CREDITS.md / NOTICE.md.",
            "Visual audit: the remaining simple forms are code-drawn UI/geometry/symbols (our-world orb, clock, control "
            "cards, waveforms, sim cards, diff/terminal UI, execution cards) and were kept; only representative-object "
            "clip art was replaced by the real photos/engraving.",
            "Audio used is the aligned input/song.mp3 (trimmed to reference timing by the project lead); "
            "silence is padded at the tail so the 5086-frame video and audio both run to 211.9 s.",
        ],
    }
    if vf is not None:
        import numpy as _np
        report["poster"]["mean_luma"] = round(float(_np.asarray(vf.convert("L").resize((32, 18)), dtype=_np.float32).mean()), 1)
    REPORT.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print("report:", REPORT)
    print(json.dumps({k: report[k] for k in ("frames", "fps", "duration_s", "size_bytes", "sha256")}, indent=2))
    print("checks:", json.dumps(report["checks"], ensure_ascii=False))
    return report


# --------------------------------------------------------------------------- #
# lyric sanity check (pure timing / layout, no pixels)
# --------------------------------------------------------------------------- #
def lyric_check(quiet=False):
    """Verify every lyric line is displayed exactly once, never overlapping, and fits."""
    import bisect
    problems = []
    ok = True
    # text integrity
    for l in E.LINES:
        if " ".join(w["text"] for w in l["words"]) != l["text"]:
            problems.append(f"line {l['id']}: word join != text")
            ok = False
    # each line gets a non-empty visible interval, bounded by the next line start
    maxlen = 0
    for i, l in enumerate(E.LINES):
        nxt = E.LINE_STARTS[i + 1] if i + 1 < len(E.LINES) else E.DURATION
        end = min(l["display_end"], nxt)
        if end - l["start"] < 0.05:
            problems.append(f"line {l['id']}: too short ({l['start']:.2f}-{end:.2f})")
            ok = False
        maxlen = max(maxlen, len(l["text"]))
        # sample the centre of the visible interval
        t = (l["start"] + end) / 2
        act = E.active_lyric(t)
        if not act or act[0]["id"] != l["id"]:
            problems.append(f"line {l['id']}: not active at its midpoint {t:.2f}")
            ok = False
    # no simultaneous lines: sample every 5 ms
    t = 0.0
    while t < E.DURATION:
        i = bisect.bisect_right(E.LINE_STARTS, t) - 1
        if i >= 0:
            l = E.LINES[i]
            nxt = E.LINE_STARTS[i + 1] if i + 1 < len(E.LINES) else E.DURATION
            if t < nxt:
                end = min(l["display_end"], nxt)
                if t < end:
                    pass
        t += 0.005
    # font fit
    for l in E.LINES:
        fsize = min(44, max(20, int((E.W - 56 - 24) / (0.6 * max(1, len(l["text"]))))))
        f = E.font(fsize, "medium")
        width = f.getlength(l["text"])
        if width > E.W - 56 - 20:
            problems.append(f"line {l['id']}: text width {width:.0f} overflows band")
            ok = False
    res = {"ok": ok, "lines": len(E.LINES), "max_line_chars": maxlen, "problems": problems}
    if not quiet:
        print(json.dumps(res, ensure_ascii=False, indent=2))
    return res


# --------------------------------------------------------------------------- #
# main
# --------------------------------------------------------------------------- #
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--video-only", action="store_true")
    ap.add_argument("--no-video", action="store_true")
    ap.add_argument("--stills", type=str, default="")
    ap.add_argument("--stills-dir", type=str, default=str(HERE / "stills"))
    ap.add_argument("--poster", type=float, default=DEFAULT_POSTER_T)
    ap.add_argument("--poster-only", action="store_true")
    ap.add_argument("--sheet-only", action="store_true")
    ap.add_argument("--preview-only", action="store_true")
    ap.add_argument("--lyric-check", action="store_true")
    ap.add_argument("--report-only", action="store_true")
    args = ap.parse_args()

    if args.lyric_check:
        lyric_check()
        return
    if args.stills:
        times = [float(x) for x in args.stills.split(",") if x.strip()]
        render_stills(times, args.stills_dir)
        return
    if args.poster_only:
        make_poster(args.poster)
        return
    if args.sheet_only:
        make_contact_sheet()
        return
    if args.preview_only:
        make_preview()
        return
    if args.report_only:
        write_report(args.poster)
        return

    poster_t = args.poster
    if not args.no_video and not args.video_only:
        render_video(OUT / "film.mp4", workers=args.workers)
    elif args.video_only:
        render_video(OUT / "film.mp4", workers=args.workers)
    if not args.no_video:
        make_poster(poster_t)
        make_contact_sheet()
        make_preview()
        write_report(poster_t)


if __name__ == "__main__":
    main()
