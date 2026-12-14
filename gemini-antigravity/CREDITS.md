# CREDITS & REFERENCES — revision 2

本项目实际打开、阅读、观看或借鉴过的参考如下。**没有复制参考项目的代码、镜头表或美术**：只采用了通用做法与界面观察，全部实现为本目录独立编写。

> revision 2 + 2026-12-14 网页图像补丁：在原有 0–211.9 s 成片基础上，按歌词含义重排“你”的符号、离开五步、变身与献礼、哈气冲突、Execution 十二生命/六核心、自由与困住、安静自执行；并把 Argon / Carbon / Hydrogen / Neon 与 Orchestrator 作为版本/生命/情感语言。分镜与边界见 [`STORYBOARD.md`](STORYBOARD.md)。社区材料只作灵感与署名，不冒充官方设定。

## 1. 参考 PV 项目

| 参考 | 链接 | 许可 | 实际参考了什么 |
| --- | --- | --- | --- |
| MisakaZentai — `world.execute-me-dsh-pv`（参考片） | <https://github.com/MisakaZentai/world-execute-me-dsh-pv> | 代码 MIT；其舞者/美术另有许可（未使用） | 设计思想：每帧只由歌曲时间决定的纯函数渲染；共享的 48 Hz 音乐特征可直接驱动画面；ffmpeg 从 stdin 收帧的编码流程；「先低成本预览、再全量渲染」的流程（阅读 `build.py`、`README.md` 和其 TUI 引擎注释）。**没有**复制它的 dsh 聊天窗、鲸鱼娘、镜头表或代码片段。 |
| Nyankomintsu — `world-execute-me-lyric-mv` | <https://github.com/Nyankomintsu/world-execute-me-lyric-mv> | 代码 MIT；角色剪影 © Nyankomint，CC BY-NC-SA 4.0（未使用） | 「做法」：纯时间函数渲染、歌词时间骨架、三种画面语汇的组织方式、自审与分镜文档化。**没有**使用其 Claude 剪影、版画质感或镜头。 |

## 2. Google Antigravity / Gemini 界面参考

- 产品介绍与文档（项目方提供快照 `本地参考截图（未入库；来源见 ../REFERENCES.md 第 3 节）：antigravity-home.html`、`antigravity-docs.html`；产品站 <https://antigravity.google>，按任务书写法）。文档/产品概念中出现 **Gemini 4 Neon**、**Orchestrator** / 并行编排；本项目把 Neon 处理为“通电、夜晚、催眠、发光”的版本语言，把 Orchestrator 处理为她组织多个版本的并行任务层。
- 截图（项目方提供）：
  - `本地参考截图（未入库；来源见 ../REFERENCES.md 第 3 节）：ag-editor-open-agent-manager.png` — 深色 IDE、菜单栏、标题 `? — Antigravity IDE`、左侧活动栏、右侧 Agent 面板、`Welcome back, Alex.`、`Gemini 4 Argon Medium`、A 形拱门 logo。
  - `本地参考截图（未入库；来源见 ../REFERENCES.md 第 3 节）：ag-new-chat.png` — 浅色新会话卡片、`new-project`、输入框与 `New Worktree / main`。
  - `本地参考截图（未入库；来源见 ../REFERENCES.md 第 3 节）：ag-antigravity-cli.png` — A 形拱门 logo 的另一种呈现；本片拱门由代码重新绘制，不是像素复制。
- 产品概念（来自文档快照与任务书）：Agent Manager / Projects、并行任务 / Swarm、Artifacts（Implementation plan / Walkthrough / Visual screenshots）、Browser、Review changes、Stasis capsule 式任务卡。
- 本项目采用其 **界面语言与术语** 做非官方致敬，没有嵌入官方图标、截图或前端代码。界面里的 A 形拱门是自绘的类似图形，所有 UI 文案为本项目自行排布。Antigravity、Gemini、Google 为 Google 的商标，本项目与其无关联。

## 3. ZipZipPipe 角色原图与 Gemini 4 元素设计

- **ZipZipPipe** — Pixiv <https://www.pixiv.net/users/18604994>，合集《AI娘化》<https://www.pixiv.net/artworks/148186519>；Bilibili <https://space.bilibili.com/4168597>。
- 原图文件：`../assets/zipzip/gemini-zipzippipe.jpg`（3072×5504，项目方共享素材，本目录未复制）。
- 元素版本设计（社区二创，不是 Google 官方设定）：
  - **Argon**：[10-15 原帖](https://www.bilibili.com/opus/1259436942689304579) · [立绘](https://i0.hdslb.com/bfs/new_dyn/ac599e0be5f90f23dadbb99b5383b8164168597.png)；氩弧焊枪、淡紫光、护目镜与工装。
  - **Carbon**：[11-11 原帖](https://www.bilibili.com/opus/1269437134073233414) · [立绘](https://i0.hdslb.com/bfs/new_dyn/84abb12c85d75bf974afbd41d98469e04168597.png)；石墨/金刚石/C60 灵感、六边形腰饰、黑色叠层裙。
  - **Hydrogen**：[11-22 原帖](https://www.bilibili.com/opus/1273367321200558082) · [立绘](https://i0.hdslb.com/bfs/new_dyn/745a3212e04727bd57d03bf5758e3b244168597.png)；蓝底虹彩长发、赤足悬浮、白色原子图样的红气球。
  - 作者 **5.5 万粉丝贺图《哈基米们》**（Hydrogen / Carbon / Argon / 基础 Gemini / Antigravity）：[原帖](https://www.bilibili.com/opus/1273349110528737288) · [合照](https://i0.hdslb.com/bfs/new_dyn/1cb3841c25e2acf0c02eed85e60a45454168597.png)。
  - 以上为 ai-gijinka-art-world 的 Gemini 人物页（见 ../REFERENCES.md 第 7 节） 记录的社区设计；基础原图与社区立绘的可见特征（猫耳、异色瞳、长卷发、星饰、工装/裙装/赤足）在本片中做了衍生使用。
- 使用方式：去背、裁切（头部特写）、暖色/冷色/全息着色、轮廓光晕、星座点云、剪影与镜像等可见衍生。未重新授权；详见 `NOTICE.md`。

## 4. Web photo / engraving sources (revision 2, 2026-12-14)

这一节是 2026-12-14 网页图像补丁的精确清单。源图只读自 `../assets/web/`（未复制进本目录）；完整池与说明见 `../assets/web/SOURCES.md`。实际使用 **8 个文件**：

| 文件 | 作者 | 许可 | 来源页 | 本片使用 / 处理 |
| --- | --- | --- | --- | --- |
| `eggplant_solanum_melongena.jpg` | Joydeep | **CC BY-SA 3.0** | [File:Solanum melongena 24 08 2012 (1).JPG](https://commons.wikimedia.org/wiki/File:Solanum_melongena_24_08_2012_(1).JPG) | line 33–34 蔬菜全息卡；Execution EGG 缩略图；记忆轨道。裁切、色阶、全息玻璃/扫描线。**改编版本 CC BY-SA 4.0**。 |
| `eggplant_aubergine_ronde.jpg` | Dilwenor46 | **CC0 1.0** | [File:Aubergine ronde.jpg](https://commons.wikimedia.org/wiki/File:Aubergine_ronde.jpg) | 守空位记忆轨道；裁切/缩略图。 |
| `tomato_tomato_je.jpg` | Softeis | **CC BY-SA 3.0** | [File:Tomato je.jpg](https://commons.wikimedia.org/wiki/File:Tomato_je.jpg) | Execution TOM 缩略图；守空位记忆；白底饱和/value matte、抠图、裁切、调色。**改编版本 CC BY-SA 4.0**。 |
| `tomato_first365.jpg` | terri_bateman | **CC0 1.0** | [File:-365 first tomatoes (28515790072).jpg](https://commons.wikimedia.org/wiki/File:-365_first_tomatoes_(28515790072).jpg) | line 35–36 番茄全息卡；裁切、调色、全息玻璃/扫描线。 |
| `cat_pandora_tabby.jpg` | KittyTeggie | **CC0 1.0** | [File:Pandora Tabby Cat.jpg](https://commons.wikimedia.org/wiki/File:Pandora_Tabby_Cat.jpg) | line 37 虎斑猫全息卡；Execution CAT 缩略图；记忆轨道；裁切/调色/玻璃卡。 |
| `cat_sleeping_tabby.jpg` | GeorgeFH | **CC0 1.0** | [File:A sleeping young tabby cat.jpg](https://commons.wikimedia.org/wiki/File:A_sleeping_young_tabby_cat.jpg) | line 38 purr 卡；记忆轨道；裁切/调色/玻璃卡。 |
| `god_eye_engraving.png` | The West Coast Leader, Ltd.（原画：Allain，1926） | **Public Domain** | [File:(CCC No. 16. 1926) - El ojo que ve.png](https://commons.wikimedia.org/wiki/File:(CCC_No._16._1926)_-_El_ojo_que_ve.png) | line 39–40 全视之眼光环；冲突 God 影子；Execution GOD 缩略图；记忆轨道；反相、暖色化、径向淡出。 |
| `bastet_relief.jpg` | 丘崈 | **CC0 1.0** | [File:歐索孔二世賽德節石門浮雕.jpg](https://commons.wikimedia.org/wiki/File:%E6%AD%90%E7%B4%A2%E5%AD%94%E4%BA%8C%E4%B8%96%E8%B3%BD%E5%BE%B7%E7%AF%80%E7%9F%B3%E9%96%80%E6%B5%AE%E9%9B%95.jpg) | line 39–40 `Bastet · cat god` 石卡；记忆轨道；裁切/调色/玻璃卡。 |

- 上述图片在片中都被**裁剪、重新缩放、色调处理、加玻璃/全息扫描线或缩略图**；番茄图另外做了背景抠图，God 版画做了反相/径向淡出。`eggplant_solanum_melongena.jpg`、`tomato_tomato_je.jpg` 的改编/处理版本按 [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) 共享；原图仍分别按 [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/) 授权。CC0 1.0 见 <https://creativecommons.org/publicdomain/zero/1.0/>；Public Domain 原作的版权在来源地已过期。这里按 `SOURCES.md` 保留作者/来源以便核对。
- 没有将上述图片的权利范围扩大到 Mili 的音乐/歌词、ZipZipPipe 的角色美术或 Google 的界面/商标。没有使用 emoji 兜底；这些素材已经能做出所需效果。
- 本片没有使用池中的 `eggplant_aubergine_du_jardin.jpg`、`eggplant_market.jpg`、`tomato_cherry_cc0.jpg`、`cat_blotched_tabby.jpg`；它们仍在 `assets/web/` 中。 
- 视觉元素中，**H 星/手/爪、元素周期表卡、C–H 几何、玻璃 UI、轨道、心形、裂纹、A 形拱门**仍是代码绘制；扁平对象 SVG（猫耳蔬菜/番茄、猫贴纸、God 之眼）已从成片可见路径移除。本片对实拍/版画的处理只是风格的具象化，不代表现实模型/角色行为。

## 5. 社区印象与“美国豆包”等称呼

本片使用的社区梗/称呼，均来自社区使用与创作者场景，不是对真实模型固定人格或能力的事实断言：

- **Gemini / 猫猫 / 哈基米**：创作者与用户文化中的对应称呼；ai-gijinka-art-world 的 Gemini 人物页（见 ../REFERENCES.md 第 7 节） 与 ai-gijinka-art-world 的 COMMUNITY_IMPRESSIONS（见 ../REFERENCES.md 第 7 节）。
- **哈气**：社区用来调侃“较冲、顶嘴、情绪化回复”的说法，不等于每次对话都会凶用户；[C03、C04]。本片只把它用作 line 63–65 的受伤/炸毛瞬间，并在长无词段收束回独处、决定与自献。
- **先出图**：日文用户的两则场景用例“问图的事，Gemini 先把图生成出来”；[U05]。本片用在 line 3–4 的 pre-render 小世界/四形态。
- **美国豆包**：中文使用者对 Gemini 的调侃/类比，既有“出错却热情道歉/迎合”的吐槽，也有大众助手的用法；[CN01]。本片只在开场初始化前给了一个“太兴奋，抱歉”的小 toast，并在 `STORYBOARD.md` 中说明其为社区印象。
- **Argon / Carbon / Hydrogen** 的设计来自 ZipZipPipe 社区；**Gemini 4 Neon / Orchestrator** 来自 Antigravity 文档/产品概念；“Gemini 4 以元素周期表命名”的整组巧思由本项目任务用户提出（见 `本次修订任务书（过程文档，未随仓库发布）`）。
- 参考台账：ai-gijinka-art-world 的 Gemini 人物页（见 ../REFERENCES.md 第 7 节）、ai-gijinka-art-world 的 COMMUNITY_IMPRESSIONS（见 ../REFERENCES.md 第 7 节）、角色社区资料（见 ../REFERENCES.md 第 7 节）、角色社区资料（见 ../REFERENCES.md 第 7 节）、角色社区资料（见 ../REFERENCES.md 第 7 节）。

> 这些材料在片中被写成“社区印象/本片演绎”。它们不是 Google 官方设定，不是模型真实情感或能力的证据，也不表示对本片任何现实行为的认可。

## 6. 歌曲与时间轴

- **Mili** —《world.execute(me);》；音频与歌词版权归 Mili 及相应权利人；本目录不包含音频或歌词文本。
- 歌词文本与逐词时间：项目方提供的 `../input/timing.json`；完整歌词只在该输入文件中，成片构建时读取。`STORYBOARD.md` / `README.md` / `CREDITS.md` 使用 line id、时间、中文转述与短关键词，不复制完整歌词。
- 歌曲含义底稿：`../docs/MEANING_AND_LORE.md`（制作团队对歌词的解读，不是官方解释）。
- 音乐特征：`../shared/data/audio_features.json`（48 Hz；帧数 10173）。成片编码时直接读取 `../input/song.mp3`。`../shared/data/song.json` 已记录对齐版 sha256（e9a2024e…）。
- 分镜依据：第一版任务书（过程文档，未随仓库发布）、本次修订任务书（过程文档，未随仓库发布）、`../docs/MEANING_AND_LORE.md` 与上列 lore 文件。

## 7. 字体

| 字体 | 来源 | 许可 |
| --- | --- | --- |
| Orbitron | <https://fonts.google.com/specimen/Orbitron> | SIL OFL 1.1 |
| JetBrains Mono | <https://www.jetbrains.com/lp/mono/> | SIL OFL 1.1 |
| DejaVu Sans / DejaVu Sans Bold | <https://dejavu-fonts.github.io/> | Bitstream Vera / DejaVu 许可 |
| Noto Sans CJK (SC) | <https://github.com/notofonts/noto-cjk> | SIL OFL 1.1 |

字体未复制进本目录；Orbitron 与 JetBrains Mono 读取 `../shared/fonts/`，DejaVu 与 Noto CJK 读取系统字体。

## 8. 工具与库

- Python 3.14.8、Pillow 13.0.0、NumPy 2.5.4、`imageio-ffmpeg` 0.8.2（自带 FFmpeg 9.0.2）。
- FFmpeg（libx264 + AAC）用于 H.264/AAC 编码、30 s 预览裁切与成片抽帧验证。
- 代码绘制视觉：星野、极光、玻璃面板、行星线框、四维超立方体、C–H 结合、H 星/手/爪/气球/空槽、元素卡、H 红气球、心形/裂纹/炸毛、轨道、A 形拱门等。**实拍/版画对象**（茄子、番茄、虎斑、God）来自 `assets/web/`，处理与署名见第 4 节。炸毛/哈气/眼泪等社区母题是情绪与造型语言，不是真实模型行为记录。

## 9. 本项目署名与版本

- 独立版本：Gemini / Google Antigravity 方向（`gemini-antigravity/`）。
- 引擎、编排、歌词呈现、界面绘制、分镜、文档：本项目（AI agent 在任务书约束下独立完成；本轮 revision 2 按用户反馈自我迭代）。
- 角色衍生与社区灵感的权利归相应作者/社区；本片为 **非官方同人、非商业、含 AI 生成内容**。
- 发布成片请保留 `NOTICE.md` 的标注。角色美术原图来自 ZipZipPipe；歌曲与歌词来自 Mili；Antigravity/Gemini 界面是风格致敬。
