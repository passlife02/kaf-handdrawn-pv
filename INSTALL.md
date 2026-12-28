# INSTALL

## 本机已经安装的东西

清单由 `tools/build_manifest.py` 从每个已装目录的 `NOTICE.md` 生成，见 [install_manifest.json](install_manifest.json)。当前为 33 项：

- 30 项 `ae-*`：`MXINGXXX/aftereffects-tutorial-skills` @ `82b7a0d0242fb637eedf16dd42bdde3e6a4eb614`，装在 `C:\Users\36213\.dsh\skills\<name>`。目录是上游原样副本（含 `NOTICE.md`、`LICENSE-UPSTREAM.txt`），无脚本改写。许可 CC BY-NC-SA 4.0。
- 2 项参考技能：`scenario-after-effects-animation`、`scenario-after-effects-character-rigging`（`scenario-labs/skills`，MIT）。只有方法文档，无 Scenario MCP 依赖可运行环境。
- 1 项 `hiapi-hand-painted-animation`（`HiAPIAI/hiapi-hand-painted-animation-skill`，MIT）。本地仅修正 `SKILL.md` frontmatter 的引号和 license 字段，以便系统解析和发现；上游其余内容未改，NOTICE 有记录。可选 HiAPI 在线音乐脚本需付费密钥，**未配置、未调用**。

另保留完整克隆于 `C:\Users\36213\.dsh\skill-libs\aftereffects-tutorial-skills`，以便查全部 151 项；本地索引为 `references/laohu-index.md` / `.json`。

## 给其他机器的复现方法

> 下例装在用户级 `~/.dsh/skills`；若用别的 profile，把目标目录换为该 profile 的 `skills`。不要覆盖已有同名目录，除非确认可替换。

```powershell
$root = Join-Path $HOME '.dsh\skill-libs\aftereffects-tutorial-skills'
if (-not (Test-Path $root)) {
  git clone --depth 1 https://github.com/MXINGXXX/aftereffects-tutorial-skills.git $root
}
$names = @(
  'ae-watercolor-line-bg','ae-watercolor-ink-flow','ae-ink-displace-type','ae-silhouette-type-morph',
  'ae-per-character-drift','ae-bw-impact-flash','ae-cartoon-card-character','ae-cartoon-transition',
  'ae-glass-slice-effect','ae-local-type-shatter','ae-text-flip-anim','ae-flip-title-v3',
  'ae-flying-page-type','ae-stylized-audio-spectrum','ae-spectrum-type-matte','ae-spectrum-sidewalls',
  'ae-voronoi-split','ae-portrait-carousel-cut',
  'ae-anime-fire','ae-book-open-effect','ae-card-atlas-flip','ae-cartoon-fire-transition',
  'ae-cartoon-rope-text','ae-film-strip-orbit','ae-helix-type-orbit','ae-prismatic-rays',
  'ae-radio-wave-expand','ae-random-type-land','ae-split-glare-title','ae-watery-anime-eyes'
)
$dest = Join-Path $HOME '.dsh\skills'
New-Item -ItemType Directory -Force $dest | Out-Null
foreach ($n in $names) { Copy-Item -Recurse (Join-Path $root "skills\$n") (Join-Path $dest $n) }
```

HiAPI 与 Scenario 的参考技能可用 `npx skills add` 或 git sparse checkout 安装到 `~/.dsh/skills`；本次保留上游来源与 MIT 许可。Scenario 只复制需要的两个技能目录即可，不需要运行 Scenario MCP。

然后把本仓库的 `kaf-handdrawn-pv` 放到你的 profile `skills` 中，或让技能系统加载本目录的 `SKILL.md`。本包自带 `tools/pvkit.py`，不依赖全局路径。更新已有安装时用本仓库整目录覆盖 `~/.dsh/skills/kaf-handdrawn-pv`，保留各第三方目录的 `NOTICE.md` 不动。

## 装完检查

```bash
python -m unittest discover -s tests -v
python tools/pvkit.py validate --plan examples/fukakai-v2-director-cut.json --duration 280.218
python tools/pvkit.py validate --plan examples/haname-v2-director-cut.json --duration 306.603
python tools/build_manifest.py   # 自动重新读取 ~/.dsh/skills 下的 NOTICE.md
```

系统技能目录里应能看到 30 个 `ae-*`、2 个 `scenario-after-effects-*` 与 `hiapi-hand-painted-animation`，加上本控 `kaf-handdrawn-pv`（v2）。为什么装了某些特效（火焰、卡牌、棱镜）却不优先用于这两首？见 `references/installed-capabilities.md` 的 v2 路由表和两份 art bible 的禁则；它们是“暂不进正片/需另开实验”，不是永久禁用。v2 重点变化见 `README.md`、`references/reference-fusion.md` 与 `docs/*-v2-board.jpg`。

## 许可和升级提醒

- 不要删各第三方目录的 `NOTICE.md` / `LICENSE-UPSTREAM.txt`。
- LAOHU 技能为 CC BY-NC-SA 4.0；如果修改其文件并分发，要保留署名并以相同方式共享。最稳妥是把它作为学习参考，保持上游原样，本库原创规范不复制其正文。
- 升级上游前先在克隆库 `git log`/`git pull`，逐项 `git diff`；更新 NOTICE 中的 commit。不要把上游新特效默认全加回两首手书。
- 使用 HiAPI 的付费脚本前，先确认用户已同意并设置自己的密钥和预算；本库不包含密钥。
