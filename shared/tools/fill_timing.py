"""Fill the shared lyric timing skeleton with the text of a local LRC (UTF-8, synced or plain, same lines).
Usage: python shared/tools/fill_timing.py [--lrc input/lyrics.lrc] [--out input/timing.json]
The lyric text is not redistributed with this repository; see README.md."""
from __future__ import annotations
import argparse, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SKELETON = ROOT / "shared" / "data" / "timing.notext.json"
DEFAULT_LRC = ROOT / "input" / "lyrics.lrc"
DEFAULT_OUT = ROOT / "input" / "timing.json"
TIME = re.compile(r"\[(\d+):(\d+)(?:[.:](\d+))?\]")
PATCHES = {45: [0, 2, 1, 3]}  # reference alignment patch: word order in the line

def lrc_lines(path: Path) -> list[str]:
    out = []
    for line in path.read_bytes().decode("utf-8-sig").splitlines():
        for m in TIME.finditer(line):
            body = TIME.sub("", line).strip()
            if body:
                out.append(" ".join(body.split()))
            break
    return out

def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--lrc", default=str(DEFAULT_LRC))
    ap.add_argument("--out", default=str(DEFAULT_OUT))
    a = ap.parse_args()
    sk = json.loads(SKELETON.read_text(encoding="utf-8"))
    texts = lrc_lines(Path(a.lrc))
    lines = [l for l in sk["lines"]]
    if len(texts) != len(lines):
        sys.exit(f"lyrics have {len(texts)} non-empty timed lines, timing skeleton has {len(lines)}; use the LRCLIB entry 36914646 text")
    out = dict(duration=sk["duration"], time_origin=sk["time_origin"], sections=sk.get("sections", []), lines=[])
    for ln, text in zip(lines, texts):
        words = text.split()
        order = PATCHES.get(ln["id"])
        timed_words = [dict(text="", start=w["start"], end=w["end"]) for w in ln["words"]]
        src = [words[i] for i in order] if order else words
        if len(src) != len(timed_words):
            sys.exit(f"line {ln['id']} has {len(words)} words in the LRC but {len(timed_words)} in the timing skeleton: {text!r}")
        for tw, w in zip(timed_words, src):
            tw["text"] = w
        out["lines"].append(dict(id=ln["id"], text=" ".join(src), start=ln["start"], end=ln["end"],
                                 display_end=ln["display_end"], words=timed_words))
    out_path = Path(a.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"wrote {out_path} ({len(out['lines'])} lines)")

if __name__ == "__main__":
    main()
