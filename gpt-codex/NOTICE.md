# NOTICE — 使用与分发须知

本目录 `world-execute-three/gpt-codex/` 是 **版本 A（GPT / OpenAI Codex）** 的非官方同人 PV 工程。

## 一句话

非商业同人 · 含 AI 生成内容 · 非官方 · 与 OpenAI / Mili / ZipZipPipe 无隶属关系。


## 分镜第二版：社区素材与“你”的处理

- **社区二创/社区印象**：本片引用了“稳稳接住你/チャッピー構文”、降智调侃（风霜秋雨《您的账号没有降智》，BV1Mknn6oEPy）、“Let me CHECK”（竹月Luno，BV1sbpV6gEQB）、“中译中”等社区用语。它们是同人社区里被反复使用的说法/作品元素，**不是 OpenAI 官方设定或现实事实**；本片只把它们作为 GPT 龙娘这一同人形象的创作素材，并已在 `CREDITS.md` 逐项列出。
- **“你”**：画面里的琥珀头像、输入框、光标、手、聊天气泡是“用户/创造者/爱人”的视觉符号，不是特定真人。片中给“你”写的句子（例如否定、告别、回来）是本片为歌曲关系弧线新写的台词，不是歌词、不是官方剧情，也不代表任何现实用户或公司。
- **歌词**：`STORYBOARD.md` 与 `README.md` 不写歌词原文；只有 line id、时间、中文转述和极短关键词。完整逐词文本只在本地 `../input/timing.json` 读取，渲染时使用；仓库不随附歌词文本。场景代码中的少量标题通过运行时查表显示，源文件不存整句歌词。
- **世界/版本卡**：Execution 段的 world/me 卡是通用虚构世界与龙娘自己的版本，不对应现实中的公司、产品或真人。
- **AI 生成**：本片的镜头编排、代码、对话文字与大部分画面元素由 AI 辅助生成；角色原图本身也带有社区 AI 生成/加工属性。公开发布请标注“含 AI 生成内容”“非官方同人”。


## 网络图像（v2.1；assets/web，仅 73.8–88.5 s 使用）

- 本片 73.8–88.5 s 的茄子/番茄/虎斑猫/神段落由程序化 SVG 改为实拍/版画图片（裁切、双色调/半调、像素化、反相与蒙版）。**本目录不复制这些图片**，渲染时只读 `../assets/web/`。
- 实际使用清单（完整来源/作者/许可见 `CREDITS.md` 与 `assets/web/SOURCES.md`）：
  1. `eggplant_aubergine_du_jardin.jpg` — Dinkum — **CC0 1.0**（File:Aubergine du jardin.JPG）
  2. `tomato_tomato_je.jpg` — Softeis — **CC BY-SA 3.0**（File:Tomato je.jpg）。**本片对该图的改编画面按 CC BY-SA 4.0 共享**；原图仍按 CC BY-SA 3.0，署名保留。
  3. `cat_pandora_tabby.jpg` — KittyTeggie — **CC0 1.0**（File:Pandora Tabby Cat.jpg）
  4. `cat_sleeping_tabby.jpg` — GeorgeFH — **CC0 1.0**（File:A sleeping young tabby cat.jpg）
  5. `god_eye_engraving.png` — The West Coast Leader, Ltd.（原画 Allain，1926）— **Public Domain**（File:(CCC No. 16. 1926) - El ojo que ve.png）
- `assets/web/` 中其余图片（`eggplant_aubergine_ronde.jpg`、`eggplant_market.jpg`、`eggplant_solanum_melongena.jpg`、`tomato_cherry_cc0.jpg`、`tomato_first365.jpg`、`cat_blotched_tabby.jpg`、`bastet_relief.jpg`）**未用于本片**。
- CC BY-SA 4.0 的共享义务仅覆盖 `tomato_tomato_je.jpg` 的上述改编画面，不延伸到 Mili 的音乐/歌词、ZipZipPipe 的角色美术或 OpenAI 的界面/商标；本片其他自创内容保持各自原有的权利/许可说明。

## 权利边界

1. **原曲与歌词**
   - “world.execute(me);” 的词曲、录音属于 Mili 及其权利人。
   - 本目录**不包含**歌曲音频与歌词原文。`../input/song.mp3`、`../input/lyrics.lrc`、`../input/timing.json` 由外部提供，仅在本机渲染时读取。
   - 不要在本目录或仓库其他位置提交歌曲或歌词。公开成片时请自行确认音乐使用方式。

2. **角色原图**
   - 输入为 ZipZipPipe 的《AI娘化》系列（pixiv 148186519，ticket 提供 `../assets/zipzip/gpt-zipzippipe.jpg`）。原作者说明要求**署名、不可商用**。
   - 本片中的龙娘与云朵形象都由这张原图裁剪、抠图、调色、点阵/ASCII/线框/热图采样而来；没有使用其他画师的 Claude 剪影、Nyankomint 素材或任何第三方角色图。
   - 本目录**不分发**原图副本（只有对 `../assets/zipzip/` 的只读引用）。代码的 MIT 许可**不覆盖**原图及其派生画面；派生画面的再分发需遵守原作者的非商业与署名要求。
   - 成片与 `poster.png` / `contact_sheet.png` 截图属于同人视觉作品，公开发布时请保留 `角色原图：ZipZipPipe` 与“非商业”说明。

3. **界面风格**
   - OpenAI Codex 的界面语汇（深靛紫终端、`>_ OpenAI Codex` 标题、`~/world`、diff 绿红、模型行、快捷键行、`Ask Codex to do anything`）仅作风格致敬与叙事外壳。本片不是 OpenAI 制作或背书的作品，也未使用其官方图标/字体资源文件。
   - 参考截图来自本 ticket 的 `本地参考截图（未入库；来源见 ../REFERENCES.md 第 3 节）：codex-splash.png`。

4. **AI 生成 / AI 辅助**
   - 角色原图本身是 ZipZipPipe 的 AI 生成/加工图像（原作者在 pixiv 标注了 AI 相关标签与该套图的用途说明）。
   - 本片的画面由 AI 编程助手编写的代码逐帧生成，包含程序生成的镜头、文字与特效；成片属于“含 AI 生成内容”的同人作品。
   - 公开发布时请按平台要求标注 **含 AI 生成内容** 与 **非官方同人**。

5. **字体与软件**
   - 使用 JetBrains Mono（OFL 1.1）、Anton（OFL 1.1）、DejaVu Sans Mono（系统许可）、Noto Sans CJK（OFL 1.1）。
   - 使用 Pillow、numpy、imageio-ffmpeg（ffmpeg）。各库许可随其发行包。

## 许可摘要

- **本目录代码**（`engine.py`、`build.py` 等）：MIT，见 `LICENSE`。
- **成片 / 截图**：非商业同人；角色美术、歌曲、歌词的权利归各自权利人；本工程不重新授权这些素材。v2.1 引入的 `assets/web` 图片按各自 CC0 / CC BY-SA 3.0 / Public Domain 条款使用；其中 `tomato_tomato_je.jpg` 的改编画面按 CC BY-SA 4.0 共享（见上）。
- **输入与共享资产**：不在本目录，不受本目录 LICENSE 覆盖。

## 安全与观看提示

- 成片包含快速反色闪帧（AC/DC 极性反色）、glitch 水平错位、高对比红/白画面，以及一段高密度错误风暴；可能不适合光敏性癫痫或对闪光敏感的观众。
- 公开发布时请参照 Nyankomintsu 项目的做法，在标题/简介或片头加入闪光警告。
- `preview_30s.mp4`（147.8–177.8 s，Execution 段）同样包含强烈闪动，做预览时请一并提示。

## 不含的内容

- 没有 `.mp3`、`.wav`、`.lrc`、角色原图副本、`assets/web` 图片副本或参考视频/参考源码副本；网络图片只读引用。
- 没有从参考项目或参考截图整段复制的代码或美术。
- 没有加入广告、赞助或第三方标识。

## 发布模板（直接可用）

> 非官方同人 PV《world.execute(me); // terminal dragon》（GPT / OpenAI Codex 版，AI 生成内容）。
> 原曲与歌词：Mili；角色原图：ZipZipPipe（非商业使用，已署名）；界面风格致敬 OpenAI Codex，与 OpenAI 无隶属关系。
> 网络图片：Wikimedia Commons — 茄子/番茄/虎斑猫/全视之眼版画（含 CC0、CC BY-SA 3.0 与 Public Domain；作者/许可见 CREDITS.md；番茄改编画面按 CC BY-SA 4.0 共享）。
> 本片为 AI 辅助生成，非商业，转载/二创请保留以上署名并勿商用。含快速闪动画面，请光敏人群谨慎观看。
