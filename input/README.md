# input/：需要自备的版权内容（不随仓库分发）

构建三版 PV 需要以下文件。它们受版权保护，**不要提交到 git**（`world-execute-three/input/` 已在 `.gitignore` 中忽略）。

| 文件 | 说明 |
|---|---|
| `song.mp3` | Mili《world.execute(me);》完整音频。参考校验值：sha256 `e9a2024ec4bb7e047dfa279152c7fcb99fa4541317a484e2454f10d8d9453443`；320 kbps / 44.1 kHz / 立体声 / 211.78 s（从镜像去掉 0.12449 s 前导以对齐参考时间轴；镜像原文件 sha256 ff9ec37e2c4066ec26fa47b9e5dc3ef23fdd1a4d42b9d5d36ebc36acbe55cfed）。 |
| `lyrics.lrc` | 与 LRCLIB 条目 36914646 一致的同步歌词（UTF-8）。可用下面的命令获取。 |
| `timing.json` | 本地生成的“歌词文本 + 逐词时间”文件（不提交）。若不存在，运行 `python shared/tools/fill_timing.py` 从 `lyrics.lrc` 与 `shared/data/timing.notext.json` 重新生成。 |

## 获取歌词（与参考片时间轴一致）

```bash
curl -fsSL https://lrclib.net/api/get/36914646 -o /tmp/lrclib.json
python -c "import json;print(json.load(open('/tmp/lrclib.json'))['syncedLyrics'])" > lyrics.lrc
```

原曲来源：Mili - world.execute(me);（https://projectmili.com/copyright-guidelines ）。用户提供的音频链接为 https://world.execute.umstudio.top/world-execute-me-compressed.mp3 ；若该链接不可用，可使用社区镜像（例如 `Galen563/world.execute-me` 仓库中的 `Mili - world.execute (me) ;.mp3`），并核对上面的 sha256 与时长。

## 重新生成 timing.json

```bash
python shared/tools/fill_timing.py
# 默认读 input/lyrics.lrc，写 input/timing.json
```

## 构建三版

每个子项目都有自己的 `build.py`（详见各目录 README）；在仓库根执行：

```bash
python world-execute-three/gpt-codex/build.py
python world-execute-three/claude-code/build.py
python world-execute-three/gemini-antigravity/build.py
```

成片输出到各子项目的 `out/`（已忽略）。
