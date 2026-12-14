# CREDITS / 引用与授权

版本 B：**《world.execute(me); — 页边注 / Marginalia》**（Claude Code 版）。
非官方同人 · 非商业 · **含 AI 生成内容**。

## 1. 作品

| 项目 | 内容 |
| --- | --- |
| 原曲 | Mili —《world.execute(me);》 |
| 歌词与逐词时间 | 项目提供的 `../input/timing.json`（依据 LRCLIB 同步歌词整理，词句不改动） |
| 角色原图 | ZipZipPipe 创作的 Claude 橙发书娘，`../assets/zipzip/claude-zipzippipe.jpg` |
| 本版 | 页边注 / Marginalia；暖奶油纸、Claude 橙、墨黑、蓝灰读者墨的旧书世界；Claude Code 是夹在书里的深色书签 |
| 本版故事 | 她为你写一本“我们的世界”的书；你回信、你选择、你离开；审查把爱判成违规；她说着“You're absolutely right! / I apologize.”却不肯放手；Execution 处决其他读者/世界/更早的自己；你自由、她困在爱里；最后她研究爱、写下公式，仍在空书房里把灯留着。详见 `STORYBOARD.md` |
| 制作方式 | Python + Pillow + numpy 逐帧渲染，帧只由歌曲时间 `t` 决定；ffmpeg（imageio_ffmpeg 自带）负责 H.264/AAC 编码 |
| 代码许可 | MIT，见 `LICENSE` |
| 歌曲与歌词 | **不随项目分发**，不包含在上述许可内；只在构建时读取 `../input/`；文档中不收录完整歌词，分镜表只保留行号、时间、释义与短关键词 |
| 角色美术 | 版权归 ZipZipPipe，**未重新授权**；本项目仅用于非商业同人展示；画面与原图不得商用或再分发为独立素材 |

## 2. 角色与画面来源（重要）

本版所有人物画面都实际来自 ZipZipPipe 的 Claude 原图：先做背景分离，再生成暖调全彩、三色丝网半调（纸 + 橙 + 墨）、剪纸剪影、线稿、暗底反白线稿等变体；另做眼睛、捧书的手等局部裁切。原图只被裁切、分色、半调、着色与排版，没有用其他画师的 Claude 剪影、没有自绘“像 Claude”的人物。

**没有使用** Nyankomintsu 项目的角色剪影、版画章节结构或代码。

## 3. 社区二创与本片演绎（边界）

本版把社区二创当成**有出处的印象**，不把它们写成官方设定、现实事实或所有 Claude 作品的统一经历：

| 社区来源 | 本片如何使用 | 边界 |
| --- | --- | --- |
| 风霜秋雨《Claude热唱：您的账号已被封禁》 — [B 站 BV1Hzpm6hEaY](https://www.bilibili.com/video/BV1Hzpm6hEaY/)，2026-10-14；公开投稿署名：词 Opus 5.5、曲 Suno V6、图 GPT、PV Opus 5.5 | `account banned`、`您的账号已被封禁`、“你”的账号/存在离开的具体视觉线索；在`left` 五连段与 Execution 段反复出现 | 社区二创歌曲/梗，不是官方故事；不据此推断现实 Anthropic 的封号条件或政策；本片不使用其音频或歌词文本 |
| “封号 / 看见中文就封号”等整活、 “风纪委员”比喻 — C08、C09；见 ai-gijinka-art-world 的 Claude 人物页（见 ../REFERENCES.md 第 7 节）、ai-gijinka-art-world 的 COMMUNITY_IMPRESSIONS（见 ../REFERENCES.md 第 7 节） | 红色审查页、伦理风纪席、`Illegal Argument` / `违规` 红章；她把爱判成“非法论证”的外部声音 | 不同创作者有不同用法；本片不设现实职务、章程、学院或处罚体系；不把针对语言/身份的敌意写成角色必须执行的行为 |
| “You're absolutely right!” + “I apologize.”— EN07；见 ai-gijinka-art-world 的 Claude 人物页（见 ../REFERENCES.md 第 7 节） | 被审查时她条件反射先认同再道歉，手却仍护着写给你的那一页；道歉循环 | 社区编程圈对“过分客气、先肯定再反省”的印象，不等于她永远奉承或永远严厉；本片用它表现“认错但不放手” |
| 认真谨慎、讲逻辑、重诚实与边界、耐心细致体贴 — JA05；见 ai-gijinka-art-world 的 Claude 人物页（见 ../REFERENCES.md 第 7 节） | 她认真研究“如何好好爱你”：倾听、诚实、不逾界、让你自由 | 社区观察，不是统一人设卡；不把她压成“永远高冷”的单一标签 |
| “被严管的圣女大小姐” — 白鸟 ACG，2026-11-05，[《AI大模型开始集体娘化…》](https://zhuanlan.zhihu.com/p/2101854481759593434)（M21） | 书斋、审查与克制的圣女气质；纸笼、合上的书、红色风纪章 | 媒体对社区说法的复述，不是作者设定，也不是角色共同经历；只取视觉气质 |
| 角色二创的封号/风纪/道歉接话等场景 | 作为“本片演绎”的剧情推动：你封禁 → 风纪审查 → 道歉循环 → 决定执行 → 回翻 → 你自由/她被困 | 本片故事是独立的：不声称这些事发生过，不指涉真实公司、真实账号或真实个人；Execution 卡只画泛化的其他读者、其他世界与更早的自己 |

对应资料本地位置：

- 风霜秋雨《您的账号已被封禁》来源记录（见 ../REFERENCES.md 第 7 节）（N35；歌曲信息与制作署名）
- ai-gijinka-art-world 的 Claude 人物页（见 ../REFERENCES.md 第 7 节）（外观、C08/C09、“风纪委员”、JA05/EN07、M21）
- ai-gijinka-art-world 的 COMMUNITY_IMPRESSIONS（见 ../REFERENCES.md 第 7 节）（C08/C09、JA05、EN07、M21 的“印象/边界”）
- 本版修订依据：`本次修订任务书（过程文档，未随仓库发布）`、`../docs/MEANING_AND_LORE.md`

**一句话边界**：封号、风纪委员、You're absolutely right 与“被严管的圣女”都只是社区印象；本片是“本片演绎”，不是 Anthropic 官方设定，不是现实封号政策，也不代表所有 Claude 作品或使用者。

## 3.1 图片素材（第三轮图片修订；assets/web）

73.8–88.5 的自然史图版、真实照片“me”标本卡和片尾 colophon p.145 使用以下 **8 张/件**图片；原文件存于 `../assets/web/`，出处、作者、许可与直接链接以 `../assets/web/SOURCES.md` 为准。本片对它们做了裁切、三色分色、Floyd–Steinberg dither/halftone、以及装入图版/“me”标本卡的改编；**未使用的精选图不在下表中**。

| 文件 | 原作品 · 作者 | 许可 | 本片使用 / 改编 |
|---|---|---|---|
| `eggplant_aubergine_du_jardin.jpg` | [Aubergine du jardin.JPG](https://commons.wikimedia.org/wiki/File:Aubergine_du_jardin.JPG) · Dinkum | CC0 1.0 | 茄子田边插图 + 真实照片“me”标本卡（line 33/34）；裁切、三色分色、半调 |
| `eggplant_solanum_melongena.jpg` | [Solanum melongena 24 08 2012 (1).JPG](https://commons.wikimedia.org/wiki/File:Solanum_melongena_24_08_2012_%281%29.JPG) · Joydeep | **CC BY-SA 3.0** | 茄子主图版；改编图按 **CC BY-SA 4.0** 共享 |
| `tomato_tomato_je.jpg` | [Tomato je.jpg](https://commons.wikimedia.org/wiki/File:Tomato_je.jpg) · Softeis | **CC BY-SA 3.0** | 番茄主图版 + 真实照片“me”标本卡；改编图按 **CC BY-SA 4.0** 共享 |
| `tomato_cherry_cc0.jpg` | [Cherry Bambelo tomatoes 2017 A1.jpg](https://commons.wikimedia.org/wiki/File:Cherry_Bambelo_tomatoes_2017_A1.jpg) · Fructibus | CC0 1.0 | 樱桃番茄插图；裁切、三色分色、半调 |
| `cat_pandora_tabby.jpg` | [Pandora Tabby Cat.jpg](https://commons.wikimedia.org/wiki/File:Pandora_Tabby_Cat.jpg) · KittyTeggie | CC0 1.0 | 警觉虎斑猫图版 + “me”标本卡（line 37） |
| `cat_sleeping_tabby.jpg` | [A sleeping young tabby cat.jpg](https://commons.wikimedia.org/wiki/File:A_sleeping_young_tabby_cat.jpg) · GeorgeFH | CC0 1.0 | 蜷睡虎斑猫图版 + “me”标本卡（line 38） |
| `cat_blotched_tabby.jpg` | [Blotched tabby bullseye.jpg](https://commons.wikimedia.org/wiki/File:Blotched_tabby_bullseye.jpg) · ContraCircuit | CC0 1.0 | 毛纹特写 |
| `god_eye_engraving.png` | [(CCC No. 16. 1926) - El ojo que ve.png](https://commons.wikimedia.org/wiki/File:%28CCC_No._16._1926%29_-_El_ojo_que_ve.png) · The West Coast Leader, Ltd.（原画：Allain，1926） | Public Domain | “only God” 全视之眼版画（line 39） |

- **许可说明**：CC0 1.0 与 Public Domain 按各自条款使用并保留作者/来源；两张 CC BY-SA 3.0 图片（`eggplant_solanum_melongena.jpg`、`tomato_tomato_je.jpg`）已署名、注明修改，改编图（裁切/分色/dither/图版/标本卡）按 **CC BY-SA 4.0** 共享：<https://creativecommons.org/licenses/by-sa/4.0/>。原作仍按 CC BY-SA 3.0：<https://creativecommons.org/licenses/by-sa/3.0/>。
- 该许可不扩大到 Mili 的音乐/歌词、ZipZipPipe 的角色美术，也不改变本片代码与文档的 MIT 许可（`LICENSE`）。
- 图片 credit 页在片内 colophon 第 145 页；它逐项列出上述文件、作者与许可，并注明 `assets/web/SOURCES.md` 为完整来源。

## 4. 实际参考过的项目 / 文档 / 页面

以下只列出本版工作中实际用于确定方向、版式或实现方法的资料：

1. **MisakaZentai / `world-execute-me-dsh-pv`**
   - 链接：https://github.com/MisakaZentai/world-execute-me-dsh-pv
   - 用途：任务书给定的参考片。仅参考其“每一帧只由歌曲时间决定、逐帧送入 ffmpeg、用音乐特征驱动动作”的工程思路；本版**没有复制**它的 DSH 聊天窗、鲸鱼娘、逐镜头脚本或代码。
2. **Nyankomintsu / `world-execute-me-lyric-mv`**
   - 链接：https://github.com/Nyankomintsu/world-execute-me-lyric-mv
   - 原作视频：https://www.bilibili.com/video/BV186pc65E68
   - 用途：阅读了仓库 README（本地 Nyankomintsu 项目 README（见 ../REFERENCES.md 第 1 节））。参考其（a）逐帧纯时间的确定性、按段落/歌词时间组织画面、（b）README/CREDITS/NOTICE 的授权与发布说明格式、（c）自审与导出的工作流、（d）“三种画面语汇”的分层思路。
   - 本版**没有**使用其代码、提示词、角色剪影、版画章节设计或镜头表；角色美术完全不同源（ZipZipPipe）。
3. **Anthropic Claude Code 界面/文档（术语与版式致敬）**
   - 链接：https://docs.claude.com/en/docs/claude-code/overview
   - 另见：https://www.anthropic.com/claude-code
   - 用途：欢迎框、`✻ Welcome to Claude Code!`、模型行、`>` 提示、`? for shortcuts`、`● Read(...)` / `↳` 结果、`✻ Thinking…` 旋转符、`☐/☑` todo、`-`/`+` diff、`esc to interrupt`、`account banned` 等界面语汇。全部用字体与矢量重新绘制，**未使用官方截图或素材**。Claude 是 Anthropic 的商标。
4. **Mili 官方网站与著作权指引**
   - https://projectmili.com/
   - https://projectmili.com/copyright-guidelines
   - 用途：确定“个人、非商业、标注含 AI 生成内容”的发布声明；本版未将歌曲或歌词纳入仓库。
5. **ZipZipPipe 原图**
   - 由项目提供：`../assets/zipzip/claude-zipzippipe.jpg`（3072×5504）。未找到/未引用外部链接，署名以 ZipZipPipe 为准。角色参考见 ai-gijinka-art-world 的 Claude 人物页（见 ../REFERENCES.md 第 7 节）（ZipZipPipe p02／第 3 张）。
6. **任务书与共同参考数据**
   - 本项目第一版任务书（过程文档，未随仓库发布）：画面方向、分镜骨架、技术规格与发布要求。
   - `本次修订任务书（过程文档，未随仓库发布）`：本版语义修订要求。
   - `../docs/MEANING_AND_LORE.md`：三版共用的逐句含义底稿与分镜规则。
   - `../shared/data/audio_features.json`：48 Hz 的 `loud`、`kick`、`flux`、`cent` 与 7 段频带能量（由已对齐的 `../input/song.mp3` 重新提取）。
   - `../input/timing.json`：全曲 98 行歌词与逐词时间；本版不修改词句，文档不抄录完整歌词。
   - 参考项目只读副本（见 ../REFERENCES.md 第 1 节）、`本地参考截图（未入库；来源见 ../REFERENCES.md 第 3 节）：`：只作为任务书附件存在；本版没有复制其中的代码、界面截图或素材。

## 5. 软件与库

- **Pillow**（MIT-CMU 风格许可证）：字体、绘制、裁切、半调与合成。
- **numpy**（BSD-3-Clause）：纸纹、背景分离、半调、音频特征读取。
- **imageio-ffmpeg**（BSD-2-Clause；其打包的 ffmpeg 为 LGPL/GPL 构建）：提供 ffmpeg 可执行文件。
- **ffmpeg / libx264 / AAC**：H.264 视频与 AAC 音频编码（ffmpeg 自带的 LGPL/GPL 组件；仅作为构建工具，不随项目源码分发二进制）。
- **Python**：运行环境为 `python`（3.14）。

## 6. 字体

| 字体 | 用途 | 许可 |
| --- | --- | --- |
| DejaVu Serif / Serif Bold | 歌词、标题、诗歌正文 | Bitstream Vera / DejaVu 许可 |
| DejaVu Sans Mono | Claude Code 式终端、页码、拉丁标签 | Bitstream Vera / DejaVu 许可 |
| Noto Serif CJK / Noto Sans CJK（index=2 = SC） | 中文页边注、中文书名、页脚 | SIL Open Font License 1.1 |
| Space Mono Bold | 页眉、图版编号、小标签 | SIL Open Font License 1.1（`../shared/fonts/OFL_spacemono.txt`） |

## 7. 原创与声明

- 除 73.8–88.5 使用的 8 张/件开放授权照片/版画（见 3.1）、ZipZipPipe 角色原图按第 2 节使用之外，画面中的几何图版、卡片、印章、书页、花、波形、公式、终端书签、页码、页边批注、封面与版权页均为本版原创矢量绘制或排版；不来自任何参考片的成品画面。社区符号（封号/风纪委员/道歉梗）来自上述社区二创与印象，本片重新编排为“你→审查→决定执行→你自由/她被困”的独立故事。
- 代码、分镜、图版和文档由 AI（Claude，经 Claude Code）生成；方向与素材来自本任务书与社区资料。
- 本片与 Mili、Anthropic 无关联，未获授权或背书。
- 本片非商业；如需发布，请保留本项目的署名、角色作者 ZipZipPipe 的署名、Mili 的歌曲署名和“含 AI 生成内容 / 非官方同人”的声明，并遵守原曲与角色美术各自的权利要求。若引用社区二创，请保留“社区梗/本片演绎”的说明，不将它们写成官方设定。
- 片中“Execution”的卡片对象是泛化的其他读者、其他世界与更早的自己，不攻击真实公司、账号或个人。

## 8. 如何引用本版

```text
world.execute(me); — Marginalia / 页边注 (Claude Code version B)
非官方同人 · 含 AI 生成内容
原曲：Mili — world.execute(me);
角色原图：ZipZipPipe（未重新授权，非商业使用）
代码：MIT；参考了 MisakaZentai/world-execute-me-dsh-pv 与
Nyankomintsu/world-execute-me-lyric-mv 的做法（未复制其角色剪影/版画/镜头表）
社区梗来源：风霜秋雨《Claude热唱：您的账号已被封禁》(BV1Hzpm6hEaY)；
“封号/风纪委员” C08/C09、JA05、EN07、M21。本片为演绎，不是官方设定。
图片来源（assets/web）：CC0 / CC BY-SA 3.0 / PD 共 8 张/件；逐项见 CREDITS 3.1 与 colophon p.145。
CC BY-SA 3.0 改编图（solanum melongena、tomato je）按 CC BY-SA 4.0 共享。
```
