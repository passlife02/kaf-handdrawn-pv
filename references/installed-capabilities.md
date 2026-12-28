# 本机已装能力与调用路由

更新时间：2026-12-29。安装位置默认 `C:\Users\36213\.dsh\skills`。  
“原生可用”只表示教程主路径不依赖额外插件；脚本里的字体、素材路径、插件仍需打开 SKILL.md 核对。**不要仅凭本表就向用户保证某插件已安装。**

## 1. 从 LAOHU 仓库装入的 30 个 AE 技能

来源：`MXINGXXX/aftereffects-tutorial-skills`，commit `82b7a0d0242fb637eedf16dd42bdde3e6a4eb614`，许可 **CC BY-NC-SA 4.0**。每项均含 `NOTICE.md` 与 `LICENSE-UPSTREAM.txt`。本地为原样副本，未改上游脚本/正文。上游库共 151 项；全量目录已索引在 `laohu-index.json` / `laohu-index.md`，本表 30 项为手书制作优先子集。

### 1.1 线条、纸感与文字（核心 18）

| skill | 用在《不可解》/《花女》的哪里 | 依赖与注意点 |
|---|---|---|
| `ae-watercolor-line-bg` | 副歌的慢速水彩纸/干刷竖条；不可解墨海、花女花圃 | 原生 AE；有 JSX。不要用它铺满全片，只做背景且比主表演慢 |
| `ae-watercolor-ink-flow` | 彩墨沿路径/粒子轨迹生长 | **可选 Trapcode Particular**；有 JSX。无 Particular 时只用其“静态多层切片/位置关键帧”思路或跳过 |
| `ae-ink-displace-type` | 红线/墨刷扫过关键词，留下清晰字 | 原片用 Trapcode 3D Stroke + Deep Glow；附纯 AE 原生蒙版切片 JSX，可走原生 |
| `ae-silhouette-type-morph` | 剪影/线结/花瓣轮廓变一个字，字腔打开 | 原生 AE 蒙版路径插值，有 JSX；顶点需拆部件配对，试跑短段 |
| `ae-per-character-drift` | 竖排诗句逐字从镜前落到纸面 | 原生 AE 文字动画器+3D 相机，有 JSX；仅用于关键词，整句别飞 |
| `ae-bw-impact-flash` | 副歌 II 唯一一次黑白冲击 3–4 帧 | 原生 Tint/Threshold/Displace，有 JSX；绝不可连续多个镜头用 |
| `ae-cartoon-card-character` | 纸张/立绘的抽帧轻微剪纸边，花女的袖口/花束 | 原生 Simple Choker/Extract/Roughen Edges；有 JSX。只做局部，背景和字不要抖 |
| `ae-cartoon-transition` | 多条纸片/花瓣开合匹配转场 | 原生 Card Wipe，有 JSX；默认高饱和，使用前必须改回两条路线各自色板 |
| `ae-glass-slice-effect` | 单一玻璃/瓶口/反光竖条折射 | 原生，有 JSX；全片最多一处、低面积 |
| `ae-local-type-shatter` | 局部笔画缺角，关键词轻碎 | 原生 Shatter，有 JSX；只碎关键词局部，保留其余可读 |
| `ae-text-flip-anim` | 卡片翻面出现关键词/书信抬头 | 原生 Card Wipe 等，有 JSX；故障描边可关掉或调微弱，勿当通用故障字 |
| `ae-flip-title-v3` | 纸质 7×4 卡片翻出标题 | 教程原生；可选 Element 3D。有 JSX。仅在片中出现一次，不要整句使用 |
| `ae-flying-page-type` | 信纸/书页上的字飞起，字影留在纸背 | 原生逐字 3D + 范围选择器，有 JSX；可与花女书信段结合 |
| `ae-stylized-audio-spectrum` | 音频驱动的克制环形/竖条节奏图形 | 原生 JSX 可用；原片有 3D Stroke/Red Giant/Trapcode 可选效果。不要默认全屏频谱炫技 |
| `ae-spectrum-type-matte` | 音频切断字横条，给节奏做小范围强调 | 原生，有 JSX；适合副歌一次字效，不要与巨字+冲击叠满 |
| `ae-spectrum-sidewalls` | 可选的双侧透视节奏墙（不优先） | 原生，有 JSX；在《不可解》《花女》中容易变成游戏剪辑，默认不用 |
| `ae-voronoi-split` | 副歌 II 局部纸片/字块散开 | 原生 JSX（原片 Voronoi Shatter 可选）；只切纸片/笔画，保留人或关键词完整 |
| `ae-portrait-carousel-cut` | 多张一致立绘时的环绕/前后关系 | 原生经典 3D，有 JSX；只有立绘数量足够且同画风才用。不可解/花女默认不用四立绘环绕 |

### 1.2 补装 12 项（仍以 I.1 为主，不优先）

| skill | 潜在用途与限制 |
|---|---|
| `ae-anime-fire` | 赛璐璐火焰，可选 Deep Glow；《不可解》不是战斗片，除非把“红墨/情绪”限定为极短隐喻，否则不用 |
| `ae-cartoon-fire-transition` | 金橙毛边圆揭开下一镜；可借“纸张被暖光烧开”的扩张形状，但颜色太暖太烈，花女/不可解都只可改色小面积用 |
| `ae-cartoon-rope-text` | 绳子吊字；依赖 PhysicDesk/可选 Newton，无原生 JSX。可用其原生表达式思路，不保证扩展在本机存在 |
| `ae-prismatic-rays` | 彩色射线/背光；原片用 Trapcode Shine，附原生几何 JSX。两首手书都不要默认用；仅可作为《不可解》不可解墨海后的极短高能刺点，优先不用 |
| `ae-radio-wave-expand` | 同心冲击环/无线电波；原生 JSX 可用；花女不要用，不可解最多一个音效可视化瞬间 |
| `ae-split-glare-title` | 半截字/蓝紫炫光标题；原生 Saber，有 JSX。只取“局部填充/扫光”技法，蓝紫赛博效果与两首路线冲突 |
| `ae-random-type-land` | 字符乱码归位/随机掉落；原生文字动画器，有 JSX。可用于《不可解》预副歌一小段“无法被解释的字”，别整屏乱码 |
| `ae-watery-anime-eyes` | 夸张泪眼；主要依赖 Stardust/E3D，另有原生替代段。两首均不优先，温柔/疼痛不靠瀑布泪 |
| `ae-book-open-effect` | 原生 3D 图书翻开/书脊错帧翻页，无 JSX；可用于《花女》信纸/旧书架/标本册开场或结尾 |
| `ae-card-atlas-flip` | 原生双面卡阵翻转，有 JSX；可把回忆做成几张小照片，但不要变卡牌广告 |
| `ae-film-strip-orbit` | 原生 CC Cylinder 胶卷环绕，有 JSX；偏回忆胶片，少用且不遮角色 |
| `ae-helix-type-orbit` | 原生螺旋上升文字环绕人物，有 JSX；仅当两路线需要一行环绕而不会变科幻海报时考虑，默认不用 |

**调用前**：打开该技能的 `SKILL.md`（不是只看本表）检查参数、示例素材、是否需要插件；不存在的插件用原生 JSX 或跳过，不编造安装状态。

## 2. 其他 GitHub 来源

| 来源 | 本地安装/状态 | 许可 | 如何用 |
|---|---|---|---|
| HiAPI：`hiapi-hand-painted-animation` | 已装到 `~/.dsh/skills/hiapi-hand-painted-animation`（34 文件） | MIT | 水彩笔触、逐帧墨线抖动、纸纹、平涂2D、节拍动作、角色表演。核心是本地 Python/p5.brush 风格管线和 `references/`；可选作曲/作词/唱曲脚本需要 HiAPI 收费服务，**未授权使用，不要自动调用**。调用前加载 `skill` 同名技能并读 references |
| Scenario：`scenario-after-effects-animation` | 已装，整目录 | MIT | 关键帧、滑入/弹出、过冲、重叠、跟随、缓动图、运动模糊、口型/眨眼时间。作为 AE 动画的**参考规范**，不假设 Scenario MCP 或 lead expert 存在 |
| Scenario：`scenario-after-effects-character-rigging` | 已装，整目录 | MIT | 2D 分层角色、锚点、父子、IK、走路循环、脚滚、挥手、口型、眨眼、一拍二。可作为剪纸绑定参考；本机无 Duik/额外插件保证 |

未安装但看过的参考：`scenario-labs/skills`（更大集合，MIT，需 Scenario MCP，故不整仓强装）；`BintzGavin/helios`（确定性代码视频渲染，参考其“每帧由 t 驱动、避免不可回溯动画”原则）。它们不代表已在本机可用，生成时不要虚构工具名。

## 3. 本地自研能力

| 名称 | 作用 |
|---|---|
| `kaf-handdrawn-pv`（本技能） | 总控路由、两份美术圣经、手绘动画工艺、AE 保活规则、pvkit 工具 |
| `tools/pvkit.py beatgrid` | 根据实测 BPM/offset 生成节拍、小节、时间码、帧号（CSV/JSON） |
| `tools/pvkit.py lrc2csv` | 解析 LRC 并标注逐句可见字符与阅读时间是否过紧 |
| `tools/pvkit.py validate` | 分镜 JSON/CSV 校验：覆盖率、重叠/空白、读字速度、长镜头、主动作字段 |
| `tools/pvkit.py sheet` | 生成 16:9 分镜联系表；无图自动用标明 PLACEHOLDER 的占位卡，不冒充成片 |
| `tools/pvkit.py ae-lint` | 扫描 JSX 中 `app.quit()`、杀 AfterFX 等自动关闭违规 |
| `tools/index_laohu_skills.py` | 从克隆的 LAOHU 技能库生成 151 项索引并标出已装/推荐项 |

## 4. v2 参考研究后的优先级（2026-12-29）

六支参考的研究与“怎么用”的完整表见 [reference-fusion.md](reference-fusion.md)。下表的“可用”是**库里已经安装且正文可读**，不是“每个都应进正片”。曾用“全片不用”来防猎奇，v2 改成“明确用途、明确配额、明确替代”，避免为了克制而放弃工具。

| 用途 | 优先技能 | 配额 / 边界 |
|---|---|---|
| 两条路线都常用 | 原生文字层 / 形状 / 蒙版 / 分形杂色；`scenario-after-effects-animation` 参考 | 主字形变、纸纹、线花、明信片，不用每句都加插件感效果 |
| 不可解 纸墨字 | `ae-ink-displace-type` 原生 JSX；`ae-random-type-land`；`ae-local-type-shatter`；`ae-silhouette-type-morph` | 每项全片最多1次；分别给“笔刷扫出/试卷字落定/撕裂字/轮廓变量”，不能连续三镜全用 |
| 不可解 高能瞬间 | `ae-bw-impact-flash`；必要时 `ae-voronoi-split` 局部纸片 | `ae-bw-impact-flash` 1次且≤2帧；Voronoi只碎片/不碎人，不做整屏惯性故障 |
| 不可解 间奏/字落 | `ae-per-character-drift`；`ae-watercolor-line-bg` | 纸页间奏少量字；水彩流最多1–2处，只铺因间奏所需的章，不做全片底 |
| 花女 书信/标本/回忆 | `ae-book-open-effect`；`ae-flying-page-type`；`ae-flip-title-v3`；`ae-card-atlas-flip`；`ae-film-strip-orbit` | 只在信被翻、明信片翻面、标本卡/相片出现时用；不做满屏卡阵/胶卷环绕 |
| 花女 轻手绘层 | `ae-cartoon-card-character`；`ae-text-flip-anim`（关闭/减弱RGB拖尾）；`ae-cartoon-transition` 改色 | 只给发梢/页角/花瓣/围巾细边；转场颜色改亚麻白、褪玫瑰、苔绿，不沿用默认高饱和 |
| 花女 不常用 | `ae-watercolor-line-bg`；`ae-cartoon-rope-text`；`ae-watercolor-ink-flow` | 水彩流最多1–2个间奏；绳子吊字需要 PhysicDesk，未证实已装；彩墨流需 Particular/自写静态切片，不能默认可用 |
| 暂不进正片（非永久禁用） | `ae-prismatic-rays`、`ae-anime-fire`、`ae-cartoon-fire-transition`、`ae-watery-anime-eyes`、`ae-split-glare-title`、`ae-helix-type-orbit`、`ae-spectrum-*`、`ae-stylized-audio-spectrum`、`ae-radio-wave-expand` | 不是“没装”；原因是与当前两首的纸本/花事叙事不合，容易把歌词盖成科幻/游戏买量/瀑布泪。若另开实验方案，用户明确同意后可试，不偷渡进这两首正片 |

**读法提醒**：本表按 `SKILL.md` 描述概括。每个技能的精确说明里还有插件条件；调用前仍须加载该技能正文。`ae-experimental-pv` 已装，用于分镜/字效大原则；但它的视觉建议要过本库 `reference-fusion.md` 的审美筛选，不能反过来覆盖 v2 的章节色与一镜一主形。

## 5. 明确不要做

- 把音频频谱、卡牌翻转、螺旋文字、3D 火焰、棱镜射线当主风格；它们是“备选/不常用”，不是默认路线。
- 在用户只要求规划/搭能力库时调用 HiAPI 付费生成、图像生成、云模型或对外发布。
- 把 LAOHU 的 CC BY-NC-SA 内容再分发为闭源/商用素材包；本技能只引用其名称、路由与许可说明，未复制教程正文、示例视频或图片。
