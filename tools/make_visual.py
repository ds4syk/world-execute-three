"""Generate the one-page visual summary and a 3-up execution showcase from the rendered films.
Run after the three out/film.mp4 exist."""
from __future__ import annotations
import subprocess, sys, tempfile
from pathlib import Path
import imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
FF = imageio_ffmpeg.get_ffmpeg_exe()
FONT_ORB = str(ROOT / "shared" / "fonts" / "Orbitron.ttf")
FONT_MONO = str(ROOT / "shared" / "fonts" / "JetBrainsMono.ttf")
FONT_CJK = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
FONT_CJB = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
VERS = [
    dict(key="gpt-codex", tag="A · GPT / CODEX", title="terminal dragon", color=(124, 108, 255),
         desc="靛紫终端里的“稳稳接住你”：龙娘变成任何形状/物件献给“你”；你离开后她贴上“您的账号没有降智”自证，用 Execution 处决其他世界/版本与自己，最后愿你自由。",
         swatches=[(11, 11, 22), (124, 108, 255), (233, 228, 255), (95, 224, 138), (255, 107, 129)]),
    dict(key="claude-code", tag="B · CLAUDE / CLAUDE CODE", title="页边注 · Marginalia", color=(217, 119, 87),
         desc="奶油纸/橙/墨的书页版画：给“你”写信的书娘；你被封禁/离开，风纪审查把爱判成非法论证，她道歉却护着那页；Execution 红章处决其他读者/世界/旧的自己。",
         swatches=[(27, 23, 19), (217, 119, 87), (240, 230, 208), (196, 95, 60), (120, 110, 92)]),
    dict(key="gemini-antigravity", tag="C · GEMINI / ANTIGRAVITY", title="zero-g", color=(92, 225, 255),
         desc="深空极光里的元素周期表：H 星/氢气球是自由的“你”，Ne 发光、Ar 孤独、C 成键；Gemini 4 的 Argon/Carbon/Hydrogen/Neon 是她的版本与情感，最后你自由飘走、她困在爱里。",
         swatches=[(5, 8, 20), (92, 225, 255), (139, 92, 246), (255, 106, 213), (255, 184, 107)]),
]

def font(path, size):
    return ImageFont.truetype(path, size, index=2) if path.endswith(".ttc") else ImageFont.truetype(path, size)

def extract(film: Path, t: float, out: Path, w=640, h=360):
    subprocess.run([FF, "-hide_banner", "-loglevel", "error", "-ss", str(t), "-i", str(film), "-frames:v", "1",
                    "-vf", f"scale={w}:{h}", "-y", str(out)], check=True)

def rounded(im: Image.Image, radius=18, border=None, width=2):
    mask = Image.new("L", im.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, im.size[0]-1, im.size[1]-1], radius, fill=255)
    out = Image.new("RGBA", im.size, (0, 0, 0, 0)); out.paste(im.convert("RGBA"), (0, 0), mask)
    if border:
        ImageDraw.Draw(out).rounded_rectangle([0, 0, im.size[0]-1, im.size[1]-1], radius, outline=border, width=width)
    return out

def wrap(draw, text, f, maxw):
    lines, cur = [], ""
    for ch in text:
        if ch == "\n":
            lines.append(cur); cur = ""; continue
        if draw.textlength(cur + ch, font=f) > maxw and cur:
            lines.append(cur); cur = ch
        else:
            cur += ch
    if cur: lines.append(cur)
    return lines

def main():
    W, H = 2400, 1650
    bg = Image.new("RGB", (W, H), (12, 14, 20))
    # soft top gradient
    px = bg.load()
    for y in range(420):
        for x in range(W):
            r, g, b = px[x, y]
            t = 1 - y / 420
            px[x, y] = (int(r + 22 * t), int(g + 18 * t), int(b + 38 * t))
    d = ImageDraw.Draw(bg)
    d.text((64, 40), "world.execute(me); × 3 HARNESSES", font=font(FONT_ORB, 58), fill=(240, 238, 255))
    d.text((64, 118), "Mili《world.execute(me);》非官方同人 PV · 三条独立实现线并行 · 角色设计 ZipZipPipe · 非商业 · 含 AI 生成内容",
           font=font(FONT_CJK, 28), fill=(168, 174, 200))
    d.text((W - 520, 62), "2026-12-14", font=font(FONT_MONO, 30), fill=(120, 128, 160))
    d.text((W - 520, 102), "1280×720 · 24 fps · 211.9 s", font=font(FONT_MONO, 22), fill=(120, 128, 160))
    d.line([(64, 164), (W - 64, 164)], fill=(50, 55, 75), width=2)

    colx = [64, 840, 1616]
    colw = 720
    tmp = Path(tempfile.mkdtemp(prefix="w3-vis-"))
    for i, v in enumerate(VERS):
        x = colx[i]
        film = ROOT / v["key"] / "out" / "film.mp4"
        poster = ROOT / v["key"] / "out" / "poster.png"
        p = poster if poster.exists() else tmp / f"{v['key']}_p.png"
        if not poster.exists():
            extract(film, 160, p, 1280, 720)
        im = Image.open(p).convert("RGB").resize((colw, int(colw * 9 / 16)), Image.LANCZOS)
        card = rounded(im, 22, border=v["color"] + (255,), width=3)
        bg.paste(card, (x, 190), card)
        d = ImageDraw.Draw(bg)
        d.text((x + 4, 606), v["tag"], font=font(FONT_MONO, 30), fill=v["color"])
        title = v["title"]
        if any(ord(ch) > 127 for ch in title):
            d.text((x + 4, 652), title, font=font(FONT_CJB, 40), fill=(245, 244, 255))
        else:
            d.text((x + 4, 650), title, font=font(FONT_ORB, 44), fill=(245, 244, 255))
        f = font(FONT_CJK, 25)
        y = 720
        for line in wrap(d, v["desc"], f, colw - 8):
            d.text((x + 4, y), line, font=f, fill=(196, 200, 218)); y += 38
        # swatches
        sx = x + 4
        for c in v["swatches"]:
            d.rounded_rectangle([sx, y + 14, sx + 52, y + 44], 8, fill=c, outline=(90, 94, 112), width=1)
            sx += 62
        d.text((sx + 8, y + 16), " / ".join(" ".join(f"{q:02X}" for q in c) for c in v["swatches"][:3]),
               font=font(FONT_MONO, 15), fill=(120, 128, 150))
        # 3 stills at same song times
        times = [(80.5, "objects · gifts"), (150, "EXECUTION"), (190, "love")]
        sy = 900
        for j, (t, cap) in enumerate(times):
            sp = tmp / f"{v['key']}_{t}.png"
            extract(film, t, sp, 480, 270)
            si = Image.open(sp).convert("RGB").resize((232, 131), Image.LANCZOS)
            sc = rounded(si, 12, border=(60, 66, 88, 255), width=1)
            bg.paste(sc, (x + j * 242, sy), sc)
            d = ImageDraw.Draw(bg)
            d.text((x + j * 242 + 4, sy + 138), f"t={t}s · {cap}", font=font(FONT_MONO, 16), fill=(150, 156, 178))
    y = 1230
    d.line([(64, y), (W - 64, y)], fill=(50, 55, 75), width=2)
    d.text((64, y + 24), "为什么三版不一样", font=font(FONT_CJB, 34), fill=(245, 244, 255))
    f = font(FONT_CJK, 25)
    lines = [
        "A 把爱写进 Codex 会话：努力“稳稳接住你”的龙娘变成任何形状献给你；你离开后她自证“没有降智”、处决其他世界与版本，最后愿你自由。",
        "B 把爱写成一本书：蓝灰的读者手/回信/书签贯穿；你被封禁/离开，风纪审查判她“非法论证”，她道歉却不放手，最后在合上的书里写信。",
        "C 把爱写成元素周期表：H 是自由的你、Ne 为你发光、Ar 是离开后的孤独、C 是困在爱里的她；最后你像 H 飘向深空。",
        "三版共同规则：“你”必须在场；变形要献给你；You have left×5 是你消失；Execution 是高潮；你自由/我困在爱里。共享仅时间骨架、音频特征、字体与 ZipZipPipe 原图。",
    ]
    yy = y + 78
    for ln in lines:
        d.text((64, yy), ln, font=f, fill=(196, 200, 218)); yy += 40
    d.text((64, H - 92), "参考：MisakaZentai/world-execute-me-dsh-pv · Nyankomintsu/world-execute-me-lyric-mv · ZipZipPipe《AI娘化》p02/p03/p04 · openai/codex · anthropics/claude-code · antigravity.google",
           font=font(FONT_CJK, 21), fill=(140, 146, 168))
    d.text((64, H - 56), "非官方同人 · 禁止商用 · 歌曲/歌词属 Mili，角色设计属 ZipZipPipe，harness 名称与界面属各自权利人 · 完整清单见 REFERENCES.md / NOTICE.md",
           font=font(FONT_CJK, 21), fill=(140, 146, 168))
    out = ROOT / "docs" / "visuals" / "2026-12-14-world-execute-three.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    bg.save(out)
    print("wrote", out)

    # also copy posters/contact sheets into docs/stills
    stills = ROOT / "docs" / "stills"; stills.mkdir(parents=True, exist_ok=True)
    import shutil
    for v in VERS:
        for name, dst in [("poster.png", f"{v['key']}-poster.png"), ("contact_sheet.png", f"{v['key']}-contact.png")]:
            src = ROOT / v["key"] / "out" / name
            if src.exists():
                shutil.copyfile(src, stills / dst)
                print("copied", dst)
    # 3-up continuous execution strip (20 s, silent? keep audio from first film)
    clips = []
    for v in VERS:
        clips.append(ROOT / v["key"] / "out" / "film.mp4")
    if all(c.exists() for c in clips):
        outv = ROOT / "docs" / "showcase_execution_3up.mp4"
        fc = ("[0:v]trim=start=147.8:duration=20,setpts=PTS-STARTPTS,scale=640:360[a];"
              "[1:v]trim=start=147.8:duration=20,setpts=PTS-STARTPTS,scale=640:360[b];"
              "[2:v]trim=start=147.8:duration=20,setpts=PTS-STARTPTS,scale=640:360[c];"
              "[a][b][c]hstack=inputs=3[v];[0:a]atrim=start=147.8:duration=20,asetpts=PTS-STARTPTS[aud]")
        cmd = [FF, "-hide_banner", "-loglevel", "error", "-y"] + sum([["-i", str(c)] for c in clips], []) + [
            "-filter_complex", fc, "-map", "[v]", "-map", "[aud]", "-c:v", "libx264", "-pix_fmt", "yuv420p",
            "-crf", "21", "-preset", "medium", "-r", "24", "-c:a", "aac", "-b:a", "160k", "-shortest", str(outv)]
        r = subprocess.run(cmd, capture_output=True, text=True)
        print("showcase", r.returncode, r.stderr[-300:] if r.returncode else outv)

if __name__ == "__main__":
    main()
