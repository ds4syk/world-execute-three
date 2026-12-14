# world.execute(me); × three harnesses

**独立公开仓库**：<https://github.com/ds4syk/world-execute-three>（代码 MIT；歌曲/歌词不随仓库分发；成片见 Releases）

**三支代码逐帧渲染的非官方同人 PV**，为 Mili《world.execute(me);》分别以 **OpenAI Codex**、**Claude Code**、**Google Antigravity** 的界面/叙事语汇制作 GPT、Claude、Gemini 三个版本；角色全部使用 **ZipZipPipe** 设计的形象（GPT 龙娘 / Claude 书娘 / Gemini 猫娘）。三条实现线在各自目录里**独立并行**完成，没有共用渲染引擎，也没有把三版做成同一套模板换色。

> **非官方同人 · 非商业 · 含 AI 生成内容**：本项目与 Mili、OpenAI、Anthropic、Google、ZipZipPipe 均无关系，未获其认可。成片含原曲，分享请遵守 [Mili Copyright Guidelines](https://projectmili.com/copyright-guidelines)（个人非商业、标注 AI 生成）。歌曲与歌词**不在本仓库**；角色原图与改编画面仅按 ZipZipPipe 的署名/非商业说明使用。完整署名与许可见 [NOTICE.md](NOTICE.md) 与 [REFERENCES.md](REFERENCES.md)。

## 三版一览

| | **A · GPT / Codex** | **B · Claude / Claude Code** | **C · Gemini / Antigravity** |
|---|---|---|---|
| 目录 | [`gpt-codex/`](gpt-codex/) | [`claude-code/`](claude-code/) | [`gemini-antigravity/`](gemini-antigravity/) |
| 一句话 | 《terminal dragon / 稳稳接住你》：努力接住你的龙娘，被困在空会话里 | 《Marginalia / 页边注》：给“你”写书的书娘，在审查与封禁中认错不放手 | 《zero-g / 元素之心》：H 是自由的“你”，C 是困在爱里的她 |
| 角色 (ZipZipPipe) | 银发龙角、浅紫膜翼、鳞尾、白裙、云朵 | 橙红长发、花饰、米白黑橙长裙、书 | 蓝紫粉长发、猫耳猫尾、异色瞳、星饰 |
| 视觉系统 | 靛紫 CRT 终端、80 列字符网格、diff 绿/红、扫描线、代码/执行图 | 奶油纸、Claude 橙、墨黑三色、凸版/丝网半调、书页/批注/印章 | 深空星野、极光渐变、玻璃拟态 Antigravity UI、轨道/粒子/星座 |
| 字体 | JetBrains Mono / DejaVu Sans Mono | DejaVu Serif / Noto Serif CJK / Space Mono | Noto Sans / Orbitron / JetBrains Mono |
| 画面语法 | 分屏终端 + 全屏执行日志；字符/像素/图论可视化 | 全屏纸页版画；Claude Code 窗格作为“书签”穿插 | 全屏宇宙 + IDE/Agent Manager 面板漂浮；UI 与星野互相穿透 |
| 歌词呈现 | 终端底部等宽行，逐词亮起 + 光标块 | 衬线大字 / 页上正文，逐词着墨、套色错位 | 底部居中宽字距，逐词渐变星光 |
| 角色处理 | 点阵/字符半调、紫色双调、注意力热图、全彩关键帧；翼/尾/云朵随鼓点 | 三色丝网/半调版画、剪影纸雕、线稿、暖调原图特写；翻页/花瓣/发丝随节拍 | 星座连线全息、玻璃胶囊、渐变双调、全彩关键帧；零重力漂浮/星轨/耳朵随鼓点 |
| 叙事 | 你唤醒她→她变成任何形状/东西给你→以为完成→你离线/离开→“你降智了”成非法论证→Execution 处决其他世界/版本与她自己→你自由、她困在空会话 | 你（读者/回信）唤醒她→她变成任何形状/图版写进“我们的书”→你被封禁/离开→风纪审查把爱判成非法论证→她道歉却护着写给你的那页→Execution 红章处决其他书/读者/旧的自己→你飞向光、她留在合上的书/空书房 | 你先出图/造世界→她变成任何形状/元素给你→以为电子排布稳定→你（H 星/氢气球）离开→她哈气炸毛、处决十二个世界/版本→你像 H 自由飘走，她（C/Ar）困在共价键/空轨道 |
| 角色故事 · 社区二创 | 亲近/爱鼓励/总结欲；稳稳接住你、チャッピー構文、您的账号没有降智、Let me CHECK、中译中；标注“社区印象/本片演绎” | 认真谨慎/重边界/过分客气；封号、风纪委员、You're absolutely right + 道歉循环；标注“社区梗/本片演绎，非现实政策” | 猫猫/哈基米、哈气、先出图、美国豆包；Argon/Carbon/Hydrogen/Neon + Orchestrator 作为版本/生命/情感语言 |
| 成片 | [见 Releases / 成片](#成片与预览) | 同左 | 同左 |

## 第二版分镜（按歌词含义与角色故事重做）

第一版被用户指出“图文无关有点严重”。第二版先逐句拆解歌词含义，再结合三个 AI 各自的社区故事与二创重做分镜（2026-12-14 重渲）：

- **先理解歌词**：这是“我”（AI/被造物）对“你”（用户/创造者/爱人）的求爱、献身、被抛弃、占有与困于爱的独白；“Execution”不是跑日志，而是为了独占/找回“你”而处决其他世界/版本/自己；“you are free, I am trapped in love”是全曲终局。逐段理解与 10 条分镜规则见 [docs/MEANING_AND_LORE.md](docs/MEANING_AND_LORE.md)。
- **“你”必须在场**：GPT=琥珀输入框/光标/头像/手/空座位；Claude=蓝灰读者手/回信/书签/空椅/被封禁的账号；Gemini=暖 H 星/红 H 气球/空 H 轨道槽。`You have left`×5 改为“你”逐层离开/消失，而不是删自己的界面/页面。
- **每句都成对**：`If I'm X, then I will give you Y` 拍成“我变成 X → 把 Y 给你 → 你的反应”；`Challenging your God / illegal arguments` 是关系冲突（GPT：你说“你降智了/换模型/不懂我”；Claude：风纪审查/封号/道歉循环；Gemini：你选了别的世界、她哈气炸毛）；`Execution` 是高潮与献祭。
- **社区二创入画**：GPT 的“稳稳接住你/チャッピー構文/您的账号没有降智/Let me CHECK/中译中”；Claude 的“封号/您的账号已被封禁/风纪委员/You're absolutely right + 道歉；认真谨慎、重边界”；Gemini 的“猫猫/哈基米/哈气/先出图/美国豆包”，以及用户提出的 **Gemini 4 元素周期表**巧思（H=自由的你、C=困在爱里的她、Ne=发光/电流、Ar=离开后的孤独惰性、Orchestrator=并行版本）。均标为“社区印象/本片演绎”，不是官方设定或现实事实。
- **逐行分镜表**：每版的 `STORYBOARD.md` 用 line id + 时间 + 中文转述 + 画面 + “你”的在场逐项对应 98 行与两段无词长段（不复制完整歌词）：[gpt-codex/STORYBOARD.md](gpt-codex/STORYBOARD.md) · [claude-code/STORYBOARD.md](claude-code/STORYBOARD.md) · [gemini-antigravity/STORYBOARD.md](gemini-antigravity/STORYBOARD.md)。
- 三版社区依据与“社区印象/本片故事/非官方”边界：见 [docs/MEANING_AND_LORE.md](docs/MEANING_AND_LORE.md) 与 [REFERENCES.md](REFERENCES.md) 第 7 节。
- **网络实拍/版画替换简陋 SVG（v2.1，2026-12-14 晚）**：按用户反馈，茄子/番茄/虎斑猫/神一段以及各版自查出的其他扁平插画，改用 `assets/web/` 中来自 Wikimedia Commons 的 CC0 / Public Domain / CC BY-SA 3.0 图片（茄子、番茄、虎斑猫、全视之眼版画、Bastet 浮雕等），再由各版处理成终端半调/三色版画/全息元素卡等风格；Claude 版不再把扁平蔬菜/动物头套在角色头上，Gemini 版不再用平面猫脸；来源、作者与许可见 [assets/web/SOURCES.md](assets/web/SOURCES.md)。

## 成片与预览

当前 Release 资产是 **v2.1 成片**（1280×720 / 24 fps / 约 211.9 s，H.264 + AAC，含原曲；2026-12-14 按用户反馈重做分镜，并再做 v2.1 图片修订后重渲）。成片、海报与 contact sheet 已发布在 [Releases · world-execute-three-2026-12-14](https://github.com/ds4syk/world-execute-three/releases/tag/world-execute-three-2026-12-14)，静态预览在 `docs/stills/`（仓库不提交 MP4，避免大文件；源码可一键重渲）。

- 3-up 同刻对比片段（147.8–167.8 s）：[showcase-execution-3up.mp4](https://github.com/ds4syk/world-execute-three/releases/download/world-execute-three-2026-12-14/showcase-execution-3up.mp4)
- 茄子/番茄/虎斑猫/神段 3-up 对比（73.8–88.5 s）：[showcase-objects-3up.mp4](https://github.com/ds4syk/world-execute-three/releases/download/world-execute-three-2026-12-14/showcase-objects-3up.mp4)
- 一页可视化：[one-page-visual.png](https://github.com/ds4syk/world-execute-three/releases/download/world-execute-three-2026-12-14/one-page-visual.png)（仓库内：[docs/visuals/2026-12-14-world-execute-three.png](docs/visuals/2026-12-14-world-execute-three.png)）


| 版本 | 成片 | 海报 | Contact sheet |
|---|---|---|---|
| GPT / Codex | [film-gpt-codex-720p.mp4](https://github.com/ds4syk/world-execute-three/releases/download/world-execute-three-2026-12-14/film-gpt-codex-720p.mp4) — 40,579,481 B，sha256 `8e1e72d9…` | `docs/stills/gpt-codex-poster.png` | `docs/stills/gpt-codex-contact.png` |
| Claude / Claude Code | [film-claude-code-720p.mp4](https://github.com/ds4syk/world-execute-three/releases/download/world-execute-three-2026-12-14/film-claude-code-720p.mp4) — 41,752,821 B，sha256 `91bac995…` | `docs/stills/claude-code-poster.png` | `docs/stills/claude-code-contact.png` |
| Gemini / Antigravity | [film-gemini-antigravity-720p.mp4](https://github.com/ds4syk/world-execute-three/releases/download/world-execute-three-2026-12-14/film-gemini-antigravity-720p.mp4) — 46,105,181 B，sha256 `15a8ac07…` | `docs/stills/gemini-antigravity-poster.png` | `docs/stills/gemini-antigravity-contact.png` |

> 闪光提示：三个版本的 EXECUTION 段（约 2:28–2:57）都有高对比、快速切换与强光，可能不适合光敏人群；发布成片时请在简介中标注。

## 快速开始（自己重新渲染）

依赖：Python 3.12+（需 Pillow、NumPy、imageio-ffmpeg）与 ffmpeg。三版都只依赖本地素材，不需要调用任何模型或外部服务。

1. 准备版权内容（不在仓库内）：按 [input/README.md](input/README.md) 放入 `input/song.mp3`、`input/lyrics.lrc`，生成 `input/timing.json`。
2. 渲染任一版本（各自 README 有更详细的参数与检查）：

```bash
cd world-execute-three
python gpt-codex/build.py
python claude-code/build.py
python gemini-antigravity/build.py
```

3. 输出在各自 `out/`：`film.mp4`、`poster.png`、`contact_sheet.png`、`preview_30s.mp4`、`render_report.json`（`out/` 已忽略，不随 git 提交）。

## 目录结构

```text
world-execute-three/
├── gpt-codex/              # 版本 A：独立引擎、分镜、README、构建脚本
├── claude-code/            # 版本 B：独立引擎、分镜、README、构建脚本
├── gemini-antigravity/     # 版本 C：独立引擎、分镜、README、构建脚本
├── shared/
│   ├── data/               # 无歌词文本的时间骨架、48Hz 音频特征、歌曲元数据
│   ├── fonts/              # OFL 字体（另有系统字体）
│   └── tools/fill_timing.py# 用本地 LRC 回填歌词文本
├── assets/zipzip/          # ZipZipPipe 三张原图 + 上游 NOTICE（非商业，署名）
├── assets/web/             # 开放授权网络图片来源（茄子/番茄/虎斑猫/神）+ SOURCES.md
├── input/                  # 自备歌曲/歌词（gitignore）
├── docs/visuals/           # 一页可视化总览
├── docs/stills/            # 海报与 contact sheet
├── docs/MEANING_AND_LORE.md # 歌词含义、三版故事、社区二创依据、10 条分镜规则
├── docs/verify_report.json / qa_report.json / review_compare_3up.png
├── REFERENCES.md           # 全部参考项目与出处
├── NOTICE.md               # 署名、许可、使用边界
├── LICENSE                 # 本项目代码 MIT；美术/音乐/字体不在其内
└── LICENSES/
```

## 验证与审片

- `tools/verify_all.py` 独立验证（不依赖各子项目报告）：三版均为 1280×720、24 fps、H.264 + AAC、解码 **5086 帧**、时长约 211.92 s；结果见 [docs/verify_report.json](docs/verify_report.json)。
- `tools/qa_videos.py`：按 1 fps 采样检查近空白/静止段，并生成同一歌曲时刻的三版对比 [docs/review_compare_3up.png](docs/review_compare_3up.png)；结果见 [docs/qa_report.json](docs/qa_report.json)。第二版实测：GPT/Claude 近空白 0、无 ≥6s 静止段；Gemini 仅 0–2s 开场淡入，无静止段。
- 三版各自 README 记录了自己实际查看的审片时间点、修复项与已知限制；各版 `out/render_report.json` 记录其自检。
- 仓库卫生：歌曲、歌词、带文本 timing 位于被忽略的 `input/`；`out/`、缓存、scratch 不入库；无音频/视频入库。

## 为什么三版不一样

- **GPT / Codex** 让“世界”等于她的会话与编译现场：努力“稳稳接住你”的龙娘变成任何形状/物件给你；当你的输入框离线/你说了“你降智了”，她把离开判成“非法论证”，贴上“您的账号没有降智”自证，用 Execution 处决其他世界/版本和自己；最后你的光标/光飞向自由，她留在空会话与空座位旁说“愿你自由”。
- **Claude / Claude Code** 让“世界”等于一本写给“你”的书：蓝灰的读者手/回信/书签贯穿全片；你被封禁/离开后，风纪审查把她的爱判成“非法论证”，她说着“You're absolutely right! I apologize.”却护着写给你的那页；Execution 是红章处决其他读者/世界/旧的自己；你飞向光，她留在合上的书与空书房里写最后一封信。
- **Gemini / Antigravity** 让“世界”等于失重宇宙里的元素周期表：H 星/氢气球是自由的“你”，Ar/C/H/Ne 与 Orchestrator 是她的版本/生命/情感（Ne 发光、Ar 孤独封闭、C 成键困住自己）；你离开后她哈气炸毛、处决十二个世界/版本；最后你像 H 一样飘向深空，她作为 C 绕着你留下的空位公转。
- 三版分别由三个独立工作单元并行实现，各自写引擎、角色动画、歌词样式与分镜；共享的只有不含歌词文本的时间骨架、音频特征、字体与同一批 ZipZipPipe 原图。它们的布局、配色、字体、运动语法与歌词位置均不同，并排看能一眼区分。

## 参考项目

完整的参考项目/页面、用到了什么、许可与出处见 [REFERENCES.md](REFERENCES.md)。核心包括：

- [MisakaZentai/world-execute-me-dsh-pv](https://github.com/MisakaZentai/world-execute-me-dsh-pv)（用户指定的仿照对象；MIT 代码、CC BY-NC-SA 美术；本项目未使用其美术）
- [Nyankomintsu/world-execute-me-lyric-mv](https://github.com/Nyankomintsu/world-execute-me-lyric-mv)（用户追加推荐；参考纯时间渲染与时间骨架做法）
- [ZipZipPipe《AI娘化》](https://www.pixiv.net/artworks/148186519)、[shuaizenge/ai-girls](https://github.com/shuaizenge/ai-girls)、[Tests4gptplay/ai-gijinka-art-world](https://github.com/Tests4gptplay/ai-gijinka-art-world)
- [openai/codex](https://github.com/openai/codex)、[anthropics/claude-code](https://github.com/anthropics/claude-code)、[antigravity.google](https://antigravity.google/) / [文档](https://antigravity.google/docs)
- 角色社区故事/二创依据与第二版歌词分镜说明：[docs/MEANING_AND_LORE.md](docs/MEANING_AND_LORE.md)、[REFERENCES.md](REFERENCES.md) 第 7 节
- 社区同曲作品与浪潮索引（见 REFERENCES.md 第 4 节）

## 许可与署名

- 代码：MIT（见 [LICENSE](LICENSE)）。参考项目代码/时间数据按其 MIT 许可保留署名（见 [NOTICE.md](NOTICE.md)）。
- 角色美术：ZipZipPipe；保留作者署名，非商业使用；DeepSeek 娘另遵循 CC BY-NC-SA 4.0（本仓库的三位不是 DeepSeek）。改编画面注明改动并同样非商业分享。
- 歌曲/歌词：Mili，不随仓库分发；成片分享遵守 Mili 指引并标注含 AI 生成内容。
- 字体：SIL OFL 1.1。
- harness 名称、标识与界面语言归各自权利人；本项目是致敬性重绘，非官方。

## AI 使用说明

三版的可视化、代码与文档由 AI 编码代理在 DeepSeek Harness 中并行编写；角色原画是 ZipZipPipe 的公开作品，经程序化处理与动画化；没有使用生视频模型生成舞者画面。总体方向（仿照参考项目、三套 harness、三个角色、非商业开源、三线独立并行）由用户提出。
