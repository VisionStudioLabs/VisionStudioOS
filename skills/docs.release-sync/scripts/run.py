#!/usr/bin/env python3
"""
docs.release-sync -- Auto-sync documentation after pipeline completion.
Updates stale skill counts, feature listings, and TODO markers.
Never touches immutable contracts or release notes.
"""
import json
import re
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).parent.parent.parent.parent

# Files that must never be modified
_IMMUTABLE = {
    "docs/contracts",
    "docs/releases",
}

# Docs to check and potentially update
_TARGET_DOCS = [
    "docs/architecture.md",
    "docs/roadmap.md",
    "README.md",
    "readme.md",
]


def _is_immutable(path: Path) -> bool:
    rel = str(path.relative_to(ROOT)).replace("\\", "/")
    return any(rel.startswith(p) for p in _IMMUTABLE)


def _load_pipeline(feature_dir: Path) -> dict:
    p = feature_dir / "pipeline-report.json"
    if not p.exists():
        return {}
    try:
        return json.loads(p.read_text(encoding="utf-8", errors="replace"))
    except Exception:
        return {}


def _count_skills() -> int:
    skills_dir = ROOT / "skills"
    if not skills_dir.exists():
        return 0
    return sum(1 for d in skills_dir.iterdir() if d.is_dir() and (d / "SKILL.md").exists())


def _sync_skill_counts(content: str, actual_count: int) -> tuple:
    """Replace stale skill counts like '22/22 skills' or '22 skills'."""
    updated = False
    # Pattern: digits/digits skills or digits skills (complete)
    def replace_count(m):
        nonlocal updated
        old = m.group(0)
        new = re.sub(r'\d+/\d+|\d+(?= skills)', str(actual_count), old)
        if new != old:
            updated = True
        return new
    result = re.sub(r'\d+/\d+ skills|\d+ skills', replace_count, content)
    return result, updated


def _mark_todos(content: str, feature_name: str) -> tuple:
    """Mark TODO items referencing the completed feature as done."""
    updated = False
    lines = content.splitlines()
    out = []
    for line in lines:
        if feature_name and feature_name.lower() in line.lower():
            if re.match(r'\s*-\s*\[\s*\]\s*', line):
                line = line.replace("[ ]", "[x]", 1)
                updated = True
        out.append(line)
    return "\n".join(out), updated


def run(feature_dir: Path) -> dict:
    pipe = _load_pipeline(feature_dir)
    feature_name = feature_dir.name if feature_dir != ROOT else ""
    actual_skill_count = _count_skills()

    updates = []
    issues = []

    for rel_path in _TARGET_DOCS:
        doc = ROOT / rel_path
        if not doc.exists():
            continue
        if _is_immutable(doc):
            continue

        content = doc.read_text(encoding="utf-8", errors="replace")
        original = content

        # Sync skill counts
        content, skill_updated = _sync_skill_counts(content, actual_skill_count)
        if skill_updated:
            updates.append(f"{rel_path}: updated skill count to {actual_skill_count}")

        # Mark completed TODOs
        if feature_name and pipe.get("pipeline_success"):
            content, todo_updated = _mark_todos(content, feature_name)
            if todo_updated:
                updates.append(f"{rel_path}: marked TODO for {feature_name} as done")

        if content != original:
            doc.write_text(content, encoding="utf-8")

    gate_pass = len(issues) == 0
    report = {
        "gate_pass":          gate_pass,
        "skill_count_actual": actual_skill_count,
        "docs_checked":       len(_TARGET_DOCS),
        "updates_made":       updates,
        "issues":             issues,
        "timestamp":          datetime.now().isoformat(),
    }
    out = feature_dir / "docs-sync-report.json"
    out.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    return report


def main():
    feature_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd()
    report = run(feature_dir)

    gate = "[PASS]" if report["gate_pass"] else "[FAIL]"
    print(f"Docs Release Sync: {gate}")
    print(f"  Skills found: {report['skill_count_actual']}")
    print(f"  Docs checked: {report['docs_checked']}")
    for u in report["updates_made"]:
        print(f"  [UPDATED] {u}")
    for i in report["issues"]:
        print(f"  [ISSUE]   {i}")
    sys.exit(0 if report["gate_pass"] else 1)


if __name__ == "__main__":
    main()
