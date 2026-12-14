# NOTICE：署名、许可与使用边界

`world-execute-three` 是 Mili《world.execute(me);》的非官方、非商业同人项目。它与 Mili、OpenAI、Anthropic、Google、ZipZipPipe 没有任何从属、合作或背书关系。成片包含原曲，发布/分享请遵守 [Mili Copyright Guidelines](https://projectmili.com/copyright-guidelines)：仅限个人非商业使用，并明确标注“含 AI 生成内容”。本项目由 AI 编码代理（DeepSeek Harness）并行实现；角色美术来自 ZipZipPipe 的公开作品，不是本项目的原创设计。

## 代码

- 本项目自行编写的源码、渲染脚本与文档：**MIT**，见 [LICENSE](LICENSE)。
- 参考项目 `MisakaZentai/world-execute-me-dsh-pv` 的代码：MIT，Copyright (c) 2026 MisakaZentai，许可全文见 [LICENSES/MIT-MisakaZentai-world-execute-me-dsh-pv.txt](LICENSES/MIT-MisakaZentai-world-execute-me-dsh-pv.txt)。本项目借鉴了其“每帧都是歌曲时间的纯函数 / 逐帧渲染 / 不含歌词文本的 timing 骨架”的做法，并复用了其无歌词文本的逐词时间数据；**没有**复制其 dsh 聊天窗口代码、鲸鱼娘美术或逐镜头脚本。
- 参考项目 `Nyankomintsu/world-execute-me-lyric-mv`：仅参考做法（纯时间渲染、歌词时间骨架 + 本地 LRC 回填、界面/版画/代码三种画面语汇、署名与内容提示），未使用其源码或角色剪影。

## 角色美术（ZipZipPipe）—— 不随代码的 MIT 许可

- 作者：**ZipZipPipe**（Pixiv https://www.pixiv.net/users/18604994 ，Bilibili https://space.bilibili.com/4168597 ）。
- 来源作品：Pixiv《AI娘化》https://www.pixiv.net/artworks/148186519 （2026-08-08 发布，17 页）。本仓库使用的原图：
  - GPT / ChatGPT（p03）：`assets/zipzip/gpt-zipzippipe.jpg`，来源归档 `shuaizenge/ai-girls` 的 `characters/gpt/adult/zipzippipe-pixiv-148186519-p03.jpg`；
  - Claude（p02）：`assets/zipzip/claude-zipzippipe.jpg`，来源 `shuaizenge/ai-girls` 的 `characters/claude/adult/zipzippipe-pixiv-148186519-p02.jpg`；
  - Gemini（p04）：`assets/zipzip/gemini-zipzippipe.jpg`，来源 `shuaizenge/ai-girls` 的 `characters/gemini/adult/zipzippipe-pixiv-148186519-p04.jpg`。
- 作者在原帖的公开说明（2026-12-14 通过 Pixiv 公开接口核实）：“作为保存用，方便所有人取用，需要标注作者，不可商用。”其中 **DeepSeek 娘**基于上善无形的鲸鱼娘、遵循 CC BY-NC-SA 4.0；该 CC 声明不能自动推广到作者其他角色。本仓库对 GPT/Claude/Gemini 三张图按作者说明保留署名、**仅用于非商业**；不把它们改标为 CC0/MIT。若作者后续给出更具体的许可，以作者说明为准。
- 本项目的改动：裁剪、缩放、调色、半调/丝网/点阵化、粒子化、星座化、双色调、合成、角色动作（摆动/翅膀/翻页/悬浮/星轨等）。这些改编画面同样仅用于非商业，保留 ZipZipPipe 署名，并按 CC BY-NC-SA 4.0 的方式共享（注明改动）。
- 上游归档仓库：[shuaizenge/ai-girls](https://github.com/shuaizenge/ai-girls)（素材清单与 NOTICE：`assets/zipzip/UPSTREAM_ai-girls-NOTICE.md`），以及 [Tests4gptplay/ai-gijinka-art-world](https://github.com/Tests4gptplay/ai-gijinka-art-world) 的人物设定与授权整理。
- 角色名称与商标（ChatGPT / GPT、Claude、Gemini、Codex、Claude Code、Antigravity 等）归各自权利人所有，本项目不授予任何商标权。

## 网络实拍/版画图片（assets/web/）

- 茄子、番茄、虎斑猫、全视之眼版画、Bastet 浮雕等来源图来自 Wikimedia Commons，许可以为 **CC0 1.0 / Public Domain / CC BY-SA 3.0**；逐文件的作者、原文件页、许可链接与用途见 [assets/web/SOURCES.md](assets/web/SOURCES.md)。
- 三版成片对它们的裁剪、抠图、半调、双色调、全息等改编：CC0/PD 图片无额外限制（仍保留来源）；**CC BY-SA 3.0** 的两张（`tomato_tomato_je.jpg`、`eggplant_solanum_melongena.jpg`）署名作者并注明改动，改编画面按 **CC BY-SA 4.0** 共享。各版 `CREDITS.md` 记录实际用到的文件。
- 这些图片的许可不扩展到 Mili 的音乐/歌词、ZipZipPipe 的角色美术或各 harness 的商标/界面。

## 音乐与歌词 —— 不在仓库内

- 歌曲：Mili - world.execute(me);。音频与歌词受版权保护，**不在本仓库中**。构建时自备 `input/song.mp3`（见 [input/README.md](input/README.md)）与 `input/lyrics.lrc`；歌词文本只保存在本机 `input/`，仓库只提交不含歌词文本的时间骨架。
- 本项目本地校验的歌曲音频 sha256：`e9a2024ec4bb7e047dfa279152c7fcb99fa4541317a484e2454f10d8d9453443`（320 kbps、44.1 kHz、立体声、211.78 s；由原始镜像去掉开头 0.12449 s 静音/前导后与参考片时间轴对齐（原始镜像 sha256 ff9ec37e2c4066ec26fa47b9e5dc3ef23fdd1a4d42b9d5d36ebc36acbe55cfed））。用户提供的歌曲链接为 https://world.execute.umstudio.top/world-execute-me-compressed.mp3 ；交付制作时该站点从本机不可达，实际使用的是社区仓库 `Galen563/world.execute-me` 中同名 320 kbps 文件（经时长与歌词对齐校验一致）。
- 歌词时间：LRCLIB 条目 36914646（https://lrclib.net/api/get/36914646 ）；逐词时间骨架来自 `MisakaZentai/world-execute-me-dsh-pv` 的 `data/timing`（MIT，无歌词文本），用 `shared/tools/fill_timing.py` 与本机 LRC 合成。
- 成片含原曲：分享请非商业、署名 Mili、标注含 AI 生成内容；不得暗示官方认可。

## 界面致敬

- OpenAI Codex（界面、名称与视觉语言）为参考性致敬；参考 OpenAI 开源仓库 `openai/codex` 及其公开截图。
- Claude Code（界面、名称与视觉语言）为参考性致敬；参考 Anthropic 公开仓库 `anthropics/claude-code` 与公开文档。
- Google Antigravity（界面、名称与视觉语言）为参考性致敬；参考 https://antigravity.google/ 与其公开文档/截图。
- 三版界面全部由代码绘制（PIL），没有使用真实产品截图作为画面素材。

## 字体

- `SpaceMono-Bold.ttf`、`Anton-Regular.ttf`：SIL Open Font License 1.1（许可文本见 `shared/fonts/OFL_*.txt`）。
- `JetBrainsMono.ttf`、`Orbitron.ttf`：SIL Open Font License 1.1，取自 Google Fonts 仓库。
- 系统字体（Noto Sans/Serif CJK、DejaVu、Liberation Mono、Noto Sans Mono）按其各自许可（OFL / Bitstream Vera 等）使用，不随仓库分发。

## 声明

- 非官方同人作品，与 Mili、OpenAI、Anthropic、Google、ZipZipPipe 无关，未获其认可。
- 成片含 AI 生成/编码内容（代码与画面由 AI 编写和渲染，角色美术为 ZipZipPipe 作品并经代码改编）。
- 如需更正署名、来源、许可或移除素材，请指出文件路径与可核实的作品出处。
