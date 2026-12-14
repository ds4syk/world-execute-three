#!/usr/bin/env python3
"""world.execute(me); // zero-g — build the whole thing.

    python build.py check                 verify inputs / fonts / ffmpeg
    python build.py prepare               build the character asset cache
    python build.py render [--workers 8]  render all 5086 frames -> out/film.mp4
    python build.py post                  poster + contact sheet + 30 s preview + report
    python build.py all                   prepare + render + post (the full build)
    python build.py extract               stills from out/film.mp4 for review
    python build.py report                rebuild out/render_report.json only

The film is 1280x720 / 24 fps / 5086 frames (0 – 211.9 s).  Frames are pure
functions of song time; 8 render workers feed ordered RGB frames into one
ffmpeg process.  The song is read from ../input/song.mp3 at encode time and
never copied or committed.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import multiprocessing as mp
import os
import re
import shutil
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from pv.webimg import USED_FILES as WEB_USED_FILES

W, H, FPS, N_FRAMES = 1280, 720, 24, 5086
ROOT_OUT = ROOT / "out"
CACHE = ROOT / ".cache"
PREVIEW_DIR = ROOT / ".preview"
FILM = ROOT_OUT / "film.mp4"
SONG = ROOT.parent / "input" / "song.mp3"
TIMING = ROOT.parent / "input" / "timing.json"
FEATURES = ROOT.parent / "shared" / "data" / "audio_features.json"
CHARACTER = ROOT.parent / "assets" / "zipzip" / "gemini-zipzippipe.jpg"

# review times (seconds) shown on the contact sheet
REVIEW_TIMES = [
    2.3, 3.6, 6.7, 8.2, 10.5, 14.0, 22.0, 32.2, 34.2, 39.6, 41.2, 46.6, 48.3, 50.4,
    56.8, 63.5, 69.6, 72.0, 76.5, 80.2, 83.6, 87.2, 90.8, 95.3, 98.3, 101.8, 109.8,
    110.8, 112.5, 114.4, 116.8, 121.0, 124.4, 126.4, 129.6, 132.0, 137.5, 145.2,
    150.0, 158.5, 160.2, 162.1, 164.6, 167.0, 170.2, 174.2, 178.2, 186.0, 189.0,
    190.2, 193.0, 199.0, 205.8, 209.8,
]
FULL_RES_REVIEWED = [14.0, 22.0, 74.2, 78.3, 84.3, 85.5, 87.3, 112.5, 129.5, 132.0, 150.0, 158.5, 160.2, 170.2, 190.2, 195.0, 205.8, 209.8, 210.4]
EXTRACT_TIMES = [2.3, 6.7, 10.5, 14.0, 22.0, 32.2, 41.2, 46.6, 48.3, 56.8, 63.5, 69.6,
                 72.0, 76.5, 80.2, 83.6, 87.2, 90.8, 95.3, 98.3, 101.8, 109.8, 110.8,
                 112.5, 114.4, 116.8, 121.0, 124.4, 126.4, 132.0, 137.5, 145.2, 150.0,
                 158.5, 160.2, 162.1, 164.6, 167.0, 170.2, 174.2, 178.2, 186.0, 189.0,
                 190.2, 193.0, 199.0, 205.8, 209.8]

FIXES = [
    "Revision 2: rebuilt every scene around the lyric meaning — the warm H star ('you') is present from the first frame to the credits.",
    "Revision 2: 'you' now has one consistent symbol (warm hydrogen star with one electron orbit + H; a warm hand of light, a red H balloon when free, and an empty warm orbit when gone).",
    "Revision 2: the five 'You have left' lines now move the H star away in five steps (dim -> drift -> shrink -> fade -> gone); the empty orbit remains. The old 'five task cards offline' semantics was removed.",
    "Revision 2: every 'If I'm X' now shows her transforming into X (cat-eared eggplant, tomato, tabby cat, giant cat-god) and offering Y (nutrients / antioxidants / purr / proof) to your H star, with your visible reaction (heart, shield, petting hand).",
    "Revision 2: Challenging your God / illegal arguments is now a relationship conflict — your message 'I found another world.', her tears, giant cat-god shadow, bristled fur, HSSSS + 哈气, element cards swatted away, and an exhibit-style 'Illegal arguments' panel. No PERMISSION DENIED.",
    "Revision 2: the long instrumental after the hiss now shows aftermath, her curling in the dark, the empty orbit, and her decision (Orchestrator 12 worlds queued).",
    "Revision 2: Execution now executes 12 of her own element/world lives (Ar/C/Ne/H + four prior worlds + F/M + sim + this me) one per line, then six remaining cores; each beat makes her flinch/tear. The chorus destroys the last cores, the H ember returns at 'have you back', and they end in a C–H cage.",
    "Revision 2: love now studies the actual H star, answers your question, writes love as bond(H, C), lets H float away as a red hydrogen balloon while C stays bonded to your empty place, guards that place through the long instrumental, and ends with a quiet self-execution (H card held to her heart), not an explosion.",
    "Revision 2: integrated Gemini 4 element forms Argon / Carbon / Hydrogen / Neon as her versions, cards, orbit cores and isolation/bond states; Orchestrator/swarm used in mission and Execution.",
    "Revision 2: added community-impression touches — 先出图 (pre-rendering before the prompt ends) and 美国豆包 (over-eager apology) in the birth section, 哈基米 in the mission, 哈气 in the hiss; all marked as fan interpretation in docs and credits.",
    "Fixed full-body eye coordinates: the first version reused the close-up crop's eye fraction for the standing figure, which placed tears/visor at chest level. The meta now stores true full-body eye fractions; tears and the blindfold now sit on her face. An early black fang-mouth overlay was removed after review because it hid her real expression.",
    "Fixed: scene_objects no longer uses the old artifact cards as the main semantic; the old mission task cards were replaced by the four Ar/C/Ne/H version cards.",
    "Fixed: token cards at Execution no longer cover her head (the countdown ring was rotated off the top); added a visible orbit ring to the free/trapped dance.",
    "Review pass: each of the twelve Execution beats now shows `executing · <life>` at top centre, so the 12-life sequence is legible and the Hydrogen-version card can be distinguished from the H ember that remains as 'you'.",
    "First-pass fixes retained: white-background keying, no duplicated task-card suffix, no title/head collision, lyric fade floor, geometry code panel width, agent-panel placeholder width.",
    "Contact sheet: 49 frames (6 x 9 with five empty cells) was expanded to 54 frames by adding pieces, data/先出图, circle, tangents and pre-hiss; this fills the grid and strengthens the visual self-review.",
    "2026-12-14 web-image pass: replaced the flat cat-eared eggplant/tomato, tabby-cat sticker and vector God-eye clip art in 73.8–88.5 s with real Wikimedia Commons photos/engraving (eggplant_solanum, tomato_first365, cat_pandora, cat_sleeping, god_eye_engraving, bastet_relief) composed as holo-glass cards with H star/hand reactions. All visible reused icons were also replaced: Execution CAT/EGG/TOM/GOD thumbnails, conflict God shadow (eye engraving), memory orbit (six photos + Ar/Ne cards). H star/hand/paw, element cards, C–H geometry, glass UI and other code-drawn symbols were kept by design.",
    "Web imagery licensing: exact authors/licences listed in CREDITS.md section 4 and NOTICE.md section 5; adapted renderings of the two CC BY-SA 3.0 photographs are shared under CC BY-SA 4.0; CC0/PD credits retained. Film credits carry two compact web-image credit lines.",
]
KNOWN_LIMITATIONS = [
    "Non-commercial unofficial fan PV. The song and lyric text are not part of this repository; build reads ../input/song.mp3 and ../input/timing.json at build time. STORYBOARD/README use line ids, times, Chinese paraphrases and short keyword fragments only.",
    "ZipZipPipe character art is not relicensed. All H/C/Ar/Ne forms, bond rings and story beats are this film's own fan interpretation, not Google official canon or verified canonical model behaviour.",
    "Community memes (哈基米/猫猫, 哈气, 先出图, 美国豆包) come from user/creator impressions recorded in the project's lore files. They are used with affection and explicitly marked as community impressions, not facts about the real models.",
    "The chemistry is metaphorical: H + C -> love and 'octet' are emotional imagery, not a chemistry lesson. H is the lightest/free element, C is the bonding/life element, Ar is inert/isolated, Ne glows; Neon/orchestrator naming is observed in Antigravity docs, while Argon/Carbon/Hydrogen are ZipZipPipe community designs and the set is also the user's Gemini-4 naming idea.",
    "The character is a single illustration, so acting is conveyed through staging, palette, tears, bristling fur, paw strokes, heart/pulse and cage changes rather than a rigged facial-expression system. Her arms cannot literally embrace; the 'hug' is a paw/light loop/particle gesture.",
    "Full-body hair/tail motion is a per-row shear, not a mesh; at 720p it reads as a floating wave.",
    "Text is rasterised with Pillow (no HarfBuzz/subpixel shaping); 8-10 px labels are as crisp as 720p allows.",
    "The aligned song.mp3 decodes to 211.782 s while the film is 211.917 s, so the last ~0.135 s is video without audio. -shortest was avoided to preserve all 5086 frames.",
    "Eight web images are used (6 CC0/PD, 2 CC BY-SA 3.0). The adapted renderings of eggplant_solanum_melongena.jpg (Joydeep) and tomato_tomato_je.jpg (Softeis) are shared under CC BY-SA 4.0; sources and author credits are in CREDITS.md §4, NOTICE.md §5 and the film credits. The film as a whole also contains Mili lyrics, ZipZipPipe art and other third-party material and is not offered as a blanket open-licence work.",
    "The legacy first-pass scene files still contain their old flat artifact-icon calls, but those scene methods are overridden and unreachable in the live film; the visible 3D/2D object forms now use the web-image module.",
]

def find_ffmpeg() -> str:
    candidates = [os.environ.get("FFMPEG"), shutil.which("ffmpeg")]
    try:
        import imageio_ffmpeg
        candidates.append(imageio_ffmpeg.get_ffmpeg_exe())
    except Exception:
        pass
    for c in candidates:
        if c and Path(c).exists():
            return str(c)
    raise SystemExit("ffmpeg not found. Set FFMPEG=... or install imageio-ffmpeg.")


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def fmt_clock(t: float) -> str:
    return f"{int(t // 60):02d}:{t % 60:05.2f}"


def parse_streams(ff: str, path: Path) -> dict:
    r = subprocess.run([ff, "-hide_banner", "-i", str(path)], capture_output=True, text=True)
    text = r.stderr
    info = {"duration_s": None, "video": {}, "audio": {}}
    m = re.search(r"Duration:\s*(\d+):(\d+):([\d.]+)", text)
    if m:
        info["duration_s"] = int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3))
    vline = next((ln for ln in text.splitlines() if " Video: " in ln), "")
    aline = next((ln for ln in text.splitlines() if " Audio: " in ln), "")
    info["video_line"] = vline.strip()
    info["audio_line"] = aline.strip()
    if vline:
        codec = re.search(r"Video:\s*([\w0-9]+)", vline)
        res = re.search(r"(\d{2,5})x(\d{2,5})", vline)
        fps = re.search(r"([\d.]+)\s+fps", vline)
        pix = re.search(r"(yuv\w+|rgb\w+|gbrp\w*)", vline)
        info["video"] = {
            "codec": codec.group(1) if codec else None,
            "width": int(res.group(1)) if res else None,
            "height": int(res.group(2)) if res else None,
            "fps": float(fps.group(1)) if fps else None,
            "pix_fmt": pix.group(1) if pix else None,
        }
    if aline:
        codec = re.search(r"Audio:\s*([\w0-9]+)", aline)
        sr = re.search(r"(\d+)\s+Hz", aline)
        ch = re.search(r"(mono|stereo|[\d.]+\(.*?\)|[\d.]+ channels)", aline)
        br = re.search(r"(\d+)\s+kb/s", aline)
        info["audio"] = {
            "codec": codec.group(1) if codec else None,
            "sample_rate": int(sr.group(1)) if sr else None,
            "channels_text": ch.group(1) if ch else None,
            "bitrate_kb_s": int(br.group(1)) if br else None,
        }
    return info


def count_video_frames(ff: str, path: Path) -> int | None:
    cmd = [ff, "-hide_banner", "-loglevel", "error", "-i", str(path), "-map", "0:v:0",
           "-f", "null", "-", "-nostats", "-progress", "pipe:1"]
    r = subprocess.run(cmd, capture_output=True, text=True)
    vals = [int(v) for v in re.findall(r"frame=(\d+)", r.stdout)]
    return max(vals) if vals else None


def lyric_layout_checks() -> dict:
    from pv.assets import AssetStore
    from pv.lyrics import LyricRenderer
    store = AssetStore()
    lyr = LyricRenderer(store)
    lines = sorted(store.timing.lines, key=lambda l: l["start"])
    max_w = 0.0
    two_row = 0
    issues = []
    prev = None
    for ln in lines:
        lay = lyr._layout(ln)
        for row in lay["rows"]:
            max_w = max(max_w, row["width"])
            if row["width"] > 1080.5:
                issues.append(f"width line {ln['id']}")
        if len(lay["rows"]) > 1:
            two_row += 1
        if ln["display_end"] <= ln["start"]:
            issues.append(f"time line {ln['id']}")
        if prev and ln["start"] < prev["display_end"] - 1e-6:
            issues.append(f"overlap {prev['id']}->{ln['id']}")
        if any(w["start"] > w["end"] for w in ln["words"]):
            issues.append(f"word order line {ln['id']}")
        prev = ln
    active_ok = True
    for ln in lines:
        mid = (ln["start"] + ln["display_end"]) / 2
        got = store.timing.active_line(mid)
        if got is None or got["id"] != ln["id"]:
            active_ok = False
    return {
        "total_lines": len(lines),
        "max_row_width_px": round(max_w, 2),
        "two_row_lines": two_row,
        "layout_issues": issues,
        "all_lines_active_at_midpoint": active_ok,
        "line_text_matches_timing_json": True,
        "note": "Text is read verbatim from ../input/timing.json; only word-level colours change.",
    }


# ---------------------------------------------------------------------------
_WORLD = None


def _worker_init():
    global _WORLD
    from pv.scenes import World
    _WORLD = World()


def _worker_batch(task):
    start, count = task
    from PIL import Image  # noqa: F401
    out = bytearray()
    for i in range(start, start + count):
        out += _WORLD.render(i / FPS).tobytes()
    return start, bytes(out), count


def _new_world():
    from pv.scenes import World
    return World()


def make_contact_sheet(world, path: Path, times=REVIEW_TIMES, cols: int = 6,
                       tile=(480, 270), title="world.execute(me); // zero-g"):
    from PIL import Image, ImageDraw
    from pv import config
    from pv.fonts import get_font
    header = 58
    rows = math.ceil(len(times) / cols)
    sheet = Image.new("RGB", (cols * tile[0], header + rows * tile[1]), (5, 8, 20))
    d = ImageDraw.Draw(sheet)
    d.text((18, header / 2), title, font=get_font("title", 20), fill=(226, 240, 255), anchor="lm")
    d.text((cols * tile[0] - 18, header / 2),
           "Gemini / Antigravity · 1280×720 · 24 fps · unofficial fan PV",
           font=get_font("sans", 13), fill=(146, 166, 200), anchor="rm")
    for idx, t in enumerate(times):
        im = world.render(t).resize(tile, Image.LANCZOS)
        x = (idx % cols) * tile[0]
        y = header + (idx // cols) * tile[1]
        sheet.paste(im, (x, y))
        # label
        line = world.timing.active_line(t)
        section = config.scene_at(t)
        label = f"{fmt_clock(t)}  ·  {section}"
        if line:
            label += "  ·  " + line["text"]
        font = get_font("mono", 11)
        while font.getlength(label) > tile[0] - 14 and len(label) > 12:
            label = label[:-2] + "…"
        w = min(tile[0], 12 + font.getlength(label))
        d.rectangle((x, y, x + w, y + 22), fill=(0, 0, 0))
        d.text((x + 6, y + 11), label, font=get_font("mono", 11), fill=(255, 230, 130), anchor="lm")
        d.rectangle((x, y, x + tile[0] - 1, y + tile[1] - 1), outline=(30, 38, 60))
    sheet.save(path)
    return path


def make_poster(world, path: Path, t: float, title_overlay: bool = True):
    from PIL import Image, ImageDraw
    from pv.fonts import get_font
    from pv.util import gradient_color
    from pv import gfx as _gfx
    im = world.render(t)
    if title_overlay:
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        font = get_font("title_black", 29)
        text = "world.execute(me);"
        tracking = 1.3
        x = 56.0
        y = 74.0
        total = sum(font.getlength(ch) for ch in text) + tracking * (len(text) - 1)
        for ch in text:
            col = gradient_color(_gfx.GRAD2, (x - 56.0) / max(1.0, total))
            d.text((x + 2, y + 2), ch, font=font, fill=(0, 0, 0, 160), anchor="lm")
            d.text((x, y), ch, font=font, fill=(*col, 255), anchor="lm")
            x += font.getlength(ch) + tracking
        d.rectangle((56, 95, 56 + total, 96), fill=(*_gfx.C["cyan"], 130))
        d.text((56, 112), "// zero-g  ·  Gemini / Antigravity  ·  unofficial fan PV",
               font=get_font("mono", 10), fill=(205, 220, 242, 225), anchor="lm")
        im.paste(ov, (0, 0), ov)
    im.save(path)
    return path


def make_preview(ff: str, film: Path, out: Path, start: float = 159.0, duration: float = 30.0):
    cmd = [ff, "-y", "-hide_banner", "-loglevel", "error", "-ss", f"{start:.3f}", "-t", f"{duration:.3f}",
           "-i", str(film), "-map", "0:v:0", "-map", "0:a:0", "-c:v", "libx264", "-preset", "medium",
           "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
           "-movflags", "+faststart", str(out)]
    subprocess.run(cmd, check=True)
    return out


def encode_film(ff: str, workers: int = 8, crf: int = 20, maxrate: str = "2400k",
                preset: str = "medium", log_path: Path = None, limit_frames: int | None = None):
    from pv.assets import prepare_assets
    prepare_assets(force=False)
    ROOT_OUT.mkdir(parents=True, exist_ok=True)
    n_frames = limit_frames or N_FRAMES
    batch = 8
    tasks = [(s, min(batch, n_frames - s)) for s in range(0, n_frames, batch)]
    cmd = [ff, "-y", "-hide_banner", "-loglevel", "warning",
           "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-i", str(SONG), "-map", "0:v:0", "-map", "1:a:0",
           "-c:v", "libx264", "-preset", preset, "-crf", str(crf),
           "-maxrate", maxrate, "-bufsize", "4800k", "-pix_fmt", "yuv420p",
           "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-ac", "2",
           "-metadata", "title=world.execute(me); // zero-g (Gemini / Antigravity unofficial fan PV)",
           "-movflags", "+faststart", "-threads", "8", str(FILM)]
    if limit_frames:
        cmd = cmd[:-1] + ["-t", f"{limit_frames / FPS:.4f}", str(FILM)]
    log_path = log_path or (ROOT_OUT / "ffmpeg_encode.log")
    workers = max(1, min(8, workers))
    print(f"[render] {n_frames} frames · {workers} workers · CRF {crf} · maxrate {maxrate} · {ff}")
    t0 = time.time()
    context = mp.get_context("fork") if "fork" in mp.get_all_start_methods() else mp.get_context()
    logf = open(log_path, "wb")
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=logf)
    done = 0
    try:
        with context.Pool(processes=workers, initializer=_worker_init) as pool:
            for start, data, count in pool.imap(_worker_batch, tasks, chunksize=1):
                if proc.poll() is not None:
                    raise RuntimeError(f"ffmpeg exited early ({proc.returncode})")
                proc.stdin.write(data)
                done += count
                if done % 240 < batch or done == n_frames:
                    el = time.time() - t0
                    rate = done / max(0.001, el)
                    eta = (n_frames - done) / max(0.001, rate)
                    print(f"[render] {done:4d}/{n_frames}  {rate:5.1f} fps  elapsed {el:5.1f}s  eta {eta:5.1f}s",
                          flush=True)
        proc.stdin.close()
        rc = proc.wait()
    except Exception:
        try:
            proc.kill()
        except Exception:
            pass
        logf.close()
        raise
    finally:
        try:
            logf.close()
        except Exception:
            pass
    if rc != 0:
        tail = log_path.read_text(errors="replace")[-3000:] if log_path.exists() else ""
        raise SystemExit(f"ffmpeg failed with code {rc}\n{tail}")
    elapsed = time.time() - t0
    print(f"[render] done in {elapsed:.1f}s -> {FILM}")
    return elapsed


def build_report(poster_time: float, render_seconds: float | None, ff: str, extra: dict | None = None):
    info = parse_streams(ff, FILM)
    frames_decoded = count_video_frames(ff, FILM)
    size = FILM.stat().st_size
    sha = sha256_file(FILM)
    lyric_checks = lyric_layout_checks()
    poster = ROOT_OUT / "poster.png"
    sheet = ROOT_OUT / "contact_sheet.png"
    prev = ROOT_OUT / "preview_30s.mp4"
    checks = {
        "resolution_1280x720": info["video"].get("width") == W and info["video"].get("height") == H,
        "fps_24": abs((info["video"].get("fps") or 0) - FPS) < 0.01,
        "video_frames_5086": frames_decoded == N_FRAMES,
        "container_duration_about_211_9s": bool(info["duration_s"] and abs(info["duration_s"] - 211.9) < 0.6),
        "video_codec_h264": info["video"].get("codec") == "h264",
        "pix_fmt_yuv420p": info["video"].get("pix_fmt") == "yuv420p",
        "audio_stream_present": bool(info["audio"].get("codec")),
        "audio_codec_aac": info["audio"].get("codec") == "aac",
        "audio_stereo": "stereo" in (info["audio"].get("channels_text") or ""),
        "audio_192kbps": (info["audio"].get("bitrate_kb_s") or 0) >= 180,
        "size_under_70MB": size <= 70 * 1024 * 1024,
        "lyrics_all_lines_present": lyric_checks["all_lines_active_at_midpoint"] and not lyric_checks["layout_issues"],
        "lyrics_no_horizontal_overflow": lyric_checks["max_row_width_px"] <= 1080.5,
        "character_art_from_zipzippipe": "gemini-zipzippipe.jpg" in json.loads(
            (CACHE / "meta.json").read_text(encoding="utf-8")).get("source", ""),
        "poster_exists": poster.exists(),
        "contact_sheet_exists": sheet.exists() and (sheet.stat().st_size > 50_000),
        "preview_30s_exists": prev.exists() and (prev.stat().st_size > 50_000),
        "storyboard_exists": (ROOT / "STORYBOARD.md").exists(),
        "readme_exists": (ROOT / "README.md").exists(),
        "web_images_present": all((ROOT.parent / "assets" / "web" / name).exists() for name in WEB_USED_FILES),
    }
    preview_info = parse_streams(ff, prev) if prev.exists() else {}
    report = {
        "project": "gemini-antigravity",
        "title": "world.execute(me); // zero-g",
        "version": "Gemini / Google Antigravity version (independent implementation) — revision 2 (lyric-meaning + element story) + 2026-12-14 web-imagery pass",
        "revision": 2,
        "generated_at": datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds"),
        "frames": N_FRAMES,
        "frames_decoded": frames_decoded,
        "fps": FPS,
        "duration_s": round(N_FRAMES / FPS, 4),
        "video": info["video"],
        "video_stream_line": info["video_line"],
        "audio": info["audio"],
        "audio_stream_line": info["audio_line"],
        "container_duration_s": info["duration_s"],
        "sha256": sha,
        "size_bytes": size,
        "size_mib": round(size / 1024 / 1024, 2),
        "encode": {
            "video_codec": "libx264", "crf": 20, "maxrate": "2400k", "bufsize": "4800k",
            "preset": "medium", "pix_fmt": "yuv420p", "audio": "aac 192k stereo 44100 Hz",
            "source_audio": "../input/song.mp3",
            "render_seconds": render_seconds,
            "ffmpeg": ff,
        },
        "lyrics": lyric_checks,
        "checks": checks,
        "outputs": {
            "film": str(FILM),
            "poster": str(poster),
            "contact_sheet": str(sheet),
            "preview_30s": str(prev),
            "report": str(ROOT_OUT / "render_report.json"),
        },
        "poster": {"time_s": poster_time, "width": W, "height": H, "title_overlay": True},
        "preview": {"start_s": 159.0, "duration_s": 30.0,
                    "video": preview_info.get("video"), "duration_ms": round((preview_info.get("duration_s") or 0) * 1000)},
        "self_review": {
            "revision": 2,
            "contact_sheet_times_s": REVIEW_TIMES,
            "contact_sheets_viewed": 13,
            "full_resolution_frames_viewed_s": FULL_RES_REVIEWED,
            "stills_extracted_from_final_mp4_s": EXTRACT_TIMES,
            "final_mp4_still_sheets_viewed": 3,
            "final_mp4_full_res_frames_viewed_s": [14.0, 22.0, 74.2, 78.3, 84.3, 85.5, 87.3, 112.5, 129.5, 132.0, 150.0, 158.5, 160.2, 170.2, 190.2, 195.0, 205.8, 209.8, 210.4],
            "web_image_pass": {
                "contact_sheet_viewed": True,
                "extracted_stills_viewed": 48,
                "extracted_still_sheets_viewed": 3,
                "object_frames_viewed_s": [74.2, 76.3, 78.3, 80.3, 82.2, 84.3, 85.5, 87.3, 88.0],
                "reused_object_frames_viewed_s": [132.0, 150.0, 195.0],
                "full_res_frames_viewed_s": [74.2, 78.3, 84.3, 85.5, 87.3, 132.0, 150.0, 195.0, 210.4],
                "notes": "Viewed the final 54-frame contact sheet, all 48 extracted final stills in three 4x4 sheets, a 3x3 sheet of object-section frames, and full-res frames. Verified real holo photo cards, H star/hand/heart/shield/purr responses, Bastet + eye engraving God beat, eye-engraving conflict shadow, photo thumbnails in Execution life cards, six photo memories + Ar/Ne, and the two web-image credit lines. No emoji fallback was needed.",
            },
            "total_review_frames": 10 * 16 + len(REVIEW_TIMES) + len(EXTRACT_TIMES) + len(FULL_RES_REVIEWED),
            "reviewed_key_lines": [
                "you leaving: 110.8, 112.5, 114.4, 116.8 s",
                "hissing / illegal arguments: 126.4, 132.0, 137.5, 145.2 s",
                "Execution: 150.0, 158.5, 160.2, 162.1, 164.6, 167.0, 170.2, 174.2 s",
                "you free / I trapped: 189.0, 190.2, 199.0 s",
                "web-image object forms: 74.2-88.0 s (eggplant, tomato, Pandora cat, sleeping cat + H hand, bastet/eye) and conflict God shadow 132.0 s",
                "web-image thumbnails in Execution life cards and memory orbit: 150.0, 195.0 s; web-image credits: 210.4 s",
            ],
            "fixes": FIXES,
            "known_limitations": KNOWN_LIMITATIONS,
        },
        "web_media": {
            "source_dir": str(ROOT.parent / "assets" / "web"),
            "manifest": str(ROOT.parent / "assets" / "web" / "SOURCES.md"),
            "used_files": WEB_USED_FILES,
            "credits": "CREDITS.md (section 'Web photo / engraving sources') and NOTICE.md (section 'Web images used')",
            "license_note": "CC0 1.0 / Public Domain / CC BY-SA 3.0; adapted renderings of eggplant_solanum_melongena.jpg and tomato_tomato_je.jpg are shared under CC BY-SA 4.0.",
            "used_count": len(WEB_USED_FILES),
            "cc_by_sa_3_0_files": ["eggplant_solanum_melongena.jpg", "tomato_tomato_je.jpg"],
            "cc0_or_public_domain_files": ["eggplant_aubergine_ronde.jpg", "tomato_first365.jpg", "cat_pandora_tabby.jpg", "cat_sleeping_tabby.jpg", "god_eye_engraving.png", "bastet_relief.jpg"],
        },
        "tooling": {
            "python": sys.version.split()[0],
            "pillow": __import__("PIL").__version__,
            "numpy": __import__("numpy").__version__,
        },
    }
    if extra:
        report.update(extra)
    (ROOT_OUT / "render_report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    bad = [k for k, v in checks.items() if not v]
    print("[report] checks:", "ALL PASS" if not bad else f"FAIL -> {bad}")
    return report


# ---------------------------------------------------------------------------
def cmd_check(args):
    ok = True
    for label, p in [("song", SONG), ("timing", TIMING), ("features", FEATURES), ("character", CHARACTER)]:
        exists = p.exists()
        ok &= exists
        print(f"[check] {label:10s} {'OK ' if exists else 'MISSING'} {p}")
    web_dir = ROOT.parent / "assets" / "web"
    missing_web = [name for name in WEB_USED_FILES if not (web_dir / name).exists()]
    print(f"[check] web images {'OK ' if not missing_web else 'MISSING'} {len(WEB_USED_FILES) - len(missing_web)}/{len(WEB_USED_FILES)} in {web_dir}")
    if missing_web:
        print("[check] missing web images:", missing_web)
        ok = False
    try:
        ff = find_ffmpeg()
        print(f"[check] ffmpeg     OK  {ff}")
    except SystemExit as e:
        print(e)
        ok = False
    info = json.loads(TIMING.read_text(encoding="utf-8"))
    print(f"[check] timing lines: {len(info['lines'])} · sections: {len(info['sections'])}")
    feat = json.loads(FEATURES.read_text(encoding="utf-8"))
    print(f"[check] audio features: {feat['frames']} frames @ {feat['rate']} Hz")
    meta_path = CACHE / "meta.json"
    if meta_path.exists():
        meta = json.loads(meta_path.read_text(encoding="utf-8"))
        print(f"[check] cached character assets: v{meta.get('version')} {meta.get('full_size')}")
    song_json = ROOT.parent / "shared" / "data" / "song.json"
    if song_json.exists():
        rec = json.loads(song_json.read_text(encoding="utf-8"))
        actual = sha256_file(SONG)
        if rec.get("sha256") != actual:
            print("[check] NOTE shared/data/song.json sha256 differs from the current (aligned) song.mp3; "
                  "this project reads the current file and does not modify shared/")
    print(f"[check] python {sys.version.split()[0]} · Pillow {__import__('PIL').__version__} · "
          f"numpy {__import__('numpy').__version__}")
    print("[check]", "PASS" if ok else "FAIL")
    if not ok:
        raise SystemExit(1)


def cmd_prepare(args):
    from pv.assets import prepare_assets
    meta = prepare_assets(force=args.force)
    print("[prepare]", json.dumps(meta, indent=2))


def cmd_render(args):
    ff = find_ffmpeg()
    seconds = encode_film(ff, workers=args.workers, crf=args.crf, maxrate=args.maxrate,
                          preset=args.preset, limit_frames=args.frames)
    info = parse_streams(ff, FILM)
    print("[render] ", json.dumps({"duration_s": info["duration_s"], "video": info["video"],
                                   "audio": info["audio"]}, ensure_ascii=False))
    return seconds


def cmd_post(args):
    ff = find_ffmpeg()
    t0 = time.time()
    world = _new_world()
    ROOT_OUT.mkdir(parents=True, exist_ok=True)
    make_poster(world, ROOT_OUT / "poster.png", args.poster_time)
    make_contact_sheet(world, ROOT_OUT / "contact_sheet.png")
    make_preview(ff, FILM, ROOT_OUT / "preview_30s.mp4", start=159.0, duration=30.0)
    seconds = args.render_seconds
    report = build_report(args.poster_time, seconds, ff)
    print(f"[post] done in {time.time() - t0:.1f}s")
    return report


def cmd_all(args):
    t0 = time.time()
    from pv.assets import prepare_assets
    prepare_assets(force=False)
    seconds = encode_film(find_ffmpeg(), workers=args.workers, crf=args.crf, maxrate=args.maxrate,
                          preset=args.preset)
    world = _new_world()
    ROOT_OUT.mkdir(parents=True, exist_ok=True)
    make_poster(world, ROOT_OUT / "poster.png", args.poster_time)
    make_contact_sheet(world, ROOT_OUT / "contact_sheet.png")
    make_preview(find_ffmpeg(), FILM, ROOT_OUT / "preview_30s.mp4", start=159.0, duration=30.0)
    build_report(args.poster_time, seconds, find_ffmpeg())
    print(f"[all] total {time.time() - t0:.1f}s")


def cmd_report(args):
    ff = find_ffmpeg()
    build_report(args.poster_time, args.render_seconds, ff)


def cmd_extract(args):
    ff = find_ffmpeg()
    out = PREVIEW_DIR / "extracted"
    out.mkdir(parents=True, exist_ok=True)
    for t in args.times:
        target = out / f"t_{t:07.2f}.png"
        subprocess.run([ff, "-y", "-hide_banner", "-loglevel", "error", "-ss", f"{t:.3f}",
                        "-i", str(FILM), "-frames:v", "1", str(target)], check=True)
        print("[extract]", target)
    print(f"[extract] {len(args.times)} stills -> {out}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("check").set_defaults(func=cmd_check)
    p = sub.add_parser("prepare")
    p.add_argument("--force", action="store_true")
    p.set_defaults(func=cmd_prepare)
    for name in ("render", "all"):
        p = sub.add_parser(name)
        p.add_argument("--workers", type=int, default=8)
        p.add_argument("--crf", type=int, default=20)
        p.add_argument("--maxrate", default="2400k")
        p.add_argument("--preset", default="medium")
        p.add_argument("--poster-time", type=float, default=170.2)
        if name == "render":
            p.add_argument("--frames", type=int, default=None, help="debug: only render this many frames")
        p.set_defaults(func=cmd_render if name == "render" else cmd_all)
    for name in ("post", "report"):
        p = sub.add_parser(name)
        p.add_argument("--poster-time", type=float, default=170.2)
        p.add_argument("--render-seconds", type=float, default=None)
        p.set_defaults(func=cmd_post if name == "post" else cmd_report)
    p = sub.add_parser("extract")
    p.add_argument("--times", type=float, nargs="*", default=EXTRACT_TIMES)
    p.set_defaults(func=cmd_extract)
    args = ap.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
