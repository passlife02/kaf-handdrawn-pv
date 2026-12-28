# 手书制作工艺：从分镜到 After Effects 的保活执行

这份文档解决三件事：**怎样不把动态分镜做成 PPT、怎样让手绘真的在动、怎样让 After Effects 跑完脚本后还开着。**

> v2 新增：不再把“克制”等同于“小字＋细线＋全程微推”。先读 `references/reference-fusion.md`；下面的节奏与调色规则同时适用于《不可解》《花女》的 127/95 镜导演稿。核心变化是：**一页只推一个主形，允许大字与满版色，用留白、尺度与温度对比控制，而不是每个镜头加特效。**

## 1. 不可跳过的阶段门

| 阶段 | 产出 | 通过条件 | 默认是否继续 |
|---|---|---|---|
| G0 授权 | 一句话范围、是否付费/发布 | 用户明确要制作；否则只做规范/分镜建议 | 没有明确制作指令就停在文档 |
| G1 听觉图 | 音频、BPM/offset、段落表、LRC 可读性 CSV | 每句有真实时间；不猜 BPM | 通过后继续 |
| G2 美术命题 | 两条路线选一条、3 个关键词、配色、母题、字体 | 能用三句话讲清“这片子为什么不是别的歌” | 默认停下来给用户看 |
| G3 分镜计划 | `shots.json` + 节奏校验报告 + 导演稿板 | `pvkit validate` 通过，镜头无死气，有短切/呼吸/留白的分布 | 默认停下来给用户看 |
| G4 动态分镜 animatic | 粗轮廓/占位卡 + 真实音频的临时视频 | 静音看能懂、开声看口型/停顿不打架 | 用户确认再投入原画 |
| G5 原画/中割 | 角色设定、曝光表、逐帧层 | 关键姿势成立；中割不抖；层命名稳定 | 可分镜段验收 |
| G6 AE 合成 | 分层合成工程、预览 | 无自动退出、无丢素材、能重开 | 渲染前 QC |
| G7 渲染与验收 | 成片、响度/时长技术报告 | 帧数/音轨/亮度/黑帧/闪帧达标 | 只有用户明确要求才发布 |

用户如果明确说“直接做完/不用每一步问”，G2/G3 的检查仍要落盘，但可以用默认选择连续推进；**不能把“默认推进”理解成可以跳过测试或擅自发布。**

## 2. 先听：可从音频里量的东西

`pvkit.py beatgrid` 生成 CSV，含 tick、beat_index、bar、beat_in_bar、timecode、frame、role、strength。offset 可负；subdivision=2/4 可把弱拍标出来，但**强弱只是参考**，不是自动配乐。

```bash
python tools/pvkit.py beatgrid --duration 302 --bpm <实测值> --offset <第一拍秒> --fps 24 --subdivision 2 --out beats.csv
python tools/pvkit.py lrc2csv --input lyrics.lrc --out lyrics.csv --max-cps 7
```

- BPM 的获取：看 DAW/节拍器/原曲工程；或由用户提供。工具**不会**从音频自动猜 BPM，避免给出错误精确感。
- LRC 的 `[mm:ss.xx]` 时间只代表打轴，未必等于人声真正进字；需对照波形微调 1–3 帧。
- `lrc2csv` 的 `TIGHT` 是提醒：这句可读字符 / 到下一句的时间 > 阈值。可拆句、延后出字或换镜，不要只把字号变小。

## 3. 分镜计划字段

每个镜头是 JSON 数组的一个对象（也支持 CSV）。推荐存 `story/shots.json`：

```json
{
  "id": "F03",
  "act": "B · 缠绕",
  "start_s": 3.5,
  "end_s": 5.5,
  "lyric": "一句歌词（可为空：纯动作/呼吸拍）",
  "picture": "这一格看见什么：主体、构图、留白、光线、材质",
  "event": "这一格发生什么变化：线收紧/花落下/手停住，不能为空",
  "motion": "哪一层怎么动、幅度、帧率：例如指尖 3 帧起势、发丝 12fps 线抖",
  "transition": "怎么离开这一格、下一格如何接住",
  "intent": "可选：hold/breath/ambient，仅用于允许超过默认 12 秒的刻意长镜头",
  "image": "可选：相对 assets 的静帧路径",
  "palette": ["#10131f", "#b5363f"]
}
```

`event` 与 `motion` 都必须写具体动作，不能写“氛围感”“缓缓推进”就算完。`picture` 写构图，不写空泛形容词（“高级、震撼”不是画面）。

```bash
python tools/pvkit.py validate --plan story/shots.json --duration 302 --report story/qa.json
python tools/pvkit.py sheet --plan story/shots.json --assets story/assets --out story/board.jpg --cols 3
```

`validate` 检查：

- 必填字段/ID 唯一/开始结束可解析且为正；
- 从 0 开始连续覆盖，无意外重叠或间隙（`--allow-gaps` 可把间隙降为 warning）；
- 有歌词的镜头按可见字符计时，超过 `--max-cps`（默认 7）即失败；
- 镜头超过 `--max-shot-s`（默认 12）即失败，除非明确标记 `intent: hold|breath|ambient`；后者只 warning；
- 给了 `--duration` 时检查片尾是否留了未说明的尾巴。
- 输出节奏摘要：平均/中位镜头时长、≤1.0s 短镜数量、≥0.6s 无歌词呼吸镜数量、最长无歌词时长。`validate` 是安全线，不是艺术评分；节奏是否好看要对照下面的三尺度规则。

### 3.1 v2 节奏硬规则：短切、呼吸、留白同时存在

- **短句切**：约 1.1–1.9s，用于排比句、副歌连续显影；每镜必须绑定一个可见落点（字落、线抽、花放、纸裂、墨开）。
- **呼吸镜**：约 2.1–3.0s，是叙事默认速度；内部有“起—停—收”，不能只写缓推。
- **留白镜**：约 3.1–7.3s，必须写清凝滞理由与至少一个微事件，或在框定时间内完全静止。普通镜头 >12s 自动失败；标记 `intent` 的留白镜会放行但仍应人工审。
- 同一段连续 5 镜不得全是同一长度区间；不要所有镜头都压到 1.5s，也不要整首慢慢推。用 `pvkit validate` 摘要检查 `median_shot_s / short_shot_count / breath_count / longest_no_lyric_s`。
- 快切不是抖动滤镜：一镜一落点；情绪高点后才给真正空镜；每段末尾若堆大字，下一段开场先给纸面、物或手。

### 3.2 v2 颜色与字级规则

- **色彩按章节执政**：在 plan 顶层 `color_script` 写明每段纸/场色、主色、强色、允许满版的镜号与呼吸镜号。底/纸约55–65%，主色15–25%，冷色或高亮做对照；重要对照不是平均分配。红/玫只在需要的段满版，不必被8%上限绑住，也不能全片一直满。
- **一页一主形**：主字可以占画面高度的28–42%，主形周围留空；标题/档案小字在18–28px，副句/字幕在70–110px（1080p）。同一屏至多三档字号。
- **主字动作模板**：轮廓先显影→墨/色填实→停住12–18帧；或旧主字退为背景淡纹，新白字出现在前。不每句换弹跳、旋转、碎裂三件套。
- **禁通用故障**：模糊重影/RGB通道分离/全屏闪白/无意义粒子不作为默认表现。若剧本需要一个冲击，限定在一个明确句、一个2帧以内的闪白或一个局部裂口，并把理由写进 `intent`/`motion`。

`sheet` 用 Pillow 排 16:9 联系表；没有画稿时以配色渐变卡占位并标注 **ART PLACEHOLDER**，不会假装是完成图。适合做阶段门沟通。

## 4. 动态分镜（animatic）自检

在真正画原画前，用 15–30 分钟做一次“丑分镜”：色块小人、箭头、占位字、真实音频，直接按实际时长播放。问四个问题：

1. **静音测试**：遮住歌词，动作与情绪仍能看懂吗？
2. **读字测试**：一句刚读完就要切了吗？中文/日文是否互相打架？
3. **冗余测试**：删掉这个镜头，故事有没有损失？没有就和相邻镜合并。
4. **重心测试**：这一段的能量是否与歌曲段落匹配？每段可以有自己的强拍，但连续 30 秒不能一直满格；如果每句都最大，先减密度再看。
5. **色彩测试**：相邻两段是否至少有一个颜色/明暗/材质维度显著换挡？如果整片都是同一组纸白与细线，回 v2 的 color script 加对照；如果每镜都换色，删到每章一大色。

口型/字幕只是节奏的一部分，不要让每一帧都成为“高潮”。

## 5. 手绘层规范（24fps 下的有限动画）

### 时间单位

- 24 fps 是交付常用帧率。原画/中割可以“一拍二”（12 drawings/s，每张停 2 帧）或“一拍三”（8 drawings/s，每张停 3 帧）；只给快速冲击留一拍一。
- 线抖（line boil）频率：每 2 帧或 3 帧换一张，幅度约 **0.8–2 px**（以 1080p 计），可变宽度轻微起伏。不要全画面逐帧白噪抖动。
- 预判 → 动作 → 过冲 → 回稳：最小的手势也要这四拍。例：指尖下压前先抬起 1 张，压下后超 1 px，再回原位；总长通常 6–12 帧而不是 2 帧瞬移。
- 头部/身体大动作用整张原画；只有发梢、睫毛、手指、衣角、花瓣用分层错峰。不要让全身像纸片木偶一样只旋转一个锚点。

### 曝光表（X-sheet）

```text
cut | frame 0000–0005 | frame 0006–0011 | frame 0012–0017 | notes
A   | key A1  (hold 6f) | key A2 + mid B1 | settle A3 (hold 5f) | blink on 0008
B   | hair off 2f       | hair loop 2f   | hair settle      | no boil on bg
C   | text in 8f        | hold 12f       | out 4f           | do not move whole shot
```

- 建议文件：`cut_01/anim/full/0001.png` 等按帧编号；`cut_01/anim/fx_hair/` 单独层；`cut_01/bg/` 只放背景。
- PNG sequence 透明底，注意 sRGB；线稿和色块分层，不要只交一张合平 JPG 给 AE。

### 线/水彩/纸在 AE 中的基本合成

1. 背景纸层：暖白带纹理（不是 `#FFFFFF`），锁定不抖。
2. 色块层：Multiply / Normal 与纸纹混合；在暗部加轻微颗粒，亮部保留纸白。
3. 线稿层：近黑墨色（如 `#10131F`）而非纯黑；每 2 帧替换一张线抖图；AE 时间重映射到 12fps/8fps 后放在 24fps comp。
4. 湿边/高光：单独一层 Screen/Overlay，透明度关键帧呼吸，不要整层闪。
5. 颗粒/纸纹：最上方低透明度（3–8%）叠一层，持续存在但不替换；不要用会随机闪动的噪声让读者眼睛累。
6. 摄影机：合成里一个 Camera + 一个预合成；只推 1–3% 或短促预压/回稳。避免每个图层各自乱动。

## 6. 在 After Effects 里实际调用已装技能

- 先用 `skill` 加载精确名字（例如 `ae-watercolor-line-bg`），按其 SKILL.md 操作。
- 有 `scripts/*.jsx` 的 skill 可直接在 AE 运行；若该 skill 写明依赖某插件（Trapcode、Deep Glow、Element 3D、Stardust、Newton 等），本机没有插件就只用其**原生替代/原生 JSX**部分；不要假装插件存在。
- LAOHU 的 JSX 多含默认英文字体名、Windows 字体回退及占位图，先读脚本头部说明再改字体；中文/日文字体在 AE 里未必叫系统显示名。拿不到准确 PostScript 名时，在 AE 文本属性中选择一个实际存在的替代，不要盲填。
- 动态效果的入口是参考，不要整段照抄参数。先决定动作和景别，再从技能里取需要的技法。
- 我们为优先级做了路由表：`references/installed-capabilities.md`。

## 7. AE 自动退出：根因与硬规则

**症状不等于 AE 崩了。** 2026-12-28 本机故障是旧 JSX 末尾主动调用 `app.quit()`，脚本正常返回后 AE 被杀，桌面没窗口。另一个严重错误是把 `textDocument.horizontalScale = 100` 当作“100%”；ExtendScript 里把它设 100 常常变成 100 倍，巨型字撑爆画面。手绘排版用逐字图层/plate 或原生 text animator 时，先验证字号再批量。

### 硬规则

1. **JSX 中绝对不写** `app.quit()`、`app.exitAfterLaunch()`、`app.exit()`、`taskkill ... AfterFX`、`Stop-Process ... AfterFX`。
2. 保存工程用 `app.project.saveAs(file)` 或 `save()`；返回前保留一个普通窗口界面。脚本返回后 AE 应还在，不应在 finally 里补 quit。
3. 不要在外部为了“清理”而杀 `AfterFX.exe`；同一时间只有用户自己的 AE 会话时，新建/重跑脚本直接复用该实例。
4. 用 `afterfx.exe -r build.jsx`（或当前可用桥接）后，AE 出现“系统兼容性报告 / 继续处理已知问题”时，需要用户/操作者手动点一次继续；脚本不能代替点击；也不要把这个无害弹窗当成需要杀进程的理由。若由 operator 已点击继续，留在前台即可。
5. 运行前先跑静态检查：

```bash
python tools/pvkit.py ae-lint path/to/script.jsx
# OK — 1 script(s) contain no automatic After Effects quit/kill call
```

`ae-lint` 会忽略注释/字符串里的 `app.quit`，但会抓真实调用和 `callSystem("taskkill ... AfterFX")`。检查失败必须改脚本，不要用 `--no-verify` 一类绕过。

### 最小脚本尾

```javascript
// ... build comp, add layers, save ...
var file = new File("C:/path/to/project.aep");
app.project.saveAs(file);
// No app.quit(), no exitAfterLaunch, no taskkill.
// Returning from this JSX leaves the After Effects window running.
```

如果使用 `aerender.exe` 单独命令行渲染，它不会替你关闭 GUI 的 After Effects；但若正在用同一 project 编辑，先保存、不要并发写同一个 `.aep`。渲染完成报告写文本日志，不要 `taskkill`。

### 失败后的恢复顺序

1. 看桌面/窗口是否存在 AE 的报错或兼容性弹窗；不要盲目重跑。
2. 查启动日志/脚本输出/工程目录是否已生成；先确定脚本是成功保存还是在中途抛错。
3. 若窗口仍在，等其完成或手动点“继续处理已知问题”。
4. 若窗口真的被错误脚本关掉，记录最后输出与脚本行的错误，再重新启动 AE 打开已保存工程；修正脚本并跑 `ae-lint` 后再运行。
5. 不要用 PowerShell Stop-Process 清场；那会丢未保存工程。

## 8. 从技能库取用技法的优先级

- **不可解**：主路线是原生纸纹/渐变、文字层、贝塞尔线花、墨渍分形杂色与蒙版。可选 `ae-ink-displace-type` 的斜纹置换显影只给一次关键句；`ae-random-type-land` 只给一次试卷字落定；`ae-local-type-shatter` 只给一次撕裂字；`ae-per-character-drift` 只用于纸页间奏的少量字轻落；`ae-bw-impact-flash` 只做一次局部黑白冲击字。`ae-prismatic-rays`、火焰、频谱、卡牌、螺旋字不能因为“好看”进片。
- **花女**：主路线是原创分层手绘、逐字/逐句明信片与书信排版、纸张固定层。`ae-cartoon-card-character` 只给发梢/围巾/花瓣细边轻微抽帧；`ae-book-open-effect` 或 `ae-flying-page-type` 只用于信件/书页；`ae-flip-title-v3` 只用于明信片或标本卡翻面；`ae-watercolor-line-bg` 只在1–2个间奏，绝不满片；`ae-cartoon-transition` 可做一次纸质色块擦除但需改成亚麻白/褪玫瑰/苔绿。火焰、眼泪瀑布、棱镜炫光、故障字、满屏卡阵不优先。
- **AE 基础动画/绑定**（`scenario-after-effects-animation`、`scenario-after-effects-character-rigging`）：若需关键帧时序、2D 剪纸绑定、走路/口型/眼神同步，按名字加载参考；它们原本连 Scenario MCP/lead expert，本机只安装了这两个技能，不能假装 `skill_get` 或 Scenario 工具可用。
- **插件边界**：`ae-watercolor-ink-flow` 等标注 Trapcode Particular / Stardust / Element 3D / Deep Glow / Saber 的入口，先看本机是否真有插件；没有则只用它给出的原生替代或自写原生形状/杂色方案，不能把带插件依赖的步骤说成已验证。

## 9. 成片验收（不靠感觉）

- 技术：容器可播放；1920×1080；24fps 或 30fps 恒定帧率；总帧数 = 帧率 × 时长；音频 48kHz 立体声 PCM/AAC；有无裁切、黑帧、无色差错误。
- 节奏：最大读字速度≤7；至少2次真正呼吸停顿；没有超过12秒的无事件镜头（除非标记 hold）；检查是否有短切/呼吸/留白三种尺度，而非全部一个速度。
- 画面：每镜只有一个主字效；文字在亮/暗背景上仍有对比；按color script检查每章色彩温度与满版强色是否落在预设重拍；手绘层没有明显“漂移/抖成筛子”；主字没有巨型溢出误设。
- 内容：原创画面；引用歌词/花谱姓名时署名；没有官方立绘/LOGO/音频再分发；发布前得到用户明确同意。
- 交付清单要包含：成片、封面、分镜表、素材/字体清单、技能路由和来源许可、QA 日志。

## 10. 不要做的省事捷径

- 把一张静图塞进 AE 用 Scale 0→105 就叫动画。
- 用模板式闪烁/故障/RGB 错位掩盖没有表演。
- 画面全是文字而角色只是立绘挂件；或者全是花瓣/粒子而没有人。
- 为了炫技把所有已装特效同时开一遍。
- 把“留白/高级感”当作整片米白＋小字＋微推的借口；留白镜也要有张弛设计，主形要敢于大。
- 把“克制”误做成没有硬切、没有满版、没有情绪高点；或反过来把每句都做成霓虹/冲击/故障。
- 把“README 写了支持”当成已实机测试插件；本机没有的插件只能走原生替代。
