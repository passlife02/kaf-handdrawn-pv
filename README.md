# kaf-handdrawn-pv · 花譜《花女》《不可解》同人 PV 创作能力库

面向花譜《花女》《不可解》的原创同人手书 / 文字 PV / MAD 创作能力库：两套独立的美术路线、参考拆解与融合规范、逐镜导演稿与色彩气候板、可运行的节拍/分镜工具，以及带来源的本地能力路由。

> 本仓库只包含**创作方法、工具、少量导演板与截图**。成片视频及其逐帧渲染工程、插画源文件、音频母带、参考视频下载均不在此库；成片仅在独立视频仓库发布：<https://github.com/passlife02/kaf-haname-handdrawn-pv>。
>
> 本库不包含参考 MV 的画面、音频或完整原歌词。原曲、原歌词和原音源权利归花譜、カンザキイオリ及原权利人所有。这是非官方同人研究，与官方无关联或背书。

---
## 创作能力库（v2，研究与工具）

给花譜《不可解》《花女》做**原创同人手书 / 文字 PV / MAD**的本地创作能力库：两套独立的高能动性美术路线、六支参考的拆解与融合规范、逐镜导演稿与色彩气候板、可运行的节拍/分镜工具，以及本机 33 项带来源的能力路由。

> v2 的核心修正：**克制≠小字细线微推，高级≠每句加特效。** 把主形做大、让色彩按章节执政、让短切与3–7秒呼吸对照；一个镜头只推一个主形，并让它发生一次有意义的变形。

> 以下导演板是成片前的色气候/文字占位研究稿，最终成片的原创插画与 104 镜头完整时间线属于视频工程，未随本纯能力库分发。本库只提供研究方法、规范与工具，不包含参考 MV 的画面、音频或完整原歌词。

## 先看：v2 全曲导演板（色气候占位）

![《不可解》v2「纸页审判」全曲色彩导演板](docs/fukakai-v2-board.jpg)

![《花女》v2「把干花夹进明天」全曲色彩导演板](docs/haname-v2-board.jpg)

- `examples/fukakai-v2-director-cut.json`：**127 镜 / 280.218s**；短切 50（≤1.9s）、无歌词呼吸 24 镜共 72.858s；平均 2.206s、中位 2.080s、范围 1.070–7.240s；最大读字 4.667 字符/秒。12 幕色彩/叙事段落。
- `examples/haname-v2-director-cut.json`：**95 镜 / 306.603s**；短切 1、无歌词呼吸 13 镜共 39.783s；平均 3.227s、中位 3.260s、范围 1.800–4.440s；最大读字 2.692 字符/秒。13 幕色彩/天气段落。
- 校验报告见 [fukakai-v2-validation.json](docs/fukakai-v2-validation.json) / [haname-v2-validation.json](docs/haname-v2-validation.json)。两份均 `ok=true`、`errors=[]`、`warnings=[]`。
- 旧的 12 秒六格字段示例仍在 `examples/fukakai-plan.json`、`examples/haname-plan.json`，对应小样板 `docs/fukakai-board.jpg`、`docs/haname-board.jpg`；它们只用于演示字段与基础校验，不再代表 v2 的视觉密度与节奏。

## v2 新方向：从六支参考里各取什么

完整拆解、时长/节拍观察、来源与边界见 [references/reference-fusion.md](references/reference-fusion.md)。一句话版：

- **《不可解》→「纸页审判」**：吸收纸感字排（av44395398953）的留白、巨大主字、暖纸/藕粉/冷白/墨蓝章节；吸收暗底霓虹线花（av42852617145）的霓虹线花生长、整页试卷红笔段与长时间静默；吸收红黑切片（av1173101734）只读一个词的高对比快切；去掉其后半可能滑向猎奇的连续拼贴，不照抄任何具体画面。
- **《花女》→「把干花夹进明天」**：以黑白手书（av34043659680）的“买花—递花—被拒—倒挂干花—夹进书页—回望”物象链为主骨架；吸收灰调翻唱（av32491307455）的低饱和纸感；把官方《そして花になる》的章节换色与四季花事改成**亚麻白序章→青瓷灰绿→雾蓝冷白→灰绿纸白→褪粉/赭褐/冷灰蓝→花店绿/玻璃青→杏灰暖纸→鼠尾草/奶油暖木→赭褐旧纸/旧铜→纸白/深苔绿→四季樱粉/鼠尾草/赭金/霜白→墨绿夜雨→暖纸尾声**。那首是另一首歌，只取方法，不把偶像/科幻拼贴套进《花女》。
- 两首各用一个母题长大：**不可解** 线头→红线团→绕成花→绷紧/放松→干墨花印；**花女** 同一束花 鲜切→拒收→倒挂→压花→标本→新芽。不是每镜换一个新奇观。

## v2 的核心规则

1. **一页一主形**：每镜先选唯一主角（巨字/手/花/信/线花），主形可占画高 28–50%；允许两个次形，其余留白。主形要有形变或可见事件，不能整片只换字。
2. **色彩按章节执政**：`shots.json` 在 `color_script` 声明每章纸/场色、主色、强调色与允许满版的镜号。允许一整段深红或深墨，前后用纸白、冷白、素纸强制降温；一镜一色板不是“每镜平均彩虹”。
3. **三尺度节奏**：短句切约1.1–1.9s、呼吸镜约2.1–3.0s、留白镜约3.1–7.3s；连续5镜不要全落同一档。无歌词长镜必须写 `intent` 与内部微事件，不能当静帧拖时长。
4. **文字承担表演**：主句/主字、第二层旁注/竖排、第三层档案编号，最多三档。主字可局部出框，但安全区内必须读得出；不整片轮廓字、不整片 RGB 故障。
5. **手绘表演而非贴纸**：原画主体约12帧/秒；发梢/袖口/围巾滞后1–2帧，局部墨线 boil ±0.8–2px每2–3帧换一次；固定纸纹与背景锁住。角色造型跨镜固定，不用随机换脸。
6. **AE 脚本保活**：禁止 `app.quit()`/`app.exitAfterLaunch()`/`app.exit()` 或杀 AfterFX；运行前 `pvkit.py ae-lint`，保存并正常返回。构建成功不等于画面通过，必须抽帧验收。

完整规则、两条路线、G1–G7 阶段门、常见误用修复在 [SKILL.md](SKILL.md)。《花女》12段色彩/天气、亚麻白开场原则、花事四时与四季花之约见 [haname-art-bible.md](references/haname-art-bible.md)；《不可解》的纸页章节、主字尺度与高能冲击见 [fukakai-art-bible.md](references/fukakai-art-bible.md)；分镜/手绘/AE 细节见 [animation-craft.md](references/animation-craft.md)。

## 快速开始

要求 Python 3.10+；仅 `sheet` 需要 Pillow。核心命令：

```bash
# 0. 先读 SKILL.md → 对应 art bible → reference-fusion.md → animation-craft.md → installed-capabilities.md

# 1. 实测音频 BPM / offset 后生成节拍与帧号（下列 BPM 仅为已做自动估算的参考，不是最终帧锁）
python tools/pvkit.py beatgrid --duration 280.218 --bpm 136 --offset 0.58 --fps 24 --subdivision 2 --out beats-fukakai.csv
python tools/pvkit.py beatgrid --duration 306.603 --bpm 99.38 --offset 3.55 --fps 24 --subdivision 2 --out beats-haname.csv

# 2. LRC 转时间表；--max-cps 默认7是上限，舒适约3.5–5.5
python tools/pvkit.py lrc2csv --input lyrics.lrc --out lyrics.csv --max-cps 7

# 3. 校验全曲导演稿并重建占位导演板
python tools/pvkit.py validate --plan examples/fukakai-v2-director-cut.json --duration 280.218 --report docs/fukakai-v2-validation.json
python tools/pvkit.py validate --plan examples/haname-v2-director-cut.json --duration 306.603 --report docs/haname-v2-validation.json
python tools/pvkit.py sheet --plan examples/fukakai-v2-director-cut.json --out docs/fukakai-v2-board.jpg --cols 6 --card-w 280
python tools/pvkit.py sheet --plan examples/haname-v2-director-cut.json --out docs/haname-v2-board.jpg --cols 6 --card-w 280

# 4. 自己的 AE 脚本运行前检查（有退出/杀进程风险则失败）
python tools/pvkit.py ae-lint path/to/script.jsx

# 5. 单测
python -m unittest discover -s tests -v
```

说明：`beatgrid` 的 BPM/offset 数值来自 `research/audio_metrics.json` 的自动估算（见下文局限）；不要把它当逐帧歌词对齐。全曲导演稿的时间先按实测整曲时长与节拍骨架排，进入正式制作后用合法音源/LRC重新逐句锁点。

## 目录

```text
SKILL.md                              总控：v2授权边界、两路线、三规则、G1–G7、AE保活、风险修复
references/
  reference-fusion.md                 六支参考拆解、音源核对、8条新看法、两首融合决策、来源边界
  fukakai-art-bible.md               《不可解》v2命题、章节色、主形尺度、母题变形、AE路线、禁则
  haname-art-bible.md                《花女》v2 12段色天气、四时花事、物象链、轻手绘语法、AE路线
  animation-craft.md                 曝光表、一拍二、线抖、三尺度节奏、色彩章节、AE保活与验收
  installed-capabilities.md          已装能力v2路由：常用/配额/不常用/暂不进正片/插件限制
  laohu-index.md / .json             LAOHU 151项公开索引（可搜索）
examples/
  *-v2-director-cut.json             127镜/95镜全曲导演稿（色彩、主形、文字层、事件、动作、停顿、转场）
  *-plan.json / *-report.json        12秒字段示例及基础校验报告
  *-v2-director-cut.json 的校验详情 见 docs/*-v2-validation.json
tools/
  pvkit.py                           beatgrid / lrc2csv / validate / sheet / ae-lint（0.2.0）
  author_fukakai_v2.py               可复现《不可解》导演稿的生成器
  author_haname_v2.py                可复现《花女》导演稿的生成器
  index_laohu_skills.py              LAOHU索引生成器
  build_manifest.py                  从NOTICE生成安装清单
research/audio_metrics.json           六支参考的ffprobe/librosa数值统计（不含媒体）
docs/*-v2-board.jpg                  全曲色气候导演板占位（1814px宽图）
docs/*-v2-validation.json            全曲校验报告
docs/*-board.jpg / *-validation.json 旧12秒基础示例板/报告
install_manifest.json                本机33项带provenance的第三方已装技能清单
tests/test_pvkit.py                   20项标准库unittest
INSTALL.md / LICENSE                  复现安装与本库许可
```

## 参考音源核对：知道自己在用什么

`research/audio_metrics.json` 来自对用户提供的六个本地参考做技术测量，不含音频或画面。关键发现：

| 参考 | 时长 | 自动估算 | 说明 |
|---|---:|---:|---|
| av44395398953《不可解》纸感字排 | 280.218s | ≈136 BPM / offset≈0.58s | 与官方原曲时长一致；研究中作为《不可解》主要节奏参考 |
| av42852617145《不可解》暗底线花 | 280.218s | ≈136 BPM / offset≈0.58s | 与443的色度包络中位相似度1.0000（均值0.9983），同曲/同段；用于互证节奏与暗底色章节 |
| av1173101734《不可解》红黑切片 | 87.168s | ≈136 BPM / offset≈0.67s | **只是约87秒前半切片，不是全曲**；用于快切、黑红白高对比研究 |
| av32491307455《不可解》灰调翻唱 | 276.317s | ≈136 BPM | **翻唱版本，不是官方音源**；只借低饱和与固定人物排版 |
| av34043659680《花女》黑白手书 | 306.603s | ≈99.38 BPM / offset≈3.55s | 与官方《花女》音源时长一致；用于物象链与手绘节奏；BPM受静音前奏影响，正式制作重测 |
| av139748205《そして花になる》 | 271.147s | ≈92.29 BPM | **不同歌曲的官方MV**；只借多材质层级与章节换色方法 |

自动 BPM/首拍、色度相似度都是**描述性声学估算**，不是版权归属或逐帧锁点依据；尤其《花女》的长前奏使首拍估计偏差。正式制作使用用户确认授权的音源，并重新做拍点/歌词时间校对。参考画面、音频、整段字幕未并入仓库，详见 `reference-fusion.md`。

## 已装能力与来源

完整调用路由见 [references/installed-capabilities.md](references/installed-capabilities.md)，机器可读清单见 [install_manifest.json](install_manifest.json)。

| 来源 | 数量 | 许可 | 状态 / 限制 |
|---|---:|---|---|
| [MXINGXXX/aftereffects-tutorial-skills](https://github.com/MXINGXXX/aftereffects-tutorial-skills) | 30（上游共151） | CC BY-NC-SA 4.0 | 装到 `~/.dsh/skills`，副本带上游 `NOTICE.md` 与 `LICENSE-UPSTREAM.txt`。**非商用、署名、相同方式共享**；不要把教程库当商用素材包再分发 |
| [HiAPIAI/hiapi-hand-painted-animation-skill](https://github.com/HiAPIAI/hiapi-hand-painted-animation-skill) | 1 | MIT | 水彩/墨线抖动/纸纹/节拍手绘动作可参考；可选 HiAPI 作曲/作词/演唱是付费API，**没有调用、没有配置密钥**；只取本地手绘方法与离线规范。原 SKILL.md 的 description 中 `optional:` 未加引号导致 YAML 失败，本地只给该字段加双引号并加 `license: MIT`，NOTICE记录 |
| [scenario-labs/skills](https://github.com/scenario-labs/skills) | 2（参考） | MIT | `scenario-after-effects-animation`、`scenario-after-effects-character-rigging`。只作关键帧/角色绑定方法参考；本机无 Scenario MCP，不假设可用 |

从 LAOHU 选入的 30 项包括：AE 文字/纸张/墨流、翻书/翻页字/翻牌、纸雕白边、手绘线抖、彩墨、谱系字效、冲击帧等。v2 不再把“可选项”一刀切禁掉，而是分：常用主路线、全片配额1次的纸墨字/冲击、花女书信与轻手绘局部工具、不常用（需特定情节与用户确认）、暂不进这两首正片（非永久禁用）。`ae-watery-anime-eyes`、`ae-cartoon-rope-text` 等依赖未证实插件，路由表标注，不盲用。未复制任何上游教程正文/示例图片到本项目产物。

## 验证（2026-12-29）

- `validate` 全曲稿：两份均 PASS、0 errors、0 warnings。数字见上。
- `unittest`：**20 tests, OK**（含新增“≤1.9s 短切计入 fast band”的边界测试）；`sheet`、`beatgrid`、`lrc2csv`、AE lint 旧问题测试保留。
- 导演稿/占位板均为本地程序生成，不含AI生图、不含参考片素材。生成器在 `tools/author_*_v2.py`，版式图由 `pvkit.py sheet` 渲染。
- 研究阶段为看参考与音频分析临时下载过分析依赖到 `research/_pylibs`、模型到 `research/_models` 等，已在发布前清理；交付物仅有数值 `audio_metrics.json`，无第三方媒体文件。
- 本轮未在 After Effects 中构建或渲染这两支新PV，也未进行成片人工验收；所以不声称已有成片。技能可用性来自本地文件与目录校验；付费/外部MCP未调用。

## 当前阶段与下一步

- **已完成**：六支参考的观看拆解与音频核对；v2 两套 art bible、`reference-fusion.md`、`animation-craft.md`、`installed-capabilities.md`；`SKILL.md` v2；127/95镜全曲导演稿、色气候导演板与校验；pvkit 0.2.0（短切阈值）与20项测试；安装清单与本地安装副本同步。
- **下一阶段（需用户明确进入制作）**：确认先做哪一首/是否用官方授权音源 → 逐句校订LRC与拍点 → 选取/原创画面资产与手绘设定 → 用导演稿做 animatic → 按候选镜头加载具体 AE 技能合成 → 抽帧验收 → 用户明确授权后才发布。当前没有“已产出MV”。
- **不要自动做**：不要因“研究完成”就生图/生视频/调用HiAPI付费；不要向 GitHub 推送或发布成片，除非用户明确授权。

## 许可与边界

- 本库自有规范、导演稿、生成器与工具采用 MIT；第三方已装技能各自保留原许可，不被本库替代。
- 花譜《不可解》词曲编：カンザキイオリ；《花女》词曲编：カンザキイオリ。研究引用仅用短句并署名；官方歌词来源为 piapro.jp，参考视频归原作者，未将原曲、原画、官方歌词全文或参考画面打包。
- 《そして花になる》是另一首官方曲目，官方映像制作：佐伯雄一郎；本项目只借方法，不将其素材/角色/歌曲混入《不可解》《花女》。
