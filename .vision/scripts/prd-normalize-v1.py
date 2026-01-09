#!/usr/bin/env python3
import json
import os
import re
import sys
from datetime import datetime, timezone
from typing import List, Tuple, Dict, Any


# =========================
# PRD Schema v1 (required)
# =========================

REQUIRED_SECTIONS: List[Tuple[str, List[str]]] = [
    ("Feature Meta", [
        "- id:",
        "- owner:",
        "- status: draft | active | shipped | paused",
    ]),
    ("Problem / Why now", [
        "- problem:",
        "- why_now:",
    ]),
    ("Users & Journey", [
        "- primary_user:",
        "- primary_journey:",
    ]),
    ("Scope", [
        "### In Scope",
        "-",
        "### Out of Scope",
        "-",
    ]),
    ("User Stories", [
        "- As a ... I want ... so that ...",
    ]),
    ("Acceptance Criteria", [
        "- Given ... When ... Then ...",
    ]),
    ("Non-Functional Requirements", [
        "- security:",
        "- performance:",
        "- portability:",
    ]),
    ("Dependencies / Risks", [
        "- dependencies:",
        "- risks:",
    ]),
    ("Rollout Plan", [
        "- rollout_steps:",
        "- rollback_plan:",
    ]),
    ("Observability", [
        "- logs:",
        "- metrics:",
    ]),
    ("Test Plan", [
        "- unit_tests:",
        "- integration_tests:",
        "- smoke_tests:",
    ]),
]

# Keys we treat as "must not be empty" if present in the PRD
# (These are used to produce specific warnings/next_actions.)
REQUIRED_KEYS = [
    ("Feature Meta", ["id", "owner", "status"]),
    ("Problem / Why now", ["problem", "why_now"]),
    ("Users & Journey", ["primary_user", "primary_journey"]),
    ("Non-Functional Requirements", ["security", "performance", "portability"]),
    ("Dependencies / Risks", ["dependencies", "risks"]),
    ("Rollout Plan", ["rollout_steps", "rollback_plan"]),
    ("Observability", ["logs", "metrics"]),
    ("Test Plan", ["unit_tests", "integration_tests", "smoke_tests"]),
]

SCHEMA_VERSION = "1.1"


# =========================
# Utilities
# =========================

def now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def read_text(path: str) -> str:
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def write_text(path: str, text: str):
    # enforce LF
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def section_header_pattern(title: str) -> str:
    # Matches "## Title" or "### Title" (start of line)
    return rf"(?m)^\s*#{2,3}\s+{re.escape(title)}\s*$"


def section_exists(content: str, title: str) -> bool:
    return re.search(section_header_pattern(title), content) is not None


def ensure_top_title(content: str) -> str:
    out = content.strip()
    if not out:
        return "# Feature Spec (PRD)\n\n"
    if not re.search(r"(?m)^\s*#\s+Feature Spec", out):
        return "# Feature Spec (PRD)\n\n" + out.lstrip() + "\n"
    return out + "\n"


def normalize_whitespace(content: str) -> str:
    # strip trailing spaces
    out = re.sub(r"[ \t]+\n", "\n", content)
    # compress multiple blank lines a bit (keep readable)
    out = re.sub(r"\n{4,}", "\n\n\n", out)
    return out.strip() + "\n"


def ensure_sections_append(content: str) -> Tuple[str, List[str]]:
    """
    v1 behavior: keep existing content as-is, append missing sections with scaffolds at end.
    Deterministic and safe for regeneration.
    """
    out = ensure_top_title(content)
    missing: List[str] = []

    for title, scaffold in REQUIRED_SECTIONS:
        if not section_exists(out, title):
            missing.append(title)
            out += f"\n## {title}\n"
            for line in scaffold:
                out += f"{line}\n"
            out += "\n"

    out = normalize_whitespace(out)
    return out, missing


def find_empty_key_values(content: str) -> List[Dict[str, str]]:
    """
    Detect empty placeholders like:
      - id:
      - problem:
      - security:
    If a line ends at ':' or ':   ' with no value, it's empty.
    We also treat known placeholders like "...", "TBD", "-" as effectively empty.
    """
    empties: List[Dict[str, str]] = []

    # We don't do full markdown parsing; just robust line scanning.
    lines = content.splitlines()

    # precompile
    key_line = re.compile(r"^\s*-\s*([a-zA-Z0-9_]+)\s*:\s*(.*)\s*$")

    for i, raw in enumerate(lines):
        m = key_line.match(raw)
        if not m:
            continue
        key = m.group(1).strip()
        val = m.group(2).strip()

        # empty or placeholder-ish?
        if val == "" or val in {"-", "…", "...", "TBD", "tbd", "TODO", "todo"}:
            empties.append({
                "key": key,
                "line": str(i + 1),
                "example": raw.strip(),
            })

    return empties


def acceptance_criteria_weak(content: str) -> bool:
    # Simple heuristic: look for Given/When/Then tokens anywhere
    # (We keep it light; LLM can refine later.)
    has_given = re.search(r"\bGiven\b", content) is not None
    has_when = re.search(r"\bWhen\b", content) is not None
    has_then = re.search(r"\bThen\b", content) is not None
    return not (has_given and has_when and has_then)


def build_specific_warnings_and_actions(content: str) -> Tuple[List[str], List[str]]:
    warnings: List[str] = []
    next_actions: List[str] = []

    empties = find_empty_key_values(content)

    # Build a set for quick lookup
    empty_keys = {e["key"] for e in empties}

    # Warn for empty required keys by section mapping
    for section, keys in REQUIRED_KEYS:
        for k in keys:
            if k in empty_keys:
                warnings.append(f"{section}.{k} is empty")
                next_actions.append(f"Fill '{k}' in section '{section}'")

    # If we appended scope placeholders ("-"), warn lightly (optional)
    if re.search(r"(?m)^\s*###\s+In Scope\s*\n-\s*$", content):
        warnings.append("Scope.In Scope appears empty")
        next_actions.append("List concrete items under 'Scope > In Scope'")
    if re.search(r"(?m)^\s*###\s+Out of Scope\s*\n-\s*$", content):
        warnings.append("Scope.Out of Scope appears empty")
        next_actions.append("List concrete items under 'Scope > Out of Scope'")

    # Acceptance criteria strength heuristic
    if acceptance_criteria_weak(content):
        warnings.append("Acceptance Criteria may be weak (Given/When/Then not detected)")
        next_actions.append("Add at least 3 Given/When/Then acceptance criteria")

    # Dedupe while preserving order
    def dedupe(seq: List[str]) -> List[str]:
        seen = set()
        out = []
        for x in seq:
            if x in seen:
                continue
            seen.add(x)
            out.append(x)
        return out

    return dedupe(warnings), dedupe(next_actions)


def compute_prd_health(missing_sections: List[str], warnings: List[str]) -> Dict[str, Any]:
    """
    Simple score to let future engines prioritize:
      - missing sections = big penalty
      - warnings = medium penalty
    """
    missing_count = len(missing_sections)
    warn_count = len(warnings)

    # Base 100 - penalties
    score = 100 - (missing_count * 8) - (warn_count * 3)
    score = max(0, min(100, score))

    if score >= 85:
        level = "green"
    elif score >= 60:
        level = "yellow"
    else:
        level = "red"

    return {
        "score": score,
        "level": level,
        "missing_sections": missing_count,
        "warnings": warn_count,
    }


# =========================
# Main
# =========================

def main():
    if len(sys.argv) != 2:
        print("usage: prd-normalize-v1.py <feature_dir>", file=sys.stderr)
        sys.exit(2)

    feature_dir = sys.argv[1].rstrip("/").rstrip("\\")
    spec_path = os.path.join(feature_dir, "feature.spec.md")
    report_path = os.path.join(feature_dir, "feature.prd.report.json")

    if not os.path.isfile(spec_path):
        print(f"Missing spec: {spec_path}", file=sys.stderr)
        sys.exit(1)

    original = read_text(spec_path)

    normalized, missing_sections_added = ensure_sections_append(original)
    changed = (normalized != original)

    if changed:
        write_text(spec_path, normalized)

    # Build more specific warnings/actions based on resulting normalized content
    specific_warnings, specific_actions = build_specific_warnings_and_actions(normalized)

    report: Dict[str, Any] = {
        "schema_version": SCHEMA_VERSION,
        "generated_at": now_iso(),
        "feature_dir": os.path.abspath(feature_dir),
        "changed": changed,
        "missing_sections_added": missing_sections_added,
        "warnings": [],
        "next_actions": [],
        "health": {},
    }

    if missing_sections_added:
        report["warnings"].append("Missing required sections were added with placeholders.")
        report["next_actions"].append("Fill placeholders in the added sections.")

    # Add specific warnings/actions
    report["warnings"].extend(specific_warnings)
    report["next_actions"].extend(specific_actions)

    # Health summary
    report["health"] = compute_prd_health(missing_sections_added, report["warnings"])

    # Final dedupe to keep report clean
    def dedupe(seq: List[str]) -> List[str]:
        seen = set()
        out = []
        for x in seq:
            if x in seen:
                continue
            seen.add(x)
            out.append(x)
        return out

    report["warnings"] = dedupe(report["warnings"])
    report["next_actions"] = dedupe(report["next_actions"])

    write_text(report_path, json.dumps(report, indent=2) + "\n")

    print(f"OK: prd-normalize-v{SCHEMA_VERSION} -> {spec_path}")
    print(f"OK: prd report -> {report_path}")


if __name__ == "__main__":
    main()
