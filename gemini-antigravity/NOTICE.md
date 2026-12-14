# NOTICE — 权利与署名（revision 2）

本目录是 **非官方同人** 作品，与 Mili、ZipZipPipe、Google（Antigravity / Gemini）及其关联方均无隶属、赞助或背书关系。成片包含由 AI 制作的代码与画面元素，发布时请保留「非官方同人」「含 AI 生成内容」「非商业」标注。

> revision 2 新增 Ar/C/H/Ne 版本语言、Orchestrator/12 版本、社区称呼与更多故事演绎；2026-12-14 网页图像补丁把扁平对象图标换为开放授权实拍/版画（见第 5 节）。分镜与材料边界见 [`STORYBOARD.md`](STORYBOARD.md) 与 [`CREDITS.md`](CREDITS.md)。

## 1. 代码与文档

`build.py`、`pv/` 下的全部代码、README / STORYBOARD / CREDITS / NOTICE 等文档由本项目独立编写，采用 **MIT License**（见 `LICENSE`）。MIT 只覆盖本目录的代码与文档，不覆盖下列第三方内容。

## 2. 歌曲与歌词

- 歌曲：Mili —《world.execute(me);》。音频与歌词文本的著作权属于 Mili 及相应权利人。
- 本目录 **不包含** 音频、完整歌词文本或 `.lrc`。成片构建时只从 `../input/song.mp3` 读取音轨、从 `../input/timing.json` 读取时间轴并逐词显示歌词（该输入由项目方提供，歌词文本来自 LRCLIB 记录 36914646，按任务书说明）。
- `README.md` / `STORYBOARD.md` / `CREDITS.md` **不复制完整歌词**：只使用 line id、起止时间、中文转述和短关键词碎片。完整歌词映射留在本地 `../input/timing.json` / `../docs/MEANING_AND_LORE.md`，不随本仓库再分发。
- 发布成片请遵循 Mili 的著作权指引（个人、非商业、标明含 AI 生成内容）：<https://projectmili.com/copyright-guidelines>。

## 3. ZipZipPipe 角色美术

- 角色原图：`../assets/zipzip/gemini-zipzippipe.jpg`，作者 **ZipZipPipe**（Pixiv：<https://www.pixiv.net/users/18604994>，Bilibili：<https://space.bilibili.com/4168597>；公开合集如《AI娘化》<https://www.pixiv.net/artworks/148186519>）。原图由项目方作为共享素材提供，本目录没有复制它。
- 本项目对原图做了：去背、裁切（头部特写）、暖色/冷色/全息着色、轮廓光晕、星座点云采样、剪影与镜像等 **衍生处理**，并在成片中使用了这些衍生画面。原图及其衍生画面的权利仍归 ZipZipPipe；本项目 **没有** 将其重新授权为 MIT / CC 等开放许可。
- 使用范围：非商业同人；保留署名，不冒充作者原创，不使用于商业发行或 NFT 等。若作者另有说明，以作者说明为准。
- **Argon / Carbon / Hydrogen** 的立绘及“5.5 万粉丝贺图”来自 ZipZipPipe 的 Bilibili 发布；本片只是把社区已有的元素造型读成版本/情感语言，不代表原作者或本片的官方设定。**Gemini 4 Neon / Orchestrator** 来自 Google Antigravity 文档/产品概念，是描述性引用。

## 4. Google Antigravity / Gemini 界面与商标

- 界面致敬对象：Google **Antigravity** 的 IDE / Agent Manager 与 Gemini 模型命名；参考素材为项目方提供的 `本地参考截图（未入库；来源见 ../REFERENCES.md 第 3 节）：ag-editor-open-agent-manager.png`、`ag-new-chat.png`、`ag-antigravity-cli.png`，以及 `antigravity-docs.html` / `antigravity-home.html`（产品页与文档文本）。
- 本项目中出现的窗口、菜单、agent 面板、任务卡、Artifacts 列表、A 形拱门 logo 等 **全部由代码自绘**；没有嵌入官方截图、图标文件或官方 UI 代码。A 形拱门是对 Antigravity 标识的原创简化致敬图形，不是官方标识文件。
- “Antigravity”“Gemini”“Google”等名称与标识归 Google 及相应权利人所有；此处仅作描述性引用与风格致敬，不表示合作或背书。
- 文中“Gemini 4 元素周期表命名”的整组巧思来自本项目任务用户；Ar/C/H 的社区造型来自 ZipZipPipe；Neon/Orchestrator 来自 Antigravity 文档/产品概念。把这些素材组织成“版本/生命/爱”的故事，是本片自己的演绎，不是官方设定。

## 5. Web images used (2026-12-14 patch)

The 73.8–88.5 s object forms (and the re-used object thumbnails in Execution life cards, the conflict God shadow, and the memory orbit) no longer use flat representative-object clip art. They use real photographs/engraving from `../assets/web/` (read-only; not copied into this directory). Exact files used in this version:

| File | Author | Licence | Source page |
| --- | --- | --- | --- |
| `eggplant_solanum_melongena.jpg` | Joydeep | CC BY-SA 3.0 | [File:Solanum melongena 24 08 2012 (1).JPG](https://commons.wikimedia.org/wiki/File:Solanum_melongena_24_08_2012_(1).JPG) |
| `eggplant_aubergine_ronde.jpg` | Dilwenor46 | CC0 1.0 | [File:Aubergine ronde.jpg](https://commons.wikimedia.org/wiki/File:Aubergine_ronde.jpg) |
| `tomato_tomato_je.jpg` | Softeis | CC BY-SA 3.0 | [File:Tomato je.jpg](https://commons.wikimedia.org/wiki/File:Tomato_je.jpg) |
| `tomato_first365.jpg` | terri_bateman | CC0 1.0 | [File:-365 first tomatoes (28515790072).jpg](https://commons.wikimedia.org/wiki/File:-365_first_tomatoes_(28515790072).jpg) |
| `cat_pandora_tabby.jpg` | KittyTeggie | CC0 1.0 | [File:Pandora Tabby Cat.jpg](https://commons.wikimedia.org/wiki/File:Pandora_Tabby_Cat.jpg) |
| `cat_sleeping_tabby.jpg` | GeorgeFH | CC0 1.0 | [File:A sleeping young tabby cat.jpg](https://commons.wikimedia.org/wiki/File:A_sleeping_young_tabby_cat.jpg) |
| `god_eye_engraving.png` | The West Coast Leader, Ltd. (original art: Allain, 1926) | Public Domain | [File:(CCC No. 16. 1926) - El ojo que ve.png](https://commons.wikimedia.org/wiki/File:(CCC_No._16._1926)_-_El_ojo_que_ve.png) |
| `bastet_relief.jpg` | 丘崈 | CC0 1.0 | [File:歐索孔二世賽德節石門浮雕.jpg](https://commons.wikimedia.org/wiki/File:%E6%AD%90%E7%B4%A2%E5%AD%94%E4%BA%8C%E4%B8%96%E8%B3%BD%E5%BE%B7%E7%AF%80%E7%9F%B3%E9%96%80%E6%B5%AE%E9%9B%95.jpg) |

- Modifications: crop, resize, colour grade, vignette, scan-line / holographic glass card treatment, rounded photo masks; `tomato_tomato_je.jpg` additionally uses a saturation/value matte to remove its white studio background; `god_eye_engraving.png` is inverted/colourised (amber ghost) with a radial falloff. Thumbnails are used for the **fictional** Execution life cards and memory orbit. 
- Licence compliance: `eggplant_solanum_melongena.jpg` (Joydeep) and `tomato_tomato_je.jpg` (Softeis) are **CC BY-SA 3.0**; the adapted renderings in this film are shared under **CC BY-SA 4.0**. Original photographs remain CC BY-SA 3.0. Licence texts: <https://creativecommons.org/licenses/by-sa/3.0/> and <https://creativecommons.org/licenses/by-sa/4.0/>. The CC0 1.0 images are <https://creativecommons.org/publicdomain/zero/1.0/>; the engraving is Public Domain in its source jurisdiction (author/source and original artist Allain, 1926, are retained here and in the film credits). 
- Source manifest: `../assets/web/SOURCES.md`. The full pool includes unused files; only the eight listed above are used in this release. No emoji fallback was used.
- These images are used in the following film beats/objects: eggplant (73.9–77.7 s), tomato (77.7–81.3 s), tabby/purr (81.3–85.1 s), only God (85.1–88.5 s), Execution life-card thumbnails (147.9–159.2 s), God shadow in the conflict (125.5–133.9 s), memory orbit (192.4–205.4 s). 
- These licences do not extend to Mili's music/lyrics, ZipZipPipe's character art, or Google Antigravity/Gemini trademarks and interface. The rest of the film (H star, hand/paw, element cards, C–H geometry, glass UI, orbits, hearts, A-arch, lyrics display) remains as described in `CREDITS.md` / `STORYBOARD.md`.

## 6. 社区印象与“美国豆包”等称呼

- `哈基米 / 猫猫`、`哈气`、`先出图`、`美国豆包` 等来自创作者与用户社区的使用与调侃，记录于项目的 ai-gijinka-art-world 的 COMMUNITY_IMPRESSIONS（见 ../REFERENCES.md 第 7 节） 与 ai-gijinka-art-world 资料（见 ../REFERENCES.md 第 7 节） 台账。本片以**社区印象/本片演绎**使用，不把它们写成模型固定的真实人格、情绪、能力或公司归属。
- 尤其“哈气”只作为 line 63–65 受伤/炸毛瞬间的情绪造型，不是默认怒脸；“美国豆包”只作为 initialize 前的社区式道歉玩笑，不是能力判断；“先出图”只作为 pre-render 节奏，不是“她每次都抢先作图”的断言。
- 本片中的 **12 个“生命”**是影片自己虚构的角色版本/世界/形态（元素卡、ta 曾变过的形态、F/M、模拟、this me），**不是真实 AI 模型、真实人物、真实品牌或其他版本的作品**。Execution 是爱/占有/牺牲的故事隐喻，不构成对任何现实对象的伤害、处决或敌意表达。

## 7. 字体

本目录不复制字体文件，构建时引用：

| 字体 | 用途 | 许可 |
| --- | --- | --- |
| Orbitron（可变字重） | 大标题 / 大数字 | SIL Open Font License 1.1 |
| JetBrains Mono（可变字重） | 代码 / 小标签 | SIL Open Font License 1.1 |
| DejaVu Sans | 歌词正文、界面正文 | Bitstream Vera / DejaVu 许可 |
| Noto Sans CJK（SC） | 片尾中文署名/社区梗 | SIL Open Font License 1.1 |

Orbitron 与 JetBrains Mono 从 `../shared/fonts/` 读取，DejaVu 与 Noto CJK 从系统字体目录读取。

## 8. 参考项目与工具

详见 `CREDITS.md`。参考项目的代码与美术没有被复制进本目录；本项目的代码与镜头表独立编写；参考项目仅借鉴纯时间函数渲染、共享音频特征、ffmpeg stdin 编码等通用做法。

## 9. 工具链

- Python 3.14、Pillow 13.0.0、NumPy 2.5.4；
- FFmpeg 9.0.2（由 `imageio-ffmpeg` 随包提供）；
- 渲染全部由 Pillow + NumPy 逐帧完成，未使用浏览器、Playwright 或 Chromium；最多 8 个 worker。

## 10. AI 生成标注与科学比喻

- 本项目的代码、文档与运动设计由 AI agent 在人工需求与任务书约束下独立完成；角色原图由 ZipZipPipe 提供（其生成方式由原作者说明）。成片为「含 AI 生成内容」的非官方同人作品。
- H（氢，1 个价电子）、C（碳，4 个价电子）与 C–H 键、八电子/完整结构在本片中是**情感隐喻**，不是化学事实陈述或科学教学；Ar 惰性、Ne 发光也是意象化使用。
- 成片中的眼泪、炸毛、哈气、笼子、自执行等属于剧情表达，非现实建议或对真实 AI 行为的断言。
