#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
SKILLS_DIR="$ROOT/.vision/agents/skills"
ROLES_DIR="$ROOT/.vision/agents/roles"

die () { echo "❌ $*" 1>&2; exit 2; }
warn () { echo "⚠️  $*" 1>&2; }

have_cmd () { command -v "$1" >/dev/null 2>&1; }

# flat yaml get
yaml_get () {
  local file="$1" key="$2"
  sed -n "s/^${key}:[[:space:]]*//p" "$file" \
    | head -n 1 \
    | sed 's/^"//; s/"$//; s/^'\''//; s/'\''$//'
}

# list under key
yaml_list () {
  local file="$1" key="$2"
  awk -v k="$key" '
    BEGIN{inside=0; base=-1}
    $0 ~ ("^"k":[[:space:]]*$") { inside=1; base=match($0,/[^ ]/)-1; next }
    inside==1 {
      ind=match($0,/[^ ]/)-1
      if (ind <= base && $0 ~ "^[^#].*:[[:space:]]*") { inside=0; next }
      if ($0 ~ "^[[:space:]]*-[[:space:]]+") {
        sub(/^[[:space:]]*-[[:space:]]+/,"",$0)
        print $0
      }
    }
  ' "$file"
}

is_semverish () {
  local v="$1"
  [[ "$v" =~ ^[0-9]+\.[0-9]+$ ]]
}

check_skill () {
  local f="$1"
  echo "checking $f"

  local id name version engine handler
  id="$(yaml_get "$f" "id")"
  name="$(yaml_get "$f" "name")"
  version="$(yaml_get "$f" "version")"
  engine="$(yaml_get "$f" "engine")"
  handler="$(yaml_get "$f" "handler")"

  [[ -n "$id" ]] || die "Skill missing id: $f"
  [[ "$id" =~ ^skill\. ]] || die "Skill id must start with skill.: $f (id=$id)"
  [[ -n "$name" ]] || die "Skill missing name: $f (id=$id)"
  [[ -n "$version" ]] || die "Skill missing version: $f (id=$id)"
  is_semverish "$version" || die "Skill version must be x.y : $f (id=$id version=$version)"
  [[ -n "$engine" ]] || die "Skill missing engine: $f (id=$id)"
  [[ "$engine" == "rule-based" || "$engine" == "llm" ]] || die "Unsupported engine=$engine in $f (id=$id)"
  [[ -n "$handler" ]] || die "Skill missing handler: $f (id=$id)"

  # inputs/outputs may be empty lists, but keys should exist (schema minimum)
  grep -qE '^inputs:' "$f" || die "Skill missing inputs: $f (id=$id)"
  grep -qE '^outputs:' "$f" || die "Skill missing outputs: $f (id=$id)"
}

role_file_by_id () {
  local role_id="$1"
  local base="${role_id#role.}"
  local candidate="$ROLES_DIR/${base}.yaml"
  if [[ -f "$candidate" ]]; then echo "$candidate"; return 0; fi
  local found
  found="$(grep -RIl --include="*.yaml" "^id:[[:space:]]*$role_id$" "$ROLES_DIR" 2>/dev/null || true)"
  [[ -n "$found" ]] && { echo "$found" | head -n 1; return 0; }
  return 1
}

skill_file_by_id () {
  local skill_id="$1"
  local base="${skill_id#skill.}"
  local candidate="$SKILLS_DIR/${base}.yaml"
  if [[ -f "$candidate" ]]; then echo "$candidate"; return 0; fi
  local found
  found="$(grep -RIl --include="*.yaml" "^id:[[:space:]]*$skill_id$" "$SKILLS_DIR" 2>/dev/null || true)"
  [[ -n "$found" ]] && { echo "$found" | head -n 1; return 0; }
  return 1
}

check_role () {
  local f="$1"
  echo "checking $f"

  local id name version
  id="$(yaml_get "$f" "id")"
  name="$(yaml_get "$f" "name")"
  version="$(yaml_get "$f" "version")"

  [[ -n "$id" ]] || die "Role missing id: $f"
  [[ "$id" =~ ^role\. ]] || die "Role id must start with role.: $f (id=$id)"
  [[ -n "$name" ]] || die "Role missing name: $f (id=$id)"
  [[ -n "$version" ]] || die "Role missing version: $f (id=$id)"
  is_semverish "$version" || die "Role version must be x.y : $f (id=$id version=$version)"

  local roles_list skills_list
  roles_list="$(yaml_list "$f" "roles" || true)"
  skills_list="$(yaml_list "$f" "skills" || true)"

  # Phase C rules:
  # - pipeline role must have roles
  # - core roles must have skills
  # - every referenced role/skill must exist
  if [[ "$id" == "role.pipeline.pdd" ]]; then
    [[ -n "$roles_list" ]] || die "Pipeline role must define roles: $f"
  else
    case "$id" in
      role.planner|role.designer|role.developer|role.tester)
        [[ -n "$skills_list" ]] || die "Core role must define skills: $f (id=$id)"
        ;;
      *)
        # non-core roles: allow empty but warn
        if [[ -z "$skills_list" && -z "$roles_list" ]]; then
          warn "Role has no skills/roles (no-op): $f"
        fi
        ;;
    esac
  fi

  # Validate referenced roles exist
  if [[ -n "$roles_list" ]]; then
    while IFS= read -r rid; do
      [[ -n "$rid" ]] || continue
      [[ "$rid" =~ ^role\. ]] || die "Role reference must start with role.: $f -> $rid"
      role_file_by_id "$rid" >/dev/null || die "Referenced role not found: $rid (from $f)"
    done <<< "$roles_list"
  fi

  # Validate referenced skills exist
  if [[ -n "$skills_list" ]]; then
    while IFS= read -r sid; do
      [[ -n "$sid" ]] || continue
      [[ "$sid" =~ ^skill\. ]] || die "Skill reference must start with skill.: $f -> $sid"
      skill_file_by_id "$sid" >/dev/null || die "Referenced skill not found: $sid (from $f)"
    done <<< "$skills_list"
  fi
}

echo "YAML sanity..."

[[ -d "$SKILLS_DIR" ]] || die "Missing skills dir: $SKILLS_DIR"
[[ -d "$ROLES_DIR" ]] || die "Missing roles dir: $ROLES_DIR"

# Skills
shopt -s nullglob
for f in "$SKILLS_DIR"/*.yaml; do
  check_skill "$f"
done

# Roles
for f in "$ROLES_DIR"/*.yaml; do
  check_role "$f"
done

echo "yaml sanity ok"
