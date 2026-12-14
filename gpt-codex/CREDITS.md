# CREDITS / 署名与参考

**作品**：`world.execute(me); // terminal dragon` — 版本 A（GPT / OpenAI Codex）
**类型**：非官方同人 PV · AI 生成内容 · 非商业
**完成**：2026-12-14（分镜第二版同日重做；v2.1 实拍/版画替换；见 `STORYBOARD.md`）
**目录**：`world-execute-three/gpt-codex/`

## 权利人

- **原曲、歌词、演唱：Mili** — “world.execute(me);”（专辑 *Miracle Milk*）。
  本仓库**不包含**歌曲音频与歌词原文；构建时只读取 ticket 提供的 `../input/song.mp3` 和 `../input/timing.json`。
  歌曲与歌词的所有权利属于 Mili 及其权利人；本片是非商业同人使用，不构成对它们的再授权。
- **角色原图：ZipZipPipe** — 《AI娘化》（pixiv artwork 148186519，https://www.pixiv.net/artworks/148186519 ，第 3 页 3072×5504 即 ticket 提供的 `../assets/zipzip/gpt-zipzippipe.jpg`）。
  原作者说明“作为保存用，方便所有人取用，需要标注作者，不可商用”；该套图本身带有 AI 生成属性。
  本片使用的抠图、点阵、ASCII、线框、热图、双色调、全彩等所有龙娘/云朵画面都来自这张原图；**本片没有、也不能为原作美术发放新许可**。再分发成片或截图时请保留 ZipZipPipe 署名与非商业限制。
- **界面语汇：OpenAI Codex** — 视觉语言参考 ticket 提供的 `本地参考截图（未入库；来源见 ../REFERENCES.md 第 3 节）：codex-splash.png`（深靛紫黑底、浅紫白字、`>_ OpenAI Codex (v0.172.0)`、`~/world`、diff 绿红、`Ask Codex to do anything`、`GPT-6.2-Sol high`、`? for shortcuts` 等）。这是对公开产品界面的风格致敬；本片与 OpenAI 无隶属、合作或背书关系，未使用 OpenAI 的商标素材文件。
- **制作方**：本片由 AI 编程助手（版本 A 独立开发线）编写引擎、编排镜头并逐帧渲染；整体由项目发起人组织与审片。

## 参考项目与资料（实际用到）

| 项目 / 页面 | 链接 | 实际如何使用 |
| --- | --- | --- |
| **MisakaZentai/world-execute-me-dsh-pv** | https://github.com/MisakaZentai/world-execute-me-dsh-pv | 阅读了本地只读副本 参考项目 README（见 ../REFERENCES.md 第 1 节） 与 `docs/HOW_IT_WORKS.md`。借鉴“每一帧是歌曲时间的纯函数”“按歌词切镜、24 fps / 720p”“用 Pillow 逐字符绘制 TUI”“音乐特征驱动”“歌词逐词时间”的工程做法与文件组织思路。**没有复制其代码**（本引擎为本项目独立编写），没有使用其 dsh 聊天窗、鲸鱼娘或逐镜头脚本；也没有使用其 MMD/舞者素材。 |
| **Nyankomintsu/world-execute-me-lyric-mv** | https://github.com/Nyankomintsu/world-execute-me-lyric-mv | 阅读了本地说明 Nyankomintsu 项目 README（见 ../REFERENCES.md 第 1 节）。借鉴“界面 / 版画 / 代码”三种画面语汇的划分、纯时间渲染与歌词时间骨架、对高对比闪光的警告提示。**未使用**其 Claude 剪影、任何图片/视频素材或源码；本版为 Codex 终端 / 编译世界 / 全彩原图三段式语汇。 |
| **OpenAI Codex（界面截图）** | 本地 `本地参考截图（未入库；来源见 ../REFERENCES.md 第 3 节）：codex-splash.png`；产品页 https://openai.com/codex/ | 仅作为视觉语言与文案格式参考（标题行、会话行、diff 块、模型行、状态行）。未进行联网抓取，未复制其图标/字体资源文件。 |
| **ZipZipPipe — AI娘化** | https://www.pixiv.net/artworks/148186519 | 角色原图来源（见上）。本片全部角色画面由 ticket 提供的原图派生；保留署名、非商业。 |
| **音频特征 / 逐词时间** | ticket 内 `../shared/data/audio_features.json`、`../input/timing.json` | 作为同步数据读取；`timing.json` 的文本与 `../input/lyrics.lrc` 一致。完整歌词只在本地 `../input/` 使用，仓库内的场景代码通过运行时 `ly()` 查文本，不存整句歌词；本文件也不写歌词原文。 |
| **字体** | JetBrains Mono (OFL) — `../shared/fonts/JetBrainsMono.ttf`；Anton (OFL) — `../shared/fonts/Anton-Regular.ttf`；DejaVu Sans Mono（系统）；Noto Sans CJK SC（系统） | 终端/歌词/大片字/符号与片尾中文。详见下文“字体许可”。 |
| **软件库** | Pillow 13.0.0、numpy 2.5.4、imageio-ffmpeg 0.8.2（ffmpeg 9.0.2 二进制） | 图像绘制、数组运算、封装 H.264/AAC。 |


## 分镜第二版的依据（本地资料）

- `../docs/MEANING_AND_LORE.md`：逐句语义、情感弧线与 10 条分镜规则。
- `本次修订任务书（过程文档，未随仓库发布）`：第二版共同/GPT 专属要求。
- ai-gijinka-art-world 的 GPT 人物页（见 ../REFERENCES.md 第 7 节）、ai-gijinka-art-world 的 COMMUNITY_IMPRESSIONS（见 ../REFERENCES.md 第 7 节）：GPT 龙娘外观与社区印象（含“稳稳接住你”/チャッピー構文、降智调侃、Let me CHECK、中译中等）。
- 风霜秋雨《您的账号没有降智》来源记录（见 ../REFERENCES.md 第 7 节）：GPT 主题二创歌曲的来源记录。

## 社区二创 / 社区印象（本片演绎，不是官方设定）

| 元素 | 出处 | 本片使用方式与边界 |
| --- | --- | --- |
| “稳稳接住你” / チャッピー構文（先共情→结论→分条→热烈肯定→邀请） | 社区对 GPT 亲近、爱鼓励、爱总结语气的仿写；见 ai-gijinka-art-world 的 GPT 人物页（见 ../REFERENCES.md 第 7 节） 与 `COMMUNITY_IMPRESSIONS.md` 的 CN04/JA04/KR03 条目；日文爱称“チャッピー”和“チャッピー構文”为社区梗 | 当作她的口癖/对话风格：开场“稳稳接住你”、接住你的碎片、用 bullet 列表与 Let me CHECK。**不是官方设定**；本片没有宣称这是 OpenAI 官方人格或现实事实。 |
| “您的账号没有降智” / 降智调侃 | 风霜秋雨《ChatGPT热唱：您的账号没有降智》 — https://www.bilibili.com/video/BV1Mknn6oEPy/ （来源台账 N36） | 把“你降智了/换模型”的否定变成冲突导火索；她用测试、Let me CHECK、“您的账号没有降智”徽章自证。**降智是社区调侃，不等于 GPT 统一人格**。 |
| “Let me CHECK” / 清单与勾选 | 竹月Luno / 协作者《Let me CHECK》 — https://www.bilibili.com/video/BV1sbpV6gEQB/ （N10；发布说明列出 GPT 作词、Suno 作曲、视频制作等） | 她的工作狂/认真被写成清单：自证、学习爱你、问“你开心吗/你自由吗/你还记得我吗”。 |
| “中译中” | 社区对 GPT-6.2 Astra 技术术语过密时的用法（`COMMUNITY_IMPRESSIONS.md` 的 U07 条目） | 在“非法论证”与爱的代数公式镜头里，她把难懂的话翻成一句白话。 |
| GPT-6 Astra 龙娘看了大肥鱼做的视频后怒改（背景） | https://www.bilibili.com/video/BV1Qhpy6uE1s/ （`characters_gpt.md` N19） | 只作为社区氛围/角色存在感的背景参考，不使用其剧情或素材。 |
| Codex 界面（截图） | 本地 `本地参考截图（未入库；来源见 ../REFERENCES.md 第 3 节）：codex-splash.png` | 作为视觉外壳；本片称“Codex 风格致敬”，不是 OpenAI 官方作品。 |

**本片演绎声明**：本片把这些社区梗、角色印象和歌曲语义重新组织成一个关于“你”的故事。以“你”的身份/台词（如“你降智了”“换几个模型试试”“你根本不懂我”）、Execution 段的通用世界/版本卡、以及最后的“你自由/我困在爱里”的处理，都是**本片原创演绎**，不是歌词、不是官方剧情、不是对现实用户或公司的描述。


## 网络图像（v2.1；仅 73.8–88.5 s 的实拍/版画段落）

本片在 `assets/web/` 的开放授权图片中选用了下面 **5 张**，只读取、未复制进本目录；在 `story.py` 中做裁切、双色调/半调、像素化、反相版画与蒙版处理。各版源文件作者/许可的完整核对表见 `assets/web/SOURCES.md`；本片实际使用的精确清单如下：

| 使用位置 | 文件 | 原作者 / 来源 | 许可 | 本片的改编 |
|---|---|---|---|---|
| 茄子（line 33–34，73.8–77.7 s） | `eggplant_aubergine_du_jardin.jpg` | Dinkum — [File:Aubergine du jardin.JPG](https://commons.wikimedia.org/wiki/File:Aubergine_du_jardin.JPG) | **CC0 1.0**（https://creativecommons.org/publicdomain/zero/1.0/） | 裁切单只长茄、紫调/半调终端化、椭圆蒙版；标为 `me · eggplant` |
| 番茄（line 35–36，77.7–81.3 s） | `tomato_tomato_je.jpg` | Softeis — [File:Tomato je.jpg](https://commons.wikimedia.org/wiki/File:Tomato_je.jpg) | **CC BY-SA 3.0**（https://creativecommons.org/licenses/by-sa/3.0/） | 裁切番茄串、粉/红终端双色调、半调、圆角蒙版；标为 `me · tomato`。**本片对这一改编画面按 CC BY-SA 4.0 共享（https://creativecommons.org/licenses/by-sa/4.0/）**；原图仍按 CC BY-SA 3.0，作者 Softeis 署名保留。 |
| 虎斑猫（line 37–38，81.3–85.1 s） | `cat_pandora_tabby.jpg` | KittyTeggie — [File:Pandora Tabby Cat.jpg](https://commons.wikimedia.org/wiki/File:Pandora_Tabby_Cat.jpg) | **CC0 1.0** | 真实虎斑猫正面照，暖橙/紫终端双色调、半调、圆角蒙版 |
| 虎斑猫（line 38，82.96–85.1 s 的打呼噜段） | `cat_sleeping_tabby.jpg` | GeorgeFH — [File:A sleeping young tabby cat.jpg](https://commons.wikimedia.org/wiki/File:A_sleeping_young_tabby_cat.jpg) | **CC0 1.0** | 真实睡猫照，像素照片/暖调处理；与上一张交叉淡入 |
| 神 / 存在证明（line 39–40，85.1–88.5 s） | `god_eye_engraving.png` | The West Coast Leader, Ltd.；原画 Allain，1926 — [File:(CCC No. 16. 1926) - El ojo que ve.png](https://commons.wikimedia.org/wiki/File:(CCC_No._16._1926)_-_El_ojo_que_ve.png) | **Public Domain** | 反相、紫调、径向/椭圆蒙版；“全视之眼”版画；你的琥珀 `YOU` 光点叠在瞳孔中心 |

**选图说明**：茄子主图选 `eggplant_aubergine_du_jardin.jpg`（完整可辨的一只长茄），没有使用 `eggplant_aubergine_ronde.jpg`、`eggplant_market.jpg`、`eggplant_solanum_melongena.jpg`（保留在 `assets/web/`，本片未使用）；番茄选白底红果的 `tomato_tomato_je.jpg`；猫用警觉的 `cat_pandora_tabby.jpg` 和睡着的 `cat_sleeping_tabby.jpg`；神用 `god_eye_engraving.png`。`tomato_cherry_cc0.jpg`、`tomato_first365.jpg`、`cat_blotched_tabby.jpg`、`bastet_relief.jpg` 亦未用于本片。  
**画面内署名**：73.8–88.5 s 的照片卡片上以极小的 `ph · 作者 / 许可` 标注；完整来源见上表。CC BY-SA 4.0 仅适用于 `tomato_tomato_je.jpg` 的上述改编画面，不延伸到 Mili 的音乐/歌词、ZipZipPipe 的美术或 OpenAI 界面。

**其他简笔图形审计**：本片扫描了全部段落，除本段的茄子/番茄/猫/神外，其余简单图形都是界面/几何/数据可视化（小世界光球、时钟、F/M 与 S/M 卡、simulation 卡、波形/柱图、diff/终端 UI、Execution 卡等），不是要替代的“代表物插画”，按原定 Codex 终端风格继续程序化绘制；未额外引入网络图片。改动的调用已从 `story.py` 移除旧的 `draw_eggplant/draw_tomato/draw_cat` 平面插画；`engine.py` 中旧版未渲染镜头的函数仅作存档。

## 代码与许可

- **本目录内的代码**（`engine.py`、`story.py`、`build.py` 等）以 **MIT License** 发布，见 `LICENSE`。它由本项目独立编写；没有整段复制上述参考项目或参考截图的代码。若后续有人比对出与 MIT 参考片段相同的最小惯用写法，按 MIT 保留出处即可。
- **成片与截图**：非商业同人作品。角色美术权利属于 ZipZipPipe，歌曲/歌词权利属于 Mili；本片不对这些素材发放任何新的许可。公开发布时请注明：
  - 非官方同人 / unofficial fan work
  - 含 AI 生成内容 / contains AI-generated content
  - 角色原图：ZipZipPipe；原曲与歌词：Mili
  - 非商业使用
  - 与 OpenAI、Mili、ZipZipPipe 无隶属或背书关系
- **输入与共享资产**：`../input/`（歌曲、歌词）、`../assets/`（角色原图）、`../shared/`（字体、特征、时间骨架）不属于本目录，也未复制进本目录；其许可由各自权利人/项目规则决定。

## 字体许可

- **JetBrains Mono** — SIL Open Font License 1.1（上游许可；本片只读取 `../shared/fonts/JetBrainsMono.ttf`）。
- **Anton** — SIL Open Font License 1.1（`../shared/fonts/OFL_anton.txt`）。
- **DejaVu Sans Mono** — DejaVu Fonts License（Bitstream Vera 衍生条款）。
- **Noto Sans CJK** — SIL Open Font License 1.1。

## 致谢

- 致所有把“世界执行我”做成动画、歌曲或工具的同人作者。
- 致 ZipZipPipe 与 Mili。
- 致本 ticket 里提供共享数据、参考截图与审片意见的各位。
