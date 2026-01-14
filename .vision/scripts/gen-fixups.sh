#!/usr/bin/env bash
set -euo pipefail

# Generate feature.fixups.md from feature.prd.report.json
#
# Usage:
#   .vision/scripts/gen-fixups.sh <feature_dir>
#
# Notes:
# - Works in Git Bash on Windows (cygpath handled).
# - If report is missing, creates a minimal fixups file with guidance.

die () { echo "❌ $*" 1>&2; exit 1; }

feature_dir="${1:-}"
[[ -n "$feature_dir" ]] || die "Usage: gen-fixups.sh <feature_dir>"

# Resolve repo root (from .vision/scripts/)
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
abs_feature="$ROOT/$feature_dir"
[[ -d "$abs_feature" ]] || die "Feature dir not found: $abs_feature"

report="$abs_feature/feature.prd.report.json"
out="$abs_feature/feature.fixups.md"

# Pick python executable
PY_BIN=""
if command -v python >/dev/null 2>&1; then PY_BIN="python"; fi
if [[ -z "$PY_BIN" ]] && command -v python3 >/dev/null 2>&1; then PY_BIN="python3"; fi

# Convert path for Windows python when running under MSYS/MINGW
to_py_path () {
  local p="$1"
  if command -v cygpath >/dev/null 2>&1; then
    cygpath -w "$p"
  else
    echo "$p"
  fi
}

write_minimal () {
  cat > "$out" <<EOF
# PRD Fixups

> generated_at: $(date -u +"%Y-%m-%dT%H:%M:%SZ")
> feature_dir: $feature_dir
> report: (missing) feature.prd.report.json

## Status
- report_used: false
- action: Run PRD normalize first:
  - \`vision run-skill skill.prd.normalize $feature_dir\`

## Fixups (Manual)
- [ ] Create/refresh PRD report: \`vision run-skill skill.prd.normalize $feature_dir\`
- [ ] Re-generate tasks: \`vision gen-tasks $feature_dir\`
EOF
  echo "Generated (minimal): $out"
}

if [[ ! -f "$report" ]]; then
  write_minimal
  exit 0
fi

# If python missing, still generate a minimal file.
if [[ -z "$PY_BIN" ]]; then
  cat > "$out" <<EOF
# PRD Fixups

> generated_at: $(date -u +"%Y-%m-%dT%H:%M:%SZ")
> feature_dir: $feature_dir
> report: $feature_dir/feature.prd.report.json

## Status
- report_used: true
- note: python not found; unable to parse report.json automatically

## Fixups (Manual)
- [ ] Open: $feature_dir/feature.prd.report.json
- [ ] Execute items under "next_actions"
EOF
  echo "Generated (no python parse): $out"
  exit 0
fi

report_py="$(to_py_path "$report")"
out_py="$(to_py_path "$out")"

# Parse JSON safely and generate markdown.
"$PY_BIN" -c '
import json, sys, datetime
report_path = sys.argv[1]
out_path = sys.argv[2]
feature_dir = sys.argv[3]

def safe_get(obj, path, default=None):
    cur = obj
    for k in path.split("."):
        if isinstance(cur, dict) and k in cur:
            cur = cur[k]
        else:
            return default
    return cur

with open(report_path, "r", encoding="utf-8") as f:
    data = json.load(f)

gen_at = datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0).strftime("%Y-%m-%dT%H:%M:%SZ")
health = safe_get(data, "health", {}) or {}
level = safe_get(health, "level", "unknown") or "unknown"
score = safe_get(health, "score", "unknown")
missing_sections = safe_get(health, "missing_sections", "unknown")
warnings = data.get("warnings", []) or []
next_actions = data.get("next_actions", []) or []

# De-dup while preserving order
seen = set()
def uniq(seq):
    out=[]
    for x in seq:
        if not isinstance(x, str): 
            x=str(x)
        if x not in seen:
            seen.add(x)
            out.append(x)
    return out

warnings = uniq(warnings)
next_actions = uniq(next_actions)

# Heuristic: prioritize “Stop / Fill / Define” first
def priority(a: str) -> int:
    s = a.lower()
    if "stop" in s: return 0
    if "fill" in s: return 1
    if "define" in s: return 2
    if "list" in s: return 3
    return 9

next_actions_sorted = sorted(next_actions, key=priority)

lines = []
lines.append("# PRD Fixups")
lines.append("")
lines.append(f"> generated_at: {gen_at}")
lines.append(f"> feature_dir: {feature_dir}")
lines.append(f"> report: {feature_dir}/feature.prd.report.json")
lines.append("")
lines.append("## PRD Health")
lines.append(f"- level: **{level}**")
lines.append(f"- score: {score}")
lines.append(f"- missing_sections: {missing_sections}")
lines.append(f"- warnings: {len(warnings)}")
lines.append(f"- next_actions: {len(next_actions)}")
lines.append("")
lines.append("## Notes / Warnings (Auto)")
if warnings:
    for w in warnings:
        lines.append(f"- {w}")
else:
    lines.append("- (none)")
lines.append("")
lines.append("## Fixups Checklist (Auto)")
if next_actions_sorted:
    for a in next_actions_sorted:
        lines.append(f"- [ ] {a}")
else:
    # Even if green, keep a tiny checklist for hygiene.
    lines.append("- [ ] (GREEN) No fixups required — proceed")
lines.append("")
lines.append("## Completion Rule")
lines.append("- Mark items as done with `- [x]`.")
lines.append("- When PRD is **red**, Studio OS may block implementation until at least one fixup is completed (or `--force`).")
lines.append("")

with open(out_path, "w", encoding="utf-8", newline="\n") as f:
    f.write("\n".join(lines))

print(out_path)
' "$report_py" "$out_py" "$feature_dir" >/dev/null

echo "Generated: $out"
