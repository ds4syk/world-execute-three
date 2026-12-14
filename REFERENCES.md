# 参考项目与资料来源

本文件列出制作 `world-execute-three` 三版 PV 时直接使用、结构借鉴或查阅过的项目与页面。三版由三条独立实现线并行完成；具体每一版用了什么，另见各子项目 README 的“参考”一节。

## 1. 直接仿照 / 方法参考（核心）

| 项目 | 链接 | 用到了什么 |
|---|---|---|
| **MisakaZentai / world-execute-me-dsh-pv** | https://github.com/MisakaZentai/world-execute-me-dsh-pv | 用户点名的仿照对象。本项目的总体形态（代码逐帧渲染、每帧是歌曲时间的纯函数、1280×720/24fps、左侧 harness 界面 + 右侧角色世界、逐词歌词条）来自它；复用其**无歌词文本的逐词时间数据** `data/timing/*`（MIT）与“LRC 文本 + 时间骨架回填”的做法；查看了 `docs/HOW_IT_WORKS.md`、`docs/preview.jpg`、`tools/lyrics.py`、音乐特征与角色反应代码的思想。**未**复制其 dsh 聊天窗口、鲸鱼娘立绘/镜头脚本；代码 MIT（见 `LICENSES/MIT-MisakaZentai-world-execute-me-dsh-pv.txt`），美术不在其内。原片：https://www.bilibili.com/video/BV1xCai6aE9g/ |
| **Nyankomintsu / world-execute-me-lyric-mv** | https://github.com/Nyankomintsu/world-execute-me-lyric-mv | 用户追加推荐参考。参考了它的制作方法：歌词时间骨架不含文本 + 本地 LRC 回填校验；每帧仅由歌曲时间决定；把画面分为“界面 / 版画 / 代码”等不同语汇；公开提示词与制作记录；片头内容提示与发布署名格式。未使用其代码、提示词文本或 Nyankomint 的角色剪影。原片：https://www.bilibili.com/video/BV186pc65E68/ |

## 2. 角色设计与授权（ZipZipPipe）

| 项目 / 页面 | 链接 | 用到了什么 |
|---|---|---|
| **ZipZipPipe《AI娘化》** | https://www.pixiv.net/artworks/148186519 | GPT（p03）、Claude（p02）、Gemini（p04）三张原始立绘；作者说明「作为保存用，方便所有人取用，需要标注作者，不可商用」，DeepSeek 娘另遵循 CC BY-NC-SA 4.0。2026-12-14 经 Pixiv 公开接口核对。 |
| ZipZipPipe Pixiv / Bilibili | https://www.pixiv.net/users/18604994 · https://space.bilibili.com/4168597 | 作者署名与来源。 |
| ZipZipPipe《大AI和小AI们》 | https://www.bilibili.com/video/BV1tE9XBbErS/ | 角色 Q 版/设定展示与 DeepSeek 二创许可说明的来源之一（通过 ai-girls / ai-gijinka-art-world 的记录转引核对）。 |
| ZipZipPipe《“亿万”身家的她们》 | https://www.bilibili.com/video/BV1bARXBYEZz/ | 作者关于图片开放分享、允许再创作的说明（经 ai-girls NOTICE 转引）。本项目按“署名 + 非商业”使用。 |
| **shuaizenge / ai-girls** | https://github.com/shuaizenge/ai-girls | 三张 ZipZipPipe 原图的下载来源与素材清单/NOTICE（`catalog.json`、`NOTICE.md`）；其 `NOTICE.md` 已复制为 `assets/zipzip/UPSTREAM_ai-girls-NOTICE.md`。 |
| **Tests4gptplay / ai-gijinka-art-world** | https://github.com/Tests4gptplay/ai-gijinka-art-world | 角色视觉基准/社区印象/授权整理（GPT 银发龙娘、Claude 橙发书娘、Gemini 猫耳星饰）；其中 [《world.execute(me);》AI MV 创作潮流与作品索引](https://github.com/Tests4gptplay/ai-gijinka-art-world/blob/main/research/2026-10-27/WORLD_EXECUTE_ME_MV_WAVE.md) 与 [RIGHTS.md](https://github.com/Tests4gptplay/ai-gijinka-art-world/blob/main/RIGHTS.md) 用于核对社区形象与许可边界。 |
| Culaccino 九角色设计 / @甶丶 ai-chan-designs | 见 ai-gijinka-art-world 的 `characters/culaccino-designs.md`、`characters/fuzhu-ai-chan-designs.md` | 仅作为“其他可选视觉分支”查阅；本项目按用户要求使用 ZipZipPipe 的形象，未采用这些分支的图。 |

## 3. harness 界面与产品资料

| 项目 / 页面 | 链接 | 用到了什么 |
|---|---|---|
| **OpenAI Codex** | https://github.com/openai/codex | Codex CLI/界面语言；`docs/`、README；官方仓库内的 `.github/codex-cli-splash.png` 作为界面参考（本地参考截图，未入库）：深靛紫、`>_ OpenAI Codex (v0.172.0)`、`Ask Codex to do anything`、diff 绿/红、`GPT-6.2-Sol high` 等。界面由代码重绘，不是截图素材。 |
| **Anthropic Claude Code** | https://github.com/anthropics/claude-code | Claude Code 终端界面语言：橙/暖黑配色、`✻ Welcome to Claude Code!`、`⏺`/`⎿`、工具调用（Read/Edit/Write/Bash）、`✻ Thinking…`、`? for shortcuts`、待办列表等；参考其公开 README/文档与社区截图描述。界面由代码重绘。 |
| **Google Antigravity** | https://antigravity.google/ · https://antigravity.google/docs | 产品定位与 UI 语汇：Agent Manager / Projects、并行 agent、Artifacts（Implementation plan / Walkthrough / Visual screenshots）、Browser、Review changes、Swarm、`Gemini 4 Argon`/`Gemini 4 Neon` 等；站点截图 `editor-open-agent-manager.png`、`new-chat.png`、`antigravity-cli.png` 作为界面参考（本地参考截图，未入库）。界面由代码重绘。 |
| 社区同曲 Claude Code 终端版（f0909172434 / world-execute-me-claude-code） | https://github.com/f0909172434/world-execute-me-claude-code · 原片 https://www.bilibili.com/video/BV1xFHi6vEBq | 在社区索引中看到：把 DSH 双栏叙事改写为 Claude Code 终端；仅作“终端版已有先例”的背景参考，本项目三版均为独立实现。 |

## 4. 《world.execute(me);》社区创作与索引（背景 / 查漏）

来源：ai-gijinka-art-world 的《AI 模型／AI 娘 MV 创作潮》索引及 GitHub 检索。以下项目未全部逐一下载或细看；列在这里是为了给出检索到的全部同曲参考入口，并说明本项目没有把“模型制作方”与“画面角色”混为一谈。

- 野生大K《GPT6-Astra眼中的 world.execute(me)》 https://www.bilibili.com/video/BV1Jwhy6BEMJ/
- 南辰燏炚《[opus 5.5] world.execute(me);》 https://www.bilibili.com/video/BV1vthX6XEwm/
- 梦猚owo《Gemini 3.8flash眼中的 world.execute(me)》 https://www.bilibili.com/video/BV14uho6HErh/
- 三喵与渔叉《大肥鱼自己做的 world.execute(me);》 https://www.bilibili.com/video/BV1Pjah61Eqs/
- 西西弗斯的风车《如果聊天窗口就是她的整个世界》 https://www.bilibili.com/video/BV1xCai6aE9g/ （参考片 B 站成片）
- bilikkzz《KIMI-K3眼中的 world.execute(me);》 https://www.bilibili.com/video/BV16YaW6SEMk/
- 林原林海《用五亿token在cmd上演出大肥鱼的 world.execute(me)》 https://www.bilibili.com/video/BV1oxam6kEVh/
- 风城烟雨《world.execute(me); by Qwen3.8-flash》 https://www.bilibili.com/video/BV1jPaU62Evk/
- 苍狐的膝盖《啥子混元生成的 world.execute(me)》 https://www.bilibili.com/video/BV1aWaC6tEbm/
- WT-Studio《GLM5.3-Flash_world.execute(me)》 https://www.bilibili.com/video/BV194HB69EfT/
- 月梦茜《来看 MiMo V2.6 Flash 制作的 world.execute(me);》 https://www.bilibili.com/video/BV11VHh6nEe4/
- 《world.execute(me); · Claude 眼中的世界》（Claude Code 终端版） https://www.bilibili.com/video/BV1xFHi6vEBq · 源码 https://github.com/f0909172434/world-execute-me-claude-code
- 真寻Mahiro《用10亿 token、13017 帧画出 Claude 眼中的世界》 https://www.bilibili.com/video/BV186pc65E68/ （Nyankomintsu 项目成片）
- 《Deepseek v4.1-flash 大肥鱼眼中的 world.execute(me)》 https://www.bilibili.com/video/BV1nLpv6bESe/
- 默空诺《九位 AI 娘化 world.execute(me)》 https://www.bilibili.com/video/BV1ARpZ6wEB7/
- 默空诺《GPT-6 Astra 龙娘看了大肥鱼做的视频后怒改》 https://www.bilibili.com/video/BV1Qhpy6uE1s/
- 《DeepSeekFlash-1017眼中的 world.execute(me);》 https://www.bilibili.com/video/BV1oyJi62EV1/
- bearx_unofficial《world.execute(me)——来自大模型的合奏！》 https://www.bilibili.com/video/BV1B9J96eE8f
- 二月木- 的 ESP32 工牌播放版 https://www.bilibili.com/video/BV1qMHr6eEyy/ （跨媒介改编）
- 续作/相邻作品（不是同一首歌）：《world.search(you);》 https://www.bilibili.com/video/BV18YHf63EyC/ ；GPT/Codex《Wrap Me In Plastic》 https://www.bilibili.com/video/BV19aaB62EJv/
- 社区作品馆：https://github.com/beiwater/awesome-world-execute-me · AI 渲染大赛专题：https://render.xiaoke.ai/challenges/world-execute-me

### GitHub 上检索到的同曲代码项目（查阅/筛选）

| 仓库 | 链接 | 备注 |
|---|---|---|
| UM7lab / world.execute.me.html | https://github.com/UM7lab/world.execute.me.html | HTML 呈现版；README 给出音频托管链接（本项目用户给出的音频链接即来自其站点）。 |
| yym8224961 / world.execute-me-ascii | https://github.com/yym8224961/world.execute-me-ascii | ASCII 版本，社区索引中较受欢迎。 |
| daun-io / world.execute.me.py | https://github.com/daun-io/world.execute.me.py | Python 实现。 |
| FrostNovaOrg / world-execute-web | https://github.com/FrostNovaOrg/world-execute-web | 浏览器实时逐帧渲染。 |
| HuJK / world-execute-me-mv | https://github.com/HuJK/world-execute-me-mv | 同曲 MV 尝试。 |
| Kritzkingvoid / Execute.SingAlone-Me- | https://github.com/Kritzkingvoid/Execute.SingAlone-Me- | 同曲控制台动画。 |
| ProbiusOfficial / world.execute.me | https://github.com/ProbiusOfficial/world.execute.me | 同曲小项目。 |
| Galen563 / world.execute-me | https://github.com/Galen563/world.execute-me | **本制作实际取得音频的镜像**：仓库中的 `Mili - world.execute (me) ;.mp3`（320 kbps，211.913 s，sha256 见 `NOTICE.md`）。 |

## 5. 工具、数据与字体

- **LRCLIB** 条目 36914646：https://lrclib.net/api/get/36914646 （同步歌词；本地生成 `input/lyrics.lrc`，不随仓库分发）。
- **Mili Copyright Guidelines**：https://projectmili.com/copyright-guidelines （个人非商业二创；标注 AI 生成内容）。
- **Mili - world.execute(me);** 官方 MV：https://www.youtube.com/watch?v=ESx_hy1n7HA ；原曲专辑《Miracle Milk》。
- **Pillow / NumPy / imageio-ffmpeg / FFmpeg**：逐帧绘制与编码。
- **字体**：Space Mono（OFL）、Anton（OFL）、JetBrains Mono（OFL）、Orbitron（OFL）来自 Google Fonts；Noto Sans/Serif CJK、DejaVu、Liberation Mono、Noto Sans Mono 为系统字体。

## 6. 声明

- 参考项目与资料仅用于研究、对照与署名；不表示其作者认可或参与本项目。
- 音乐、歌词属于 Mili 及权利人；角色设计属于 ZipZipPipe；harness 名称与界面属于各自公司；本项目不授予这些内容的再许可。

## 7. 第二版分镜修订新增参考：歌词含义与角色社区故事

用户反馈（2026-12-14）：第一版“图文无关有点严重，尽量先理解歌词含义，再结合各 ai 的故事与社区二创设计分镜”；并补充“gemini4 系列是用元素周期表命名的，可以结合一下”。第二版据此重做三版分镜，新增依据：

| 资料 | 链接 | 用到了什么 |
|---|---|---|
| ai-gijinka-art-world · GPT 人物页 | https://github.com/Tests4gptplay/ai-gijinka-art-world/blob/main/characters/gpt.md | 白龙外观识别；社区印象“亲近、爱鼓励、解释欲/总结欲旺盛”；“稳稳接住你”“チャッピー構文”“中译中”；“降智”只是社区梗、不是固定人格；《Let me CHECK》工作主题、《GPT-6 Astra 龙娘怒改》用例。 |
| ai-gijinka-art-world · Claude 人物页 | https://github.com/Tests4gptplay/ai-gijinka-art-world/blob/main/characters/claude.md | 橙发书卷外观；社区印象“认真谨慎、讲逻辑、重诚实与边界，同时细致体贴”；“You're absolutely right!”+道歉梗；“封号/风纪委员”是社区整活/比喻，不是现实封号事实；媒体“被严管的圣女大小姐”综述。 |
| ai-gijinka-art-world · Gemini 人物页 | https://github.com/Tests4gptplay/ai-gijinka-art-world/blob/main/characters/gemini.md | 猫娘外观；社区爱称“猫猫/哈基米”；“哈气”是社区调侃；“美国豆包”；“先出图”（日语社区用例）；ZipZipPipe 的 Gemini 4 设计 **Argon / Carbon / Hydrogen**；Antigravity 文档中的 **Gemini 4 Neon / Orchestrator**。 |
| ai-gijinka-art-world · COMMUNITY_IMPRESSIONS | https://github.com/Tests4gptplay/ai-gijinka-art-world/blob/main/COMMUNITY_IMPRESSIONS.md | 多语言社区称呼/性格倾向/梗的出处与边界（CN04、JA05、EN07、U05、U07、M21 等）。 |
| 风霜秋雨《ChatGPT热唱：您的账号没有降智》 | https://www.bilibili.com/video/BV1Mknn6oEPy/ | GPT 社区歌曲；“降智”题材作为本片“你指责/离开”的演绎素材（页面记录：词 GPT 6 Astra、曲 Suno、图 GPT、PV Opus 5.5）。 |
| 风霜秋雨《Claude热唱：您的账号已被封禁》 | https://www.bilibili.com/video/BV1Hzpm6hEaY/ | Claude 社区歌曲；“封号/账号已被封禁”作为本片“你离开”的演绎素材（页面记录：词/ PV Opus 5.5、曲 Suno V6、图 GPT）。 |
| 竹月Luno《Let me CHECK》 | https://www.bilibili.com/video/BV1sbpV6gEQB/ | GPT 龙娘工作主题歌曲；“清单/核对/CHECK”作为 GPT 版的工作狂与自证元素。 |
| 《GPT-6 Astra 龙娘看了大肥鱼做的视频后怒改》 | https://www.bilibili.com/video/BV1Qhpy6uE1s/ | 社区 GPT 龙娘参与同曲 MV 修订的用例（背景）。 |
| 用户追加巧思：Gemini 4 元素周期表命名 | —（用户消息） | 第二版 Gemini 版把 H/C/Ne/Ar + Orchestrator 做成她的版本/形态/生命/情感语言（详见 `docs/MEANING_AND_LORE.md`）。 |
| 歌词含义拆解与分镜原则 | `docs/MEANING_AND_LORE.md` | 制作团队对歌词的逐段理解、三版故事与社区依据、10 条共同分镜规则（不复制完整歌词）。 |


## 8. 网络实拍/版画图片（茄子/番茄/虎斑猫/神等，开放授权）

按用户反馈「svg 太丑了，自己找点网图」以及「自查其他 svg，能上网找到替代的上网找一下替代」，`assets/web/` 收录了来自 Wikimedia Commons 的实拍/版画图片，用于替换 eggplant/tomato/tabby cat/only God 等段落的扁平矢量插画。逐文件作者、许可、来源链接与用途见 `assets/web/SOURCES.md`（2026-12-14 经 Commons API 核对）。主要来源：

- 茄子：`File:Aubergine ronde.jpg`（Dilwenor46，CC0）、`File:Aubergine du jardin.JPG`（Dinkum，CC0）、`File:Aubergines sur le marché A.jpg`（Renhour48，CC0）、`File:Solanum melongena 24 08 2012 (1).JPG`（Joydeep，CC BY-SA 3.0）。
- 番茄：`File:Tomato je.jpg`（Softeis，CC BY-SA 3.0）、`File:-365 first tomatoes (28515790072).jpg`（terri_bateman，CC0）、`File:Cherry Bambelo tomatoes 2017 A1.jpg`（Fructibus，CC0）。
- 虎斑猫：`File:Pandora Tabby Cat.jpg`（KittyTeggie，CC0）、`File:A sleeping young tabby cat.jpg`（GeorgeFH，CC0）、`File:Blotched tabby bullseye.jpg`（ContraCircuit，CC0）。
- 神/眼睛：`File:(CCC No. 16. 1926) - El ojo que ve.png`（The West Coast Leader, Ltd.；Allain 原画，Public Domain）、`File:歐索孔二世賽德節石門浮雕.jpg`（丘崈，CC0，Bastet 神庙浮雕）。
- 许可：CC0 1.0（<https://creativecommons.org/publicdomain/zero/1.0/>）、Public Domain、CC BY-SA 3.0（<https://creativecommons.org/licenses/by-sa/3.0/>）。使用 CC BY-SA 3.0 原图（`tomato_tomato_je.jpg`、`eggplant_solanum_melongena.jpg`）的改编画面按 CC BY-SA 4.0 共享；各版 CREDITS 保留作者/来源/改动说明。
