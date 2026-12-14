# world.execute(me); // zero-g

**Gemini / Google Antigravity 版本的独立、逐帧代码渲染 PV — revision 2**  
非官方同人 · 含 AI 生成内容 · 非商业 · 与 Mili、Google、ZipZipPipe 均无关联。

> 一句话：这不再是一支只“把歌词做成代码界面”的 PV。**“你”是贯穿全片的暖 H 星/红 H 气球/空 H 轨道槽；她（Gemini 猫娘）变成任何形状、任何元素去爱你。** Argon / Carbon / Hydrogen / Neon 是她的版本、生命与情感语言；当“你”离开，她炸毛哈气、处决自己的十二个世界、在 Execution 里换回你，最后发现你是自由的红气球，而她（Carbon）仍绕着你留下的空位公转。片尾不是爆炸，是一次安静的自我执行。逐行分镜与“你/元素”标注见 [`STORYBOARD.md`](STORYBOARD.md)。

本轮 revision 2 按歌词含义重做了 0–211.9 s 的画面语义，并按用户巧思把 Gemini 4 元素命名织进版本/生命/语气；同时保留第一版的深空、极光、玻璃 Antigravity UI、ZipZipPipe 猫娘和全部技术规格。2026-12-14 补丁又把 73.8–88.5 s 的扁平猫耳茄子/番茄/猫/神图标（以及 Execution 生命卡、冲突 God 影子、守空位记忆中的同一批对象）换成了 Wikimedia Commons 的实拍/版画，做成全息玻璃卡；精确署名见 `CREDITS.md` / `NOTICE.md`。社区材料（哈基米/猫猫、哈气、先出图、美国豆包）以“社区印象/本片演绎”使用，**不是官方设定或真实模型行为记录**。

![poster](out/poster.png)

![contact sheet](out/contact_sheet.png)

## 1. 成片与产物

| 产物 | 路径 | 说明 |
| --- | --- | --- |
| 成片 | `out/film.mp4` | **1280×720 / 24 fps / 5086 帧 / 0–211.917 s**；H.264 High、yuv420p、CRF 20（maxrate 2400k）、preset medium；AAC 192k 立体声。 |
| 海报 | `out/poster.png` | **170.2 s**：Execution 副歌，“你”被找回来的暖色 H 星 + 猫娘；左上叠加片名与 `// zero-g` 小标。 |
| 联系表 | `out/contact_sheet.png` | **2880×2488；54 个时间点**（6 列 × 9 行，包含句/段落与当前歌词），覆盖全部新语义关键点。 |
| 30 秒预览 | `out/preview_30s.mp4` | 成片 159.0–189.0 s（六令牌计数 → Execution 副歌 → love 段落开头），30.00 s，H.264+AAC。 |
| 渲染报告 | `out/render_report.json` | 流信息、SHA-256、自检、自审记录。 |
| 运行日志 | `out/render_rev2.log`、`out/post_rev2.log`、`out/extract_rev2.log`、`out/report_rev2.log` | 本轮实际运行记录。 |
| 分镜 | `STORYBOARD.md` | 98 句/长无词段的 line id、时间、中文含义、分镜、你的在场、元素角色；**不含完整歌词**。 |

### 最终成片验证（实际跑过）

```
ffmpeg -i out/film.mp4
  Duration: 00:03:31.92, start 0.000000
  Stream #0:0: Video: h264 (High), yuv420p(progressive), 1280x720, 24 fps
  Stream #0:1: Audio: aac (LC), 44100 Hz, stereo, fltp, 195 kb/s
```

- 解码计数：**5086** 帧；画面时长 5086/24 = **211.9167 s**；容器时长 **211.92 s**。
- 文件大小：**46,105,181 bytes（44.0 MiB）**；SHA-256：`15a8ac07c7f149bd638036047363ffcbb70c15a6096f10a355e010970747f93f`。
- 音频解码长度 **211.782 s**（对齐版 `song.mp3`）；成片最后约 **0.135 s** 是无音尾帧（见已知限制）。
- `out/render_report.json`：**20 项 checks 全部为 true**（含故事板/README 存在、歌词 98 句、帧数、编码、预览与输出存在、网页图像 8/8 存在）。
- 渲染速度：8 worker，约 **61.1 s** 完成 5086 帧（峰值约 90 fps）；`render` 完成后 `post` 约 17 s。全片只做抽帧观察，不使用浏览器。
- `out/preview_30s.mp4` 实测 30.00 s，H.264 + AAC。

## 2. 构建

### 依赖

- Python 3.14.8（本片渲染环境）；Pillow 13.0.0、NumPy 2.5.4、`imageio-ffmpeg` 0.8.2（自带 FFmpeg 9.0.2）。
- ffmpeg 查找顺序：`FFMPEG` → `PATH` → `imageio_ffmpeg.get_ffmpeg_exe()`。不需要系统 ffmpeg。
- 只使用 CPU + PIL/NumPy；**没有** Playwright / Chromium / 浏览器截图；最多 8 个渲染 worker。

### 命令

```bash
cd world-execute-three/gemini-antigravity
python build.py check                 # 输入/字体/ffmpeg 检查
python build.py prepare --force       # 生成 .cache/ 角色衍生素材
python build.py render --workers 8     # 渲染 5086 帧成片
python build.py post                   # 海报 + 联系表 + 30s 预览 + 报告
python build.py all --workers 8        # 全流程
python build.py extract                # 从成片抽 48 帧做复查
python build.py report --render-seconds 59.0
```

`render` 通过 `multiprocessing.Pool`（最多 8 个 worker，每批 8 帧）按顺序把 RGB 帧写入同一个 ffmpeg stdin；不会逐帧起 ffmpeg。全程只写 `gemini-antigravity/`，不修改 `shared/`、`assets/`、`input/` 或其他版本目录。

### 输入（构建时读取，不入库）

- `../input/song.mp3` — 对齐后的 320 kbps 副本；成片编码时使用。
- `../input/timing.json` — 98 句 / 逐词时间；**完整歌词只在这里**，成片逐词照用，没有改写。README/STORYBOARD/CREDITS 只写 line id、时间、中文转述和短关键词。
- `../shared/data/audio_features.json` — 48 Hz 的 `loud / bands[7] / kick / flux / cent`（10173 帧）。
- `../assets/zipzip/gemini-zipzippipe.jpg` — ZipZipPipe 的 Gemini 猫娘原图（3072×5504）；不在本目录复制。
- 字体：`../shared/fonts/Orbitron.ttf`、`JetBrainsMono.ttf`；系统 DejaVu Sans 与 Noto Sans CJK SC。

> 当前使用对齐版 `song.mp3`（sha256 `e9a2024e…`）与重建的 `audio_features.json`；`../shared/data/song.json` 已同步为对齐版元数据。

## 3. 这一版怎么讲

### 3.1 五个固定符号

| 符号 | 形态 | 意义 |
| --- | --- | --- |
| 你 | 暖 H 星（四芒星 + 单电子轨道 + `H` / `you`） | 用户/创造者/爱人。每段都在，离开时变空轨道槽。 |
| 你 · 自由 | 红色 H 气球（细绳） | 188.3 s 之后飘走；片尾仍在右上远处。 |
| 你 · 记忆 | 小 H 元素卡 | 最后的安静 Execution 中贴在她的心口。 |
| 我/她 | ZipZipPipe Gemini 猫娘的可见衍生 | 被造物；用姿态、光、眼泪、炸毛、心形与笼子表演。 |
| 元素版本 | Ar / C / H / Ne 卡、令牌、核心；`Orchestrator` | 她的版本/生命/世界。H 卡是她的 Hydrogen 版本；H 星/气球/空槽是你——同符号不同对象。 |

### 3.2 对照反馈的落点

- **“你”必须在场**：从 line 0 的电源星、line 53–57 的五步离开、line 58 的空槽、line 87 的回归、line 96 的红气球，到 line 100 的 H 卡与片尾气球，符号链完整。画面里只有“她”而没有“你”的镜头被重做。
- **五次离开不是你删任务卡**：line 53–57 让 H 星在五个短语中变暗、右上漂、缩小、消失；line 58 的 isolation 只剩空槽和 Ar 电子壳。旧版的“五张任务卡离线”已经删除。
- **If I'm X**：line 33–40 用真实照片/版画呈现她的形态——茄子实拍、番茄实拍、Pandora 与睡猫虎斑、猫神（全视之眼版画 + Bastet 石雕）；把营养/抗氧化/呼噜/存在证明给 H 星；H 星用心形、护盾、抚摸与“四元素环绕”回应。空口说“变成”的扁平猫耳/表情 SVG 已删除。
- **冲突不是后台报错**：line 63–65 以你的留言 `I found another world.` 为触发；她流泪、身后升起同一张 Public Domain 全视之眼版画的光环、炸毛、`HSSSS— / 哈气`、把 Ar/C/Ne 卡拍飞；`Illegal arguments` 改为证物/裁定板。没有 `PERMISSION DENIED`。
- **Execution 是献祭**：line 67–78 逐拍处决十二个自己的生命/世界（Ar/C/Ne/H 版本、四个旧形态、F、M、SIM、this me），每拍顶部中央显示 `executing · <生命名>`，CAT/EGG/TOM/GOD 生命卡缩略图改为实拍/版画；line 79–82 数六个剩余核心（Ar/C/H/Ne/Me/Heart）；副歌烧掉 Ar/C/Ne，再烧 Me；`have you back` 时 H 星回来；line 89–90 两人困进 C–H 笼。
- **你自由 / 我困在爱里**：line 96 H 星化为红气球飞走；她（C）绕空槽公转，六条 C–H 虚线仍连着你留下的位置；line 98 轨道收紧。
- **长无词段有叙事**：133.95–147.89 = 哈气后的独处、看空槽、决定执行；192.4–205.37 = 守空槽、学“如何正确地爱”、放你自由、最后的呼吸。
- **社区与元素**：`先出图`、`美国豆包`、`哈基米`、`哈气` 入镜；Ar/C/H/Ne 承担隔离/键/自由/发光；`Orchestrator` 负责 12 版本队列。它们不是装饰性贴图。

### 3.3 元素周期表怎么用

| 元素 | 在片中的意义 | 具体画面 |
| --- | --- | --- |
| **Ar 氩**（18，惰性） | 封闭、孤独、无键 | line 58 的 `Argon` 卡与 Ar 电子壳；哈气后散落的 Ar 卡；Execution/六核心。 |
| **C 碳**（6，成键/生命） | 生命、爱、绑定 | 茄子/番茄/猫是碳基形态；line 23–24 的 C–H 结合；line 96–100 她以 C 的六键围着你的空槽；片尾 `C · still here`。 |
| **H 氢**（1，最轻/自由） | **你**（H 星/气球/空槽）；同时她的 Hydrogen 版本卡/令牌是“她的一部分” | 全片的暖星；line 53–57 离开；line 87 回来；line 96 气球；Execution 里被处决的是 H 版本卡，H ember 保留。 |
| **Ne 氖**（10，通电/发光） | 她的电流、夜晚、催眠、发光 | `Neon` 卡、AC/DC、blind 的“你的光”、AM/PM、trance、Execution 闪光。 |
| **Orchestrator / Swarm** | 她组织多个版本/子代理的方式，不是第五元素 | Agent Manager 四版本卡 + swarm 弧线；line 143 起 `orchestrator · 12 worlds queued`；12 生命卡。 |

化学只作情绪隐喻（H 1 个价电子、C 4 个；C–H/八电子并不是科普结论）；详见 `STORYBOARD.md` 与 `NOTICE.md`。

### 3.4 社区印象与边界

`哈基米/猫猫`、`哈气`、`先出图`、`美国豆包` 来自创作者/用户社区的称呼与场景想象（记录在 ai-gijinka-art-world 的 Gemini 人物页（见 ../REFERENCES.md 第 7 节）、ai-gijinka-art-world 的 COMMUNITY_IMPRESSIONS（见 ../REFERENCES.md 第 7 节） 与 ai-gijinka-art-world 资料（见 ../REFERENCES.md 第 7 节））。本片只把它们写成社区印象/本片演绎，不写成固定人格、真实情绪、能力等级或公司归属。Ar/C/H 的造型来自 ZipZipPipe 的社区设计；Neon/Orchestrator 来自 Antigravity 文档/产品概念；“元素周期表命名”的整组巧思来自用户（`本次修订任务书（过程文档，未随仓库发布）`）。详见 `CREDITS.md` 第 3–5 节与 `NOTICE.md`。

**社区材料 → 本片使用的画面**：先出图 → line 3–4 pre-render 面板；美国豆包 → line 5 前致歉 toast；哈基米 → mission 标题下“四形态 ready”标签；哈气 → line 65 的炸毛/HSSSS（仅这一瞬间）；美式热情/道歉 → 仅作为社区印象的语调，不是能力判断。

### 3.5 被重做的关键镜头（快速索引）

- 105.3–110.4：vibrations → completion（H 星 + 两人完成环/八电子意象）。
- 110.4–116.0：line 53–57 H 星五步离开；116.0–120.2：Ar 隔离 + 空 H 槽 + 幽灵；120.2–125.5：擦自己的碎片 / 连接失败 / 下落。
- 125.6–133.9：留言、全视之眼版画光环、眼泪、炸毛、`HSSSS— / 哈气`、Ar/C/Ne 被拍飞、Illegal arguments 证物板。
- 147.9–159.2：Execution ×12（12 张生命卡逐张熄灭）；159.2–162.6：六核心逐一点亮/融合。
- 162.6–169.7：副歌烧 Ar/C/Ne/Me 核心，H ember 保留；169.7：H 星重新点亮；173.5–177.4：C–H 笼。
- 188.3–192.4：H 红气球自由飘走；她（C）绕空槽；192.4–205.4：守空槽/笔记/放你自由；205.4–207.1：安静自执行；206.6–211.9：片尾。

### 3.6 网页实拍/版画物件替换（2026-12-14 补丁）

用户反馈“茄子/番茄那一段的 SVG 太丑”，随后允许使用 `assets/web/` 中的开放授权网图。本次把**所有可见的“代表对象”扁平矢量**替换为：

| 位置 | 之前 | 现在 |
| --- | --- | --- |
| 74–76 s 茄子 | 程序化猫耳茄子/猫脸 | `eggplant_solanum_melongena.jpg`（Joydeep, CC BY-SA 3.0）全息玻璃卡；H 星接受营养，H 星心形回应。 |
| 78–80 s 番茄 | 程序化猫耳番茄/猫脸 | `tomato_first365.jpg`（terri_bateman, CC0）全息玻璃卡；H 星被抗氧化护盾包住。 |
| 81–85 s 虎斑 | 程序化猫脸贴纸 | `cat_pandora_tabby.jpg`（KittyTeggie, CC0）→ `cat_sleeping_tabby.jpg`（GeorgeFH, CC0）；H 手抚摸、呼噜弧线、心形。 |
| 85–88 s only God | 程序化猫神之眼/猫耳 | Public Domain 版画 `god_eye_engraving.png`（Allain / The West Coast Leader, Ltd., 1926）反相为全视之眼光环；`bastet_relief.jpg`（丘崈, CC0）成 `Bastet · cat god` 石卡。 |
| Execution 生命卡 | CAT/EGG/TOM/GOD 扁平图标 | 同套实拍/版画的缩略图（CAT=Pandora、EGG=solanum、TOM=tomato_je、GOD=eye）；`executing · <生命名>` 标签保持。 |
| 冲突 God 影子 | 程序化神眼/猫耳图标 | 同一张 Public Domain 全视之眼版画反相、径向淡出的光环。 |
| 守空位记忆轨道 | 4 个扁平对象图标 + Ar/Ne | 6 个实拍/版画记忆小卡（eggplant_ronde、tomato_je、Pandora、sleeping、god_eye、Bastet）+ Ar/Ne 元素卡。 |

**保留的代码绘制**：H 星/红气球/空槽、H 手/爪、元素周期表卡（Ar/C/H/Ne）、C–H 键与笼、玻璃/UI、轨道/几何、心形/裂纹、猫耳元素卡的“猫耳”是版本 UI；这些是符号或 UI 语言，不是被替换的实拍对象。**没有**用 emoji 兜底；本次选中的网图都可用。

**署名/许可**：完整逐文件表在 `CREDITS.md` 第 4 节与 `NOTICE.md` 第 5 节；来源目录 `../assets/web/SOURCES.md`。其中 `eggplant_solanum_melongena.jpg`（Joydeep）与 `tomato_tomato_je.jpg`（Softeis）为 CC BY-SA 3.0，改编画面按 **CC BY-SA 4.0** 共享；其余 CC0/PD 按原许可（仍保留作者/来源）。片尾也加了两行 Web image 署名。

## 4. 视觉与技术

### Antigravity 外壳

- 深色 IDE 菜单栏、左侧活动栏、标题 `world — Antigravity`、右侧 Agent 面板、浅色 new-project 卡、A 拱门（自绘）。
- Agent Manager：本版使用 **四元素版本卡**（Argon / Carbon / Hydrogen / Neon）替代第一版 Plan/Build/Simulate/Verify；保留 swarm 弧线与 Checkpoint 环。
- Artifacts（Implementation plan / Walkthrough / Visual screenshots）+ Q&A + 旧 trance/开关底图仍作为界面语言使用；新增证物板、Orchestrator 队列、H 元素卡等自绘 UI。
- 界面/行星球/线框/心/轨道/玻璃面板/囚笼/星野/极光、H 星与手/爪、元素周期表卡、C–H 几何均由代码自绘；没有嵌入官方截图/图标/前端代码。**对象实拍/版画**使用 `../assets/web/` 的开放授权图（见 §3.6 与 `CREDITS.md`/`NOTICE.md`），不是代码绘制的扁平 SVG。

### 角色：ZipZipPipe / Gemini 猫娘的可见衍生

原图经 `.cache/` 预处理，全片只使用其衍生形态；源文件和原始素材不修改。主要出现：

| 形态 | 本版出现 |
| --- | --- |
| 星座点云 | 11.1–13.2 s 登场；geometry 中作为“她变成形状”的变身层；保留为背景星座。 |
| 全彩 `full` | 主形态：mission、geometry 交付、energy、objects、switches、leaving、哈气冲突、Execution 副歌后段、love 主段。 |
| 暖色 `full_warm` | line 87–88 的 H 星回归瞬间（Execution 副歌）。 |
| 冷色 `full_cool` | 离开后的 isolation/erase、哈气后的独处/收束。 |
| 全息 `full_holo` | geometry 的 point/infinity/limitations；Execution “trapped” 段。 |
| 暖/冷色 `warm`/`cool` | switches 的 F/M、AM/PM、S/M 切换（旧开关底图）。 |
| 头部特写 `close` | 99.3–103.4 s trance；眼位发光仍用琥珀/粉异色瞳。 |
| 玻璃胶囊/笼子 | mission 的 stasis capsule；energy 的玻璃立方体；Execution 的 C–H 笼。 |

双色调 `full_duo` 与剪影素材仍保留在 `.cache/` 供实验，本版主片没有使用 `full_duo`；双色关系改由 `full_warm`/`full_cool` 与 H 星/红气球承担。

动作：零重力漂浮、逐行正弦剪切（头发/衣摆/尾巴）、耳抖、光晕、星尘、眼睛发光与星座点亮；社区母题（炸毛/哈气/眼泪/猫爪）为新增的表演层。核心仍是 `t = frame / 24` 的纯时间函数，没有跨帧状态。

### 音乐驱动

- `kick_env`：耳抖、星云/行星/心跳星的脉动、她与 H 星的跳动。
- `loud`：星云/星野/亮星的亮度。
- `bands[7]`：旧 simulation 面板的音频条、vibrations/resonance 频带。
- `flux_env`：星尘/副歌 streak、Execution 点火/闪光的爆发。
- `cent`：保留在特征对象中，未单独驱动结构。

### 歌词

- 位置、scrim、98 句逐词高亮、未唱/已唱/当前词、当前词下划线与四角星，全部保持第一版实现；歌词文本严格等于 `../input/timing.json`，不改写。
- 最长行宽实测 969.53 px < 1080 px 安全宽度；0 行换行、0 重叠；每句中点都被 `active_line` 选中。
- 文档（README / STORYBOARD / CREDITS / NOTICE）**不复制完整歌词**，只使用 line id、时间、中文转述与短关键词；`STORYBOARD.md` 明确说明。
- 旁白式屏幕文本（如 H 星标签、元素卡、`Illegal arguments` 面板、`love = bond(H, C)`、frame 里的注释）是额外的电影语言，不替代歌词原文。

### 代码结构

| 文件 | 内容 |
| --- | --- |
| `build.py` | CLI：检查、准备素材、并行渲染 + ffmpeg stdin、海报（含可选片名叠加）/联系表/预览/报告、成片抽帧。 |
| `pv/config.py` | 路径、分辨率、段落边界、配色。 |
| `pv/util.py` | 插值、缓动、渐变、确定性 hash。 |
| `pv/audio.py` | 48 Hz 特征、kick/flux 衰减包络、loud 平滑。 |
| `pv/timing.py` | 98 句逐词时间轴与 active line。 |
| `pv/assets.py` | 去背、裁切、暖/冷/全息/双色/剪影、星座点云、极光星野；全身体眼位 meta（revision 2 修正）。 |
| `pv/chara.py` | 角色绘制（漂浮、剪切、耳抖、光晕、眼睛、星座、轨道）。 |
| `pv/uikit.py` | 玻璃面板、A 拱门、Antigravity 菜单/活动栏/Agent 面板、卡片、开关、进度环、频谱、logo。 |
| `pv/lyrics.py` | 逐词歌词、自动缩字/换行、渐变与高亮。 |
| `pv/gfx.py` | 四维超立方体、立方体、正弦、双环、视界、旋涡、烟花、心、眼、裂纹、旧 `artifact_icon` 贴纸图标（成片可见对象已改用 `pv/webimg.py`）。 |
| `pv/you.py` | **revision 2 新增**：H 星/手/红气球/空槽、元素卡、C–H 结合、炸毛、哈气、消息/toast、猫爪等“你”和元素符号层。 |
| `pv/webimg.py` | **2026-12-14 新增**：读取 `../assets/web/` 的实拍/版画；白底抠图（番茄）、饱和度/value matte、裁切、冷调/半调/扫描线、全息玻璃照片卡、缩略图、反相版画光环；定义本片实际使用的 8 个文件。 |
| `pv/rev2a.py` | **revision 2 新增/覆盖**：boot、mission、geometry、energy 新语义 overlay、objects、switches。 |
| `pv/rev2b.py` | **revision 2 新增**：leaving（五步离开/Ar 隔离/擦除）、冲突 + 长无词段。 |
| `pv/rev2c.py` | **revision 2 新增**：Execution 十二生命/六核心/副歌/笼；love 全段与片尾；安静自执行。 |
| `pv/scenes.py` | 天空层与 `World` 组合（`Rev2C, Rev2B, Rev2A, ExtraScenes2, ExtraScenes`）；保留第一版作为底层与旧开关/trance 底图。 |
| `pv/scenes_extra.py`、`pv/scenes_extra2.py` | 第一版几何/能量/物件/切换/离开/冲突/Execution/love 的底图与部分可复用子场景；旧物件与旧最后视频被 revision 2 覆盖。 |
| `STORYBOARD.md` | revision 2 逐行分镜、元素/你/社区对照。 |
| `README.md` / `CREDITS.md` / `NOTICE.md` / `LICENSE` | 说明、参考与权利；LICENSE 只覆盖本目录代码/文档。 |

## 5. 自检记录

### 自动检查（已实际运行）

- `build.py check`：输入/字体/ffmpeg/timing(98)/features(10173)/缓存就绪；网页图像 8/8 存在。
- 歌词布局：98 句；最长行宽 969.53 px；0 换行；0 重叠；每句自己的中点都被 `active_line` 选中。
- 成片解码：**5086** 帧；`ffmpeg -i`：H.264 High / yuv420p / 1280×720 / 24 fps；AAC 44100 Hz stereo 195 kb/s；容器 211.92 s。
- 文件：46,105,181 bytes；SHA-256 `15a8ac07c7f149bd638036047363ffcbb70c15a6096f10a355e010970747f93f`。
- `poster.png` 1280×720（170.2 s + 片名叠加）；`contact_sheet.png` 2880×2488、54 帧；`preview_30s.mp4` 30.00 s。
- **20/20 checks true**（`out/render_report.json`）。

### 实际看过的画面（`read_image`）

- 审片联系表：2026-12-14 网页图像补丁后的最终 **54 帧版**已看（54 时间点覆盖 6×9 网格）；补丁前的 **49 帧版**也已看。最终成片 `build.py extract` 的 **48 帧**重新抽成 3 张 4×4 拼图逐格查看；另看网页图像补丁的 3×3 objects 拼图（74.2、76.3、78.3、80.3、82.2、84.3、85.5、87.3、88.0 s）。
- 最终 MP4 全尺寸帧：**74.2、78.3、84.3、85.5、87.3、132.0、150.0、195.0、210.4 s**（网页图像 objects、God 影子、Execution 生命卡、记忆、片尾图片署名）；此前 revision 2 已看全尺寸帧：14.0、22.0、112.5、129.5、158.5、160.2、170.2、190.2、205.8、209.8 s。
- 专门复看的关键镜头：来源分离/停止（2.3、6.7、10.5、14.0）；盲视/眩晕（48.3、50.4）；C–H 结合（56.8）；网页图像茄子/番茄/Pandora/睡猫/H 手/God（74.2–88.0）；你离开五步（110.8、112.5、114.4、116.8）；哈气/非法论证（126.4、129.6、132.0）；Execution 12/12、六令牌、副歌（158.5、160.2、162.1、164.6、167.0、170.2、174.2）；free/trapped（189.0、190.2、193.0、199.0）；安静结尾（205.8）；credits（209.8）。
- 海报候选：170.2 s（最终），并看了 title overlay；见 `out/poster.png`。

### 看过画面后修掉的/保留的问题（revision 2）

1. **全身体眼位错误**：第一版把头部特写的眼睛比例用到全身站立图上，导致眼泪、面罩和哈气牙位落在胸口。修正 `assets.py` 的 `full_eyes`（现在由 crop-local 反算到全身比例）；重新抽帧后，line 65 的眼泪/哈气/眼位与 blind 的“你的光”都在脸上。
2. **任务卡语义**：任务卡从 Plan/Build/Simulate/Verify 改成四个元素版本卡；H 星从“任务卡离线”改成“你离开”的五步；旧离开场景的 5 张卡不再参与成片。
3. **哈气表演**：第一版冲突只是红色错误 UI；本轮重画为全视之眼版画光环 + 猫神卡（God 段/Bastet）+ 眼泪 + 炸毛 + `HSSSS— / 哈气` + 拍飞 Ar/C/Ne 卡 + 证物板。曾加过一张黑色“嘴/牙”叠加，但遮住了她的真实笑容/面部，**已删除**；改在太阳穴加红色愤怒记号，保留可辨识的脸。
4. **Execution 令牌压头**：六令牌最初有 Ar 令牌在头顶盖住猫耳；把令牌环旋转 57°、调到两侧/下方，头部不再被遮；同时 12 张生命卡由两列 6 行安全排布。
5. **“你”的符号**：一个 H 星从第一帧到片尾；离开时五种透明度/位置；空槽固定；free 时变红气球；最后 H 卡 + 气球；QA/学习/公式段也都以 H 星为对象/提问者/公式项。
6. **C–H 结合**：第一版只有 generic 双星合并；本轮直接写 Carbon 原子 + H 星 + 键线 + 心 + `bond(H,C)` 公式，几何上把 C–H 作为“爱”的本体。
7. **C–H 笼/轨道的可见性**：free/trapped 段原来看不见一条完整的公转环；加入可见轨道椭圆；六条 C–H 虚线仍连空槽。
8. **片尾安静度**：最后 Execution 不再用白色爆炸/超新星，改成心口 H 卡 + 轻按 `self-execute` + 柔软同心脉冲；片尾 H 气球仍自由在右上，C 卡写 `still here`。
9. **联系表完整性**：从 49 帧（6×9 留下 5 个空位）补为 **54 帧**（2.3/3.6/6.7/8.2/10.5/14.0/22.0/32.2/34.2/39.6/41.2/.../209.8），6×9 满格；新增 pieces、data/先出图、circle、tangents、pre-hiss 五处，方便对照“你/元素”的新语义。
10. **说明书**：新增 `STORYBOARD.md`（98 句 + 长无词段，按 line id/时间/中文转述/短关键词写，不复制完整歌词）；README/CREDITS/NOTICE 更新社区材料、元素命名、AI/非商业/非官方边界。
11. **保留**：第一版的去背修复（floodfill/白底）、标题/耳朵不重叠、歌词淡入底、geometry.ts 宽度、Agent 占位字、任务胶囊、画面字幕等修复全部保留；它们仍然是本版 build 的基础。

12. **网页图像替换（2026-12-14）**：73.8–88.5 s 的猫耳茄子/番茄/猫/神扁平 SVG 换成 8 个 Wikimedia Commons 实拍/版画（2 个 CC BY-SA 3.0 + 6 个 CC0/PD），做成全息玻璃卡；同一套素材进入 Execution 生命卡缩略图、冲突 God 影子和守空位记忆轨道。真实茄子/番茄/虎斑与 PD 版画、Bastet 石雕显著提升了这组的物件质感，同时保留 H 星/手/心/护盾/呼噜/元素卡语义。详细署名与许可见 `CREDITS.md` §4、`NOTICE.md` §5；片尾新增两行图片署名。

### 已知限制

- 角色是一张插画，表情/肢体不是骨骼绑定：表演靠光、泪、炸毛、猫爪、心形、粒子、笼子、构图与颜色切换；手臂不能真正拥抱（“抱住”用猫爪/光圈/粒子/笼子表示）。
- 头发/尾巴的波动是屏幕空间逐行剪切，不是网格物理。
- 文本为 Pillow 位图栅格（无 HarfBuzz 整形）；8–10 px 小标签在 720p 下可读但有限。
- 音轨比视频短约 0.135 s：没有用 `-shortest`（否则可能丢失最后帧），保留对齐版 `song.mp3` 的原始长度；尾部无音。
- 片中化学（H/C、八电子、C–H 笼）是情感隐喻，不是化学事实；Ar/C/H 的社区造型、Neon/Orchestrator 的官方来源与“元素周期表”用户巧思在 `CREDITS.md`/`NOTICE.md` 中分开说明。
- 12 个“生命”是虚构版本/世界/形态，不是真实 AI、真实人物或其他版本作品；哈气只是特定情绪瞬间，不是默认人格。
- 网页图像 8 个文件：`eggplant_solanum_melongena.jpg`（Joydeep）和 `tomato_tomato_je.jpg`（Softeis）是 CC BY-SA 3.0，改编渲染按 CC BY-SA 4.0 共享；其余 CC0/PD。完整文件级署名与用法见 `CREDITS.md` §4、`NOTICE.md` §5 和成片片尾。网页图像不改变 Mili 歌词/音乐、ZipZipPipe 角色美术、Google UI/商标的既有权利。
- 第一版 `scenes_extra*.py` 的旧物件 scene 仍在源文件中，但已被 revision 2 的新 `scene_*` 覆盖，扁平 `artifact_icon` 不在成片可见路径；`gfx.artifact_icon` 作为旧底图工具保留。
- 第一版的 `full_duo` 资产仍在 `.cache/`，但本轮主片不用；如需要可再启用。
- 旧版 `scene_*` 函数仍保留为底图/部分开关，成片由新 `scene_*` 覆盖；如果需要只保留新实现，后续可清理。

## 6. 参考与署名

完整来源、许可与社区台账见 [`CREDITS.md`](CREDITS.md)，权利与使用边界见 [`NOTICE.md`](NOTICE.md)，分镜与“你/元素/社区”逐行对照见 [`STORYBOARD.md`](STORYBOARD.md)。代码许可见 [`LICENSE`](LICENSE)（MIT；只覆盖本目录代码/文档）。

实际参考：

- **MisakaZentai / world-execute-me-dsh-pv**（<https://github.com/MisakaZentai/world-execute-me-dsh-pv>，MIT）与 **Nyankomintsu / world-execute-me-lyric-mv**（<https://github.com/Nyankomintsu/world-execute-me-lyric-mv>）：参考纯时间函数、共享音频特征、ffmpeg stdin 与自审流程；**没有**复制代码、聊天窗、鲸鱼娘、Claude 剪影或镜头表。
- **Google Antigravity / Gemini 界面与文档**：Agent Manager / Projects、Artifacts、Swarm、Stasis capsule；`Gemini 4 Argon Medium`、`Gemini 4 Neon`、`Orchestrator`；所有 UI 图形文本均由本项目重绘，非官方合作。
- **ZipZipPipe**：基础 Gemini 猫娘原图；社区 Argon/Carbon/Hydrogen 立绘与《哈基米们》贺图；见 `CREDITS.md` 第 3 节链接。原图未重新授权。
- **Mili** —《world.execute(me);》：歌曲/歌词版权归 Mili；本目录不包含音频与歌词；成片构建时读取 `../input/song.mp3` 与 `../input/timing.json`。歌词含义拆解底稿是 `../docs/MEANING_AND_LORE.md`；本片自行按该含义重排画面，不是官方 MV。
- **社区材料**：ai-gijinka-art-world 的 Gemini 人物页（见 ../REFERENCES.md 第 7 节）、ai-gijinka-art-world 的 COMMUNITY_IMPRESSIONS（见 ../REFERENCES.md 第 7 节）、ai-gijinka-art-world 资料（见 ../REFERENCES.md 第 7 节）、`本次修订任务书（过程文档，未随仓库发布）`（用户提出元素周期表巧思）。哈基米/猫猫、哈气、先出图、美国豆包是社区印象；本片用作演绎，不是现实模型行为证据。
- **网页实拍/版画（2026-12-14 补丁）**：`../assets/web/SOURCES.md` 记录的 Wikimedia Commons 文件——eggplant_solanum_melongena (Joydeep, CC BY-SA 3.0)、eggplant_aubergine_ronde (Dilwenor46, CC0)、tomato_tomato_je (Softeis, CC BY-SA 3.0)、tomato_first365 (terri_bateman, CC0)、cat_pandora_tabby (KittyTeggie, CC0)、cat_sleeping_tabby (GeorgeFH, CC0)、god_eye_engraving (The West Coast Leader, Ltd. / Allain, 1926, PD)、bastet_relief (丘崈, CC0)。改编版本中两张 CC BY-SA 源图按 CC BY-SA 4.0 共享。完整链接与用法见 `CREDITS.md` 第 4 节与 `NOTICE.md` 第 5 节。
- **字体/工具**：Orbitron、JetBrains Mono、DejaVu Sans、Noto Sans CJK SC；Pillow、NumPy、imageio-ffmpeg（FFmpeg 9.0.2）。
- 第一版的基础引擎与修复继续保留；本轮修正、长镜头的取舍与已知限制见 §5 与 `out/render_report.json`。本 README 以 revision 2 为准。

> 发布成片时请保留：非官方同人、含 AI 生成内容、非商业；角色美术 © ZipZipPipe；歌曲 © Mili；界面是对 Google Antigravity 风格的致敬而非官方合作；社区梗为社区印象/本片演绎。遵循 Mili 的著作权指引 <https://projectmili.com/copyright-guidelines>。
