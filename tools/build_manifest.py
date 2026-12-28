#!/usr/bin/env python3
"""Build a deterministic manifest from the provenance NOTICE files we installed."""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]


def parse_notice(path: Path) -> dict[str, str]:
    text = path.read_text(encoding="utf-8-sig")
    fields: dict[str, str] = {}
    for key in ("SOURCE", "UPSTREAM COMMIT", "UPSTREAM PATH", "LICENSE"):
        match = re.search(rf"^{re.escape(key)}:\s*(.+)$", text, re.MULTILINE)
        if match:
            fields[key.lower().replace(" ", "_")] = match.group(1).strip()
    return fields


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--skills-dir", default="~/.dsh/skills")
    parser.add_argument("--out", default=str(REPO / "install_manifest.json"))
    args = parser.parse_args()
    root = Path(args.skills_dir).expanduser()
    installed = []
    for notice in sorted(root.glob("*/NOTICE.md")):
        info = parse_notice(notice)
        installed.append({"name": notice.parent.name, **info, "local_path": str(notice.parent)})
    payload = {
        "schema": 1,
        "installed_on": "2026-12-28",
        "skill_root": str(root),
        "counts": {
            "laohu_after_effects": sum(1 for x in installed if x.get("source") == "https://github.com/MXINGXXX/aftereffects-tutorial-skills"),
            "scenario_reference_skills": sum(1 for x in installed if x.get("source") == "https://github.com/scenario-labs/skills"),
            "hiapi_hand_painted": sum(1 for x in installed if x.get("source") == "https://github.com/HiAPIAI/hiapi-hand-painted-animation-skill"),
        },
        "notes": [
            "LAOHU skills are CC BY-NC-SA 4.0: non-commercial, attribution, share-alike; upstream NOTICE and license ship beside every installed copy.",
            "Scenario skills are MIT reference material; Scenario MCP is not configured and is not assumed available.",
            "HiAPI is MIT. Its optional paid music/lyrics services were not called. Its SKILL.md description was quoted for YAML compatibility and license: MIT was added; NOTICE records the edit.",
            "This manifest counts third-party installs only. The original kaf-handdrawn-pv v2 controller, references, pvkit and director boards are edited in this repository and synced to the global skill directory separately.",
        ],
        "installed": installed,
    }
    Path(args.out).write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {args.out}: {len(installed)} installed skills, counts={payload['counts']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
