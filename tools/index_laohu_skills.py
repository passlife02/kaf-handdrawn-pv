#!/usr/bin/env python3
"""Build a compact, searchable index of the installed Lao Hu AE skill library.

The upstream repo is kept separate under ~/.dsh/skill-libs so its 151 skills
and 1,200+ reference images do not drown the ordinary skill catalog.  This
script only reads local Markdown and never executes upstream code.
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

DEFAULT_REPO = Path.home() / ".dsh" / "skill-libs" / "aftereffects-tutorial-skills"
PLUGIN_WORDS = [
    "Element 3D", "Trapcode", "Particular", "Stardust", "Fluxion",
    "Optical Flares", "Deep Glow", "Sapphire", "Boris", "Rowbyte",
    "Plexus", "Mir 3", "Trapcode Form", "Newton", "Physic3D",
    "RealFlow", "TextExploder", "Super Morphings", "BAO Boa", "mazeFX",
    "AutoFill", "Continuum", "BCC", "Red Giant", "Volumetric",
    "Video Gogh", "EchoSpace", "PhysicDesk", "3D Stroke", "Starglow",
]


def parse_frontmatter(text: str) -> dict:
    m = re.match(r"^---\s*\n(.*?)\n---", text, re.S)
    if not m:
        return {}
    data = {}
    for line in m.group(1).splitlines():
        if ":" not in line:
            continue
        key, value = line.split(":", 1)
        value = value.strip()
        if value.startswith("[") and value.endswith("]"):
            try:
                value = json.loads(value)
            except Exception:
                value = [x.strip().strip('"\'') for x in value[1:-1].split(",") if x.strip()]
        else:
            value = value.strip('"\'')
        data[key.strip()] = value
    return data


def classify(text: str) -> tuple[str, list[str]]:
    # The upstream puts the dependency label near the quick-reproduction
    # heading. Search the first part of the document for it.
    head = text[:9000]
    explicit_native = any(x in head for x in (
        "纯 AE 原生", "纯AE原生", "无需安装任何第三方", "无需第三方插件",
        "零第三方插件", "无需其他第三方插件", "不需要第三方插件",
    ))
    plugins = sorted({w for w in PLUGIN_WORDS if w.lower() in head.lower()})
    if explicit_native and not plugins:
        return "native", []
    if explicit_native and plugins:
        return "native_or_optional_plugin", plugins
    if plugins:
        return "plugin", plugins
    if any(x in head for x in ("无需第三方", "插件：无", "无插件", "仅用 AE 自带")):
        return "native", []
    return "check_document", []


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", type=Path, default=DEFAULT_REPO)
    ap.add_argument("--json", type=Path)
    ap.add_argument("--markdown", type=Path)
    args = ap.parse_args()
    root = args.repo / "skills"
    rows = []
    for d in sorted(root.iterdir()):
        f = d / "SKILL.md"
        if not f.is_file():
            continue
        text = f.read_text(encoding="utf-8")
        fm = parse_frontmatter(text)
        kind, plugins = classify(text)
        rows.append({
            "name": fm.get("name", d.name),
            "description": fm.get("description", ""),
            "tags": fm.get("tags", []),
            "kind": kind,
            "plugins": plugins,
            "doc": str(f),
            "has_jsx": (d / "scripts" / "build.jsx").is_file(),
            "images": len(list((d / "images").glob("*"))) if (d / "images").is_dir() else 0,
        })
    if args.json:
        args.json.write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")
    if args.markdown:
        lines = [
            "# Lao Hu AE tutorial skills — local searchable index",
            "",
            f"Source: `{root}` · {len(rows)} skills",
            "",
            "| Skill | Dependency signal | JSX | Description |",
            "|---|---|:---:|---|",
        ]
        for r in rows:
            dep = r["kind"] + ((" · " + ", ".join(r["plugins"])) if r["plugins"] else "")
            lines.append(f"| `{r['name']}` | {dep} | {'yes' if r['has_jsx'] else '—'} | {r['description']} |")
        args.markdown.write_text("\n".join(lines) + "\n", encoding="utf-8")
    from collections import Counter
    print(Counter(r["kind"] for r in rows))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
