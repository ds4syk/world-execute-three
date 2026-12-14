# shared/：三版共用的非歌词素材

三版**不共用渲染器**，只共用这里的版权清洁素材，保证同一首歌、同一角色原图与同一时间轴。

| 文件 | 内容 | 来源 / 说明 |
|---|---|---|
| `data/timing.notext.json` | 每行歌词的起止时间与逐词 span（**不含歌词文本**），以及 9 个段落区间 | 取自 `MisakaZentai/world-execute-me-dsh-pv` 的 `data/timing/*`（MIT）；用 `tools/fill_timing.py` 与本地 LRC 合成带文本的 `input/timing.json`。 |
| `data/audio_features.json` | 48 Hz 音乐特征：`loud`、7 个频段 `bands`、`kick`、`flux`、`cent`，共 10173 帧（约 212 s） | 由本机从对齐后的歌曲计算；计算方式参考参考片 `music.py` 的思路（MIT）。 |
| `data/song.json` | 歌曲元数据（时长、编码、对齐后的 sha256） | 本地校验记录。 |
| `fonts/` | Space Mono Bold、Anton、JetBrains Mono、Orbitron（SIL OFL 1.1） | `OFL_*.txt` 为许可全文；另使用系统 Noto / DejaVu / Liberation 字体。 |
| `tools/fill_timing.py` | 读取 `input/lyrics.lrc` + `data/timing.notext.json` → 写 `input/timing.json` | 与参考片 `tools/lyrics.py` 的合并逻辑等价（含第 45 行词序修正）。 |

## 时间轴与音频对齐（重要）

- 参考片的逐词时间是以它自己的 320 kbps 音频为零点对齐的。
- 用户提供的 `world.execute.umstudio.top/world-execute-me-compressed.mp3` 从制作环境不可达；社区镜像 `Galen563/world.execute-me` 中的同名 MP3 与之内容一致，但**开头多 0.12449 s**（经 44.1 kHz 波形互相关验证：在 10/40/80/120/150/170/190/200 s 处恒定偏移 -5490 samples，相关系数 ≥0.996）。
- 因此 `input/song.mp3`（以及本机计算音频特征所用的音频）是从镜像去掉开头 0.12449 s 后的对齐版：320 kbps / 44.1 kHz / 立体声 / 约 211.78 s，sha256 `e9a2024ec4bb7e047dfa279152c7fcb99fa4541317a484e2454f10d8d9453443`。对齐后与参考片自带的 `audio_features.json` 在各段的相关性为 1.000、偏移 0 帧；用 B 站参考成片 `BV1xCai6aE9g` 的音频（192 kbps AAC）反查，偏移为 0.0 ms。
- 原始镜像（未裁剪，320 kbps，8,480,690 字节，sha256 `ff9ec37e2c4066ec26fa47b9e5dc3ef23fdd1a4d42b9d5d36ebc36acbe55cfed`）由交付方另行发给用户；它不适合直接配参考片时间轴，会整体晚约 0.125 s。
- 歌词文本不提交：`input/lyrics.lrc` / `input/timing.json` 被 `.gitignore` 忽略，`input/README.md` 给出从 LRCLIB 36914646 获取的方法。
