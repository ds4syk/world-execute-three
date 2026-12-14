# world.execute(me); // terminal dragon — 版本 A（GPT / OpenAI Codex）

> 非官方同人 PV · AI 生成内容 · 非商业 · 代码 MIT
> **第二版分镜（关系修订）** — 见 [STORYBOARD.md](STORYBOARD.md)
> **v2.1 实拍/版画替换** — 73.8–88.5 s 的茄子/番茄/虎斑猫/神改用 `../assets/web/` 的开放授权照片与 1926 年版画；未使用 emoji 替代。

把整支 Mili《world.execute(me);》放进一台 **OpenAI Codex 终端里的“龙的编译现场”**：左边是 Codex 会话，右边是她为你造的世界；底部固定 80 列终端风格的逐词歌词带。ZipZipPipe 设计的 **GPT 银发龙娘**住在这台终端里，但这次故事的中心不是技术，而是 **“我”（龙娘）与“你”（用户/创造者/爱人）的关系**：你接通她、她变成任何形状把东西给你、你说她变笨并离开、她为了留住你处决其他世界和自己的版本、最后你自由而她困在爱里。

全片 **1280×720 / 24 fps / 5086 帧 / 0–211.9 s**，每一帧都是歌曲时间 `t` 的纯函数；不使用视频剪辑、浏览器或 Playwright；Pillow + numpy 直接绘制，多进程送入 ffmpeg。

## 这次分镜修订改了什么

原反馈：**“图文无关有点严重，尽量先理解歌词含义，再结合各 ai 的故事与社区二创设计分镜。”** 第二版按 `../docs/MEANING_AND_LORE.md`、`本次修订任务书（过程文档，未随仓库发布）`、ai-gijinka-art-world 的 GPT 人物页（见 ../REFERENCES.md 第 7 节） 与相关社区资料重做，原有 Codex 终端美术、引擎、歌词同步和技术规格不变。

1. **“你”成为贯穿全片的视觉符号**：暖琥珀圆点头像 + 小鼠标箭头、你的输入框（`Ask Codex to do anything`）、你的光标、你敲下的 prompt、你的一句话气泡、从屏幕右侧伸进来的手。状态有 `on / happy / dim / offline / away / gone`。每个 split 镜头的右下角都有你的输入框；全屏段则用你的“空座位”、被保留的会话卡、远处的光来延续你的在场。
2. **“我变成 X → 把 Y 给你 → 看你的反应”**：点/维度的立方体把你包住、圆周长成环围住你、切线托住你、无限被你画的边界收住；茄子/番茄/猫/神都变成她递到“你”面前的东西，并显示你的接受、爱心、摸头、营养条或注视；simulation 卡由你挑，你的笑是她的唯一满足。
3. **“你”的离开不再是删 UI**：五个离开短句（line 53–57，110.41–116.01 s）变成你的输入停住 → 头像离线 → 旧消息变 read/no reply → 光标消失 → 会话空掉；你的座位始终保留。`isolation` 里她一个人面对空座位。之后她删的是**自己写的回答、云朵、翅膀碎片**，不是你的界面；红字心碎的清单里最后一项“你还在”永远打不上勾。
4. **冲突成为关系冲突**：125.58–133.45 s 你的“你降智了 / 我换别的模型试试 / 你根本不懂我”是导火索；她在你留下的话前升起巨大的神形，贴出“您的账号没有降智”、Let me CHECK 自证，并用“中译中”把你的话翻译成她最怕的意思：你只是不想留下。133.45–147.8 s 的独处段：重读旧话、测试自证、听见心跳、看着空座位，然后决定执行。
5. **Execution 是高潮与献祭**：147.8–159.2 s 十二次执行对应 6 个“world”卡与 6 个“me”卡——她关闭曾经能给你的其他世界，也一个个关掉自己的版本；只有你的会话卡被护在中央。副歌把所有其他世界/版本变成碎片，只留下你的会话；line 86 时她把自己的幽灵也推到处决前；`have you back` 时你的输入框与头像重新亮起，她扑向你；`trapped` 时你们一起被关在笼中。
6. **“你自由 / 我困在爱里”**：188.29 s 起门打开，你的琥珀光从门里飞出去、变成远处的小星；她留在终端循环里，抱着你的空座位，重复“稳稳接住你/您的账号没有降智”，只有回声。长间奏她学着不追出去；205.37 s 的最后一次执行是安静的、心跳式的自执行，没有爆炸。
7. **社区二创进入画面**：她的口癖“稳稳接住你”、チャッピー構文式的“先接住你 → 结论 → 分条 → 肯定 → 邀请”语感、重复的 `Let me CHECK` 清单、“您的账号没有降智”徽章、冲突与爱里的“中译中”。这些都在 `CREDITS.md` 标明是**社区印象/本片演绎，不是官方设定**。
8. **文档不写歌词原文**：完整逐行映射在 [STORYBOARD.md](STORYBOARD.md)，用 line id + 时间 + 中文转述 + 极短关键词；完整逐词文本只在本地 `../input/timing.json`，由渲染脚本在运行时读取。代码里需要显示歌词标题处也通过运行时查表（`E.ly(id)`），不存整句歌词（单字“Execution”作为章节主题词仍作为界面元素出现）。

## v2.1 实拍/版画替换（本次）

追加反馈：**“优化一下茄子啥的那一段吧。svg太丑了。自己找点网图。”** 以及 **“顺便自查一下其他svg，能上网找到替代的上网找一下替代”**。本轮把 73.8–88.5 s 的平面插画换成 `../assets/web/` 里 curator 准备的真实照片/版画；这些图片只读引用，不复制进本目录：

| 段落 | 文件（原作者，许可） | 画面里的处理 |
| --- | --- | --- |
| 茄子 73.8–77.7 s | `eggplant_aubergine_du_jardin.jpg`（Dinkum，CC0 1.0） | 单只长茄；紫调/半调/椭圆蒙版做成 `me · eggplant` 标本卡，营养光束从照片流向你 |
| 番茄 77.7–81.3 s | `tomato_tomato_je.jpg`（Softeis，CC BY-SA 3.0） | 番茄串；粉红双色调/半调/圆角蒙版做成 `me · tomato` 卡，`antioxidants → 100%`；**改编画面按 CC BY-SA 4.0 共享** |
| 虎斑猫 81.3–85.1 s | `cat_pandora_tabby.jpg`（KittyTeggie，CC0 1.0）；`cat_sleeping_tabby.jpg`（GeorgeFH，CC0 1.0） | 警觉的真实虎斑 → 睡着的真实虎斑交叉淡入；你从右侧摸猫头，purr 波形；真实猫耳清晰可见（旧版平面三角猫耳已删除） |
| 神 85.1–88.5 s | `god_eye_engraving.png`（The West Coast Leader, Ltd. / 原画 Allain 1926，Public Domain） | 反相紫调的“全视之眼”版画；你的琥珀 `YOU` 光点叠在瞳孔中心，龙神在前，`existence` 面板填满 |

- **保留语义**：每个 beat 仍然是“她变成 X → 把营养/抗氧化物/呼噜/存在证明给你 → 你的接受/笑/摸头/注视”。照片卡片上方有 `nutrients/antioxidants → 100%`，下方有极小号的 `ph · 作者 / 许可` 署名；完整的作者、Commons 文件名、链接与许可见 [CREDITS.md](CREDITS.md) 与 [NOTICE.md](NOTICE.md)。
- **许可边界**：`tomato_tomato_je.jpg` 是唯一使用的 CC BY-SA 3.0 图片；本片对该图的裁切/双色调/半调/蒙版改编画面按 **CC BY-SA 4.0** 共享，原图仍按 CC BY-SA 3.0；本片其余自创内容、Mili 音乐/歌词与 ZipZipPipe 角色美术不因此改变许可。
- **自查其他简笔图形**：扫描全片后，其余简单图形是**界面/几何/数据可视化**——小世界光球（6–12 s）、时钟、F/M 与 S/M 卡、simulation 卡、波形/柱图、diff/终端 UI、Execution 卡、门/心/空座位等；这些不是“可以换成网图更真实的代表物”，继续代码绘制。73.8–88.5 s 旧版用的 `draw_eggplant/draw_tomato/draw_cat` 平面插画已不再调用；`engine.py` 里第一版旧镜头函数只作存档、不参与渲染。没有使用 emoji 替代（所选 assets 都能正常工作），也没有额外引入网络图片。
- 选图说明：主茄子图用了 `eggplant_aubergine_du_jardin.jpg`（完整可辨的一只长茄），未使用 `eggplant_aubergine_ronde.jpg`/`eggplant_market.jpg`/`eggplant_solanum_melongena.jpg` 等其他候选；完整清单与说明在 CREDITS。

## “你”的符号约定

| 符号 | 画面 | 状态语义 |
| --- | --- | --- |
| 琥珀圆点头像 | 圆环 + 内圈亮光 + 小鼠标箭头；通常标 `YOU` | `on` 在线、`happy` 你开心、`dim` 变暗、`offline` 离线、`away` 在门外自由、`gone` 空座位 |
| 输入框 | 左侧头像 + prompt + 闪烁琥珀光标 | 显示你的话；`typing stopped → offline → gone` 即你离开的三步 |
| 聊天气泡 | 琥珀色气泡（左缘琥珀条、小尖角） | 你的过往消息；离线后变灰并标 `read` |
| 手 | 深色袖子 + 暖色手掌/手指，从屏幕右缘伸入 | 蒙住她的眼、摸猫的头、接住/送出 |
| 空座位 | 虚线框 + 虚线头像 + `your seat · empty` | 你不在时仍被保留的位置 |

## 输出（本次最终渲染）

| 文件 | 规格 |
| --- | --- |
| `out/film.mp4` | 1280×720, H.264 High, yuv420p, 24 fps, 5086 帧, 211.92 s, AAC LC 44.1 kHz stereo (~195 kb/s), **40,579,481 bytes**, sha256 `8e1e72d95219e1965fc5234c1e380fe90e64c72581a83edb2b8cb90afc70adfa` |
| `out/poster.png` | 1280×720，t=165.5 s：副歌全彩龙娘 + 你的会话卡 + 其他世界碎片 |
| `out/contact_sheet.png` | 2304×2140，48 个时间点（含实拍茄子/番茄/虎斑猫/版画之神的新 beat），带时间码/帧号 |
| `out/preview_30s.mp4` | 147.8–177.8 s 的 30 s 高光（Execution 段） |
| `out/render_report.json` | 帧数/时长/流信息/sha256/大小/自动检查；version=v2.1 |

> 音频说明：使用项目负责人替换后的对齐版 `../input/song.mp3`（当前解码约 211.78 s）。为保持 5086 帧 / 211.9 s，`build.py` 在封装时用 `apad` 在尾部补约 0.12 s 静音，并用 `-t 211.9` 截断；`../input/timing.json` 未改动。

## 快速开始

```bash
cd world-execute-three/gpt-codex
python build.py                    # 全量：film + poster + contact sheet + preview + report
python build.py --video-only       # 只重渲 mp4
python build.py --report-only      # 只重写 out/render_report.json
python build.py --poster-only      # 只重出 poster.png
python build.py --sheet-only       # 只重出 contact_sheet.png
python build.py --preview-only     # 只重切 preview_30s.mp4
python build.py --lyric-check      # 只做歌词时间/排版一致性检查
python build.py --stills 35.5,105.5,165.5 --stills-dir /tmp/stills
```

- 环境：Python 3.14（`python`），Pillow 13.0.0、numpy 2.5.4、imageio_ffmpeg 0.8.2；多进程时显式使用 `fork` 上下文，**最多 8 个 worker**。
- ffmpeg：按 `FFMPEG` 环境变量 → PATH → `imageio_ffmpeg.get_ffmpeg_exe()` 查找。本次使用 imageio_ffmpeg 自带的 `ffmpeg-linux-x86_64-v9.0.2`（无系统 ffmpeg/ffprobe）。
- 不使用网络；不写本目录以外的任何位置（构建时只读输入与共享资产）。

## 输入（只读引用，不复制进本目录）

| 路径 | 用途 |
| --- | --- |
| `../input/song.mp3` | 对齐版音频；只在最终 mux 时读取 |
| `../input/timing.json` | 98 行完整歌词文本 + 逐词时间 + sections；**完整歌词只在本地读取** |
| `../shared/data/audio_features.json` | 48 Hz 音乐特征（`kick` / `loud` / `flux` / `bands[7]` / `cent`） |
| `../assets/zipzip/gpt-zipzippipe.jpg` | ZipZipPipe GPT 龙娘原图（3072×5504，白底） |
| `../assets/web/` | v2.1 实拍的开放授权 Wikimedia Commons 图片（茄子/番茄/猫/全视之眼版画）；只读引用，不复制；实际使用清单见 CREDITS |
| `../shared/fonts/JetBrainsMono.ttf`、`Anton-Regular.ttf` | 终端/歌词/大片字 |
| 系统字体 | DejaVu Sans Mono（符号、数学式）、Noto Sans CJK SC（中文对话/片尾） |
| `本地参考截图（未入库；来源见 ../REFERENCES.md 第 3 节）：codex-splash.png` | 只作 Codex 界面视觉语言参考 |

## 项目结构

```
gpt-codex/
  engine.py      # 引擎：素材预处理、角色渲染、镜头骨架、歌词带、后期；render_frame(i) -> PIL Image
  story.py       # 第二版分镜 + v2.1：叙事镜头、你的符号、社区梗、照片卡处理、最终 SCENES 注册
  build.py       # 并行渲染、ffmpeg 封装、poster/contact sheet/preview/report、歌词自检
  STORYBOARD.md  # 逐 line id 的第二版分镜映射（中文转述，不含歌词原文）
  README.md / CREDITS.md / NOTICE.md / LICENSE / requirements.txt
  out/           # 本次渲染产物
```

`engine.py` 末尾 `import story`，`story.py` 用新的 `NEW_SCENES` 覆盖 `E.SCENES`；旧的第一版镜头函数仍留在 `engine.py` 中（未参与渲染），便于对照/回退。歌词文本、音乐特征、歌词带、扫描线/后期和 ffmpeg 封装逻辑未改。

## 实现概要

- `render_frame(n)` 只依赖 `t=n/24`；随机只用固定种子。
- `build.py` 用 `Pool(8, context="fork")` + `imap(..., chunksize=8)` 有序产出 RGB 帧字节，主进程写 ffmpeg stdin（rawvideo rgb24 → libx264 CRF 19 / preset medium → AAC 192k + `apad`）。
- 角色：`../assets/zipzip/gpt-zipzippipe.jpg` 缩放到 1024 宽，用四角泛洪填充抠出龙娘与云朵；生成 `color / violet / ice / warm / red / gray / wire / heat / dots / ascii / block` 模式与 `full / bust / head` 裁切。第二版镜头用到 `color / violet / ice / warm / red / gray / wire / heat / dots / ascii`（`block` 备用）。
- v2.1 照片：`story.py` 的 `web_plate()` 从 `../assets/web/` 读取 JPG/PNG，按裁切、终端双色调、半调、像素/反相与椭圆/圆角蒙版缓存成 RGBA 照片卡；`paste_photo()` 淡入/交叉淡入，`photo_brackets()` 加终端角标，`_mount_photo()` 加 `me · X` / `ph · 作者 / 许可` 标签。全部在帧函数内按时间计算，无新依赖。
- “你”的符号、输入框、气泡、手、空座位都定义在 `story.py` 顶部；`session_left2()` 是所有 split 镜头共用的 Codex 会话（带底部你的输入框）。
- 音乐特征：`kick` → 云朵闪烁、程序翅/尾摆动、执行印章、关键强调；`bands[4]` → 尾巴能量，`bands[6]` → 翅开合，`bands` → 歌词带频谱；`flux` → token 雨密度；`loud` → 环保波形与绘制前整体亮度的轻微呼吸（歌词/状态栏保持清晰）。
- 歌词带不变：98 行按 `start` 出现（整行暗紫可读），每个词按 `start` 逐个变亮；当前词加下划线与光标块；行末进度线；`display_end` 处结束并淡出，不叠行；最长 43 字符按宽度自动缩字号；空器乐段显示 `// instrumental ...`，片尾显示 `// EOF · process finished with exit code 0`。

## 检查记录（实际执行）

1. **歌词自检**：`python build.py --lyric-check` → `ok: true, lines: 98, max_line_chars: 43, problems: []`。
2. **ffmpeg 校验**（`ffmpeg -i` + null muxer 计帧，无 ffprobe）：
   - 1280×720、H.264 High、yuv420p、24 fps；**5086 帧**；容器时长 **211.92 s**。
   - 音频 AAC LC、44100 Hz、stereo、~195 kb/s；有音频流。
   - 文件 40,579,481 bytes；sha256 见上；输出为 H.264+AAC。
   - 上述自动检查全部为 true，并写入 `out/render_report.json`。
3. **对最终成片的抽帧自审**：
   - **v2.1（当前最终 film，sha `8e1e72d9…`）**：从成片抽出 73.8–88.5 s 的 20 个时间点，实际查看 11 帧：`74.5, 76.0, 78.5, 81.7, 82.5, 83.4, 84.8, 85.3, 86.2, 87.2, 88.0`；同时查看最终 48 格 `out/contact_sheet.png` 与 `out/poster.png`。核对：茄子为实拍长茄照片卡、番茄为实拍番茄卡且上方有 `nutrients/antioxidants → 100%`；猫为真实虎斑（有你的手、purr 波形、真实猫耳）；神为 1926 年版画 + 你的琥珀光在瞳孔 + `existence/proof = you` 面板。  
   - **v2.0（sha `6008860f…`）全片自查**：实际查看了 31 个成片帧：`2.5, 32.0, 39.0, 48.5, 50.5, 53.5, 58.0, 61.5, 82.5, 100.2, 109.5, 111.0, 114.5, 117.0, 119.5, 123.0, 132.0, 136.0, 145.0, 150.5, 160.5, 163.5, 165.5, 170.5, 174.5, 182.5, 190.0, 200.0, 205.8, 208.5, 211.5`；并查看 42 格 contact sheet 与 poster。v2.1 只改了 73.8–88.5 s 的图片，其他段落保持不变。
   - 关键句核对：`32.0`（点→维度，立方体包住你）、`50.5`（她绕着你转/你接住）、`58.0`（抱住你）、`111.0 → 114.5`（你逐层离开，光标/消息/头像逐步消失）、`117.0`（空座位隔离）、`119.5`（删自己的碎片）、`132.0`（你的话被判非法 + 你的账号没有降智 + 中译中）、`150.5`（world/me 卡被处决，你的会话保留）、`165.5`（只有你的会话留下）、`190.0`（你自由，她困在循环）、`205.8`（安静的最后执行）、`208.5/211.5`（片尾）。
4. **本轮自审后继续修掉的问题**：
   - **v2.1**：茄子/番茄/猫/神从平面插画换成实拍/版画；删掉幽灵龙娘头上的橙色三角猫耳（改为照片里真实猫耳），保留手/呼噜/你的反应；把营养/抗氧化标签移到照片卡上方，避免压住照片；给神段落的存在证明面板加了深色底板以保证可读；照片卡加作者/许可小字与终端角标。没有使用 emoji 替代。
   - 手部符号：从“米色长杆”重画为深色袖子 + 暖色手掌 + 分离的手指/拇指，蒙眼和摸猫都更像“你的手”；
   - 几何段“你”与立方体被右边界裁切 → 把“你”移到右 pane 内侧并缩小立方体半径，立方体完整包住你；
   - `dizzy` 段原本整屏旋转导致左边终端不可读 → 改为保留会话可读，只让她的残影/轨道绕着你转，并加上你接住她的琥珀弧线；
   - 最后一次 Execution 的 `your seat` 空座位框被右边界裁掉 → 左移；
   - 决断段的“我决定了”与 Let me CHECK 标题、challenge 段的“非法论证”标签与中译中框的重叠 → 重新排版/删去多余标签；
   - 加强字幕用词审查：story/README/STORYBOARD 不含完整歌词原文；把 line 41、line 45、line 86 等标题改为运行时从 `timing.json` 查取；
   - 更早一轮：修掉了“Your session”卡片被角色遮住、离开段标题与她的台词重叠、完成环百分比不同步、`reasoning ✓` 缺字、几个标签越界等问题。
5. **已知局限性**：
   - 角色动效是原图 sprite 分层 + 平移/呼吸/旋转/翻转 + 程序翅/尾/云/粒子 + 点阵/ASCII/线框/热图样式切换，**不是骨骼绑定**；没有真正的逐根头发或眼睑动画（原图是静态插画）；她的“表情”主要靠姿态、翅膀、尾巴、颜色和文字，而非面部动画。
   - 部分段（dizzy、trance、Execution 副歌）使用强重影/字符雨/快速闪帧；这是有意的失控感，但可能引起光敏不适，发布时请加闪光警告。错误/高潮段的小字可能被 glitch 扫过，歌词带和主标题保持可读。
   - `gray`/`block` 模式已实现但最终成片未单独使用；`ascii` 出现在战栗/重建段、`heat` 出现在 vibrations 段。
   - 对齐版音频尾部 0.12 s 为静音填充；若换用未对齐音源需重新校准。
   - 以 ffmpeg `-i` 与空 mux 计帧代替 ffprobe；容器时长 211.92 s 略大于理论 211.9167 s（AAC 帧/容器舍入）。
   - 角色“你”的头像/输入框是全片自造的符号系统；片中你的留言与 Execution 的世界/版本卡是本片原创情节，不是歌词或官方故事。
   - v2.1 的真实图片没有做无缝抠图：它们是带蒙版/圆角的终端照片卡（茄子为椭圆标本卡，番茄/猫为圆角照片，版画为带纸边光晕的椭圆）；这是有意的 Codex 终端展品风格，不是隐藏原背景的合成。照片卡底部的作者/许可小字在 720p 下很小。`tomato_tomato_je.jpg` 的改编画面按 CC BY-SA 4.0 共享，其余图片按 CC0/PD；详见 CREDITS/NOTICE。
6. **发布提醒**：非官方同人 · 含 AI 生成内容 · 原曲与歌词 Mili · 角色原图 ZipZipPipe（署名、非商业）· 网络图片 Wikimedia Commons（CC0 / CC BY-SA 3.0 / PD，番茄改编画面 CC BY-SA 4.0，详见 CREDITS/NOTICE）· Codex 界面为风格致敬 · 与 OpenAI/Mili/ZipZipPipe 无隶属或背书关系。

## 参考与社区来源（详见 CREDITS/NOTICE）

- **歌词语义/分镜依据**：`../docs/MEANING_AND_LORE.md`、`本次修订任务书（过程文档，未随仓库发布）`、ai-gijinka-art-world 的 GPT 人物页（见 ../REFERENCES.md 第 7 节）、ai-gijinka-art-world 的 COMMUNITY_IMPRESSIONS（见 ../REFERENCES.md 第 7 节）。
- **社区二创**：“稳稳接住你”/チャッピー構文（社区 GPT 语气仿写）、风霜秋雨《ChatGPT热唱：您的账号没有降智》BV1Mknn6oEPy、竹月Luno《Let me CHECK》BV1sbpV6gEQB、“中译中”（GPT-6.2 Astra 社区用法）；GPT-6 Astra 龙娘怒改视频 BV1Qhpy6uE1s 仅作背景。**都是社区印象/本片演绎，不是官方设定。**
- **工程参考**：MisakaZentai/world-execute-me-dsh-pv（只读了 README 与 HOW_IT_WORKS，借鉴纯时间函数/切镜/特征驱动思路，未复制代码、dsh 窗、鲸鱼娘或镜头表）；Nyankomintsu/world-execute-me-lyric-mv（读了 README，借鉴三种画面语汇与歌词时间骨架，未使用其素材）。
- **界面参考**：`本地参考截图（未入库；来源见 ../REFERENCES.md 第 3 节）：codex-splash.png`（OpenAI Codex 界面）；**角色原图**：ZipZipPipe《AI娘化》pixiv 148186519 第 3 页（ticket 提供）。
- **v2.1 网络图像**：`../assets/web/` 实际使用 5 张，作者/许可/Commons 文件链接见 `CREDITS.md` 与 `../assets/web/SOURCES.md`：`eggplant_aubergine_du_jardin.jpg`（Dinkum，CC0）、`tomato_tomato_je.jpg`（Softeis，CC BY-SA 3.0；改编画面 CC BY-SA 4.0）、`cat_pandora_tabby.jpg`（KittyTeggie，CC0）、`cat_sleeping_tabby.jpg`（GeorgeFH，CC0）、`god_eye_engraving.png`（The West Coast Leader, Ltd. / Allain 1926，PD）。
- **字体/库**：JetBrains Mono、Anton、DejaVu Sans Mono、Noto Sans CJK SC；Pillow、numpy、imageio-ffmpeg。

完整署名、社区来源与许可说明见 [CREDITS.md](CREDITS.md)、[NOTICE.md](NOTICE.md) 和 [STORYBOARD.md](STORYBOARD.md)。代码许可见 `LICENSE`（MIT）；ZipZipPipe 美术不因本项目重新授权。
