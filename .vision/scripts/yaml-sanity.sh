cat > .vision/scripts/yaml-sanity.sh << 'EOF'
#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
VISION_DIR="$ROOT/.vision"
SKILLS_DIR="$VISION_DIR/agents/skills"
ROLES_DIR="$VISION_DIR/agents/roles"

echo "YAML sanity..."

fail () { echo "❌ $*" 1>&2; exit 2; }
warn () { echo "⚠️  $*" 1>&2; }

trim () { sed 's/^[[:space:]]*//; s/[[:space:]]*$//'; }

has_key () {
  local file="$1" key="$2"
  grep -Eq "^[[:space:]]*${key}:[[:space:]]*" "$file"
}

get_scalar () {
  local file="$1" key="$2"
  sed -nE "s/^[[:space:]]*${key}:[[:space:]]*//p" "$file" | head -n 1 | trim
}

count_list_under () {
  local file="$1" key="$2"
  awk -v k="$key" '
    BEGIN{in=0;c=0}
    $0 ~ "^[[:space:]]*"k":[[:space:]]*$" {in=1; next}
    in==1 && $0 ~ "^[[:space:]]*[A-Za-z0-9_.-]+:[[:space:]]*" {in=0}
    in==1 && $0 ~ "^[[:space:]]*-[[:space:]]+" {c++}
    END{print c+0}
  ' "$file"
}

list_items_under () {
  local file="$1" key="$2"
  awk -v k="$key" '
    BEGIN{in=0}
    $0 ~ "^[[:space:]]*"k":[[:space:]]*$" {in=1; next}
    in==1 && $0 ~ "^[[:space:]]*[A-Za-z0-9_.-]+:[[:space:]]*" {in=0}
    in==1 && $0 ~ "^[[:space:]]*-[[:space:]]+" {
      sub(/^[[:space:]]*-[[:space:]]+/, "", $0);
      print $0
    }
  ' "$file"
}

check_skill () {
  local f="$1"
  echo "checking $f"

  has_key "$f" "id"      || fail "Skill missing 'id' in $f"
  has_key "$f" "name"    || fail "Skill missing 'name' in $f"
  has_key "$f" "version" || fail "Skill missing 'version' in $f (required) -> add version: 1.0+"
  has_key "$f" "engine"  || fail "Skill missing 'engine' in $f"
  has_key "$f" "handler" || fail "Skill missing 'handler' in $f"
  has_key "$f" "inputs"  || fail "Skill missing 'inputs' in $f"
  has_key "$f" "outputs" || fail "Skill missing 'outputs' in $f"

  local id engine version
  id="$(get_scalar "$f" "id")"
  engine="$(get_scalar "$f" "engine")"
  version="$(get_scalar "$f" "version")"

  [[ "$id" == skill.* ]] || fail "Skill id must start with 'skill.' in $f (got: $id)"
  [[ "$engine" == "rule-based" || "$engine" == "llm" || "$engine" == "toolchain" ]] || fail "Invalid engine=$engine in $f"
  [[ -n "$version" ]] || fail "Empty version in $f"

  local in_count out_count
  in_count="$(count_list_under "$f" "inputs")"
  out_count="$(count_list_under "$f" "outputs")"
  [[ "$in_count" -gt 0 ]] || fail "Skill inputs list empty in $f"
  [[ "$out_count" -gt 0 ]] || fail "Skill outputs list empty in $f"
}

check_role () {
  local f="$1"
  echo "checking $f"

  has_key "$f" "id" || fail "Role missing 'id' in $f"
  local id
  id="$(get_scalar "$f" "id")"
  [[ "$id" == role.* ]] || fail "Role id must start with 'role.' in $f (got: $id)"

  local skills_count roles_count
  skills_count="$(count_list_under "$f" "skills")"
  roles_count="$(count_list_under "$f" "roles")"

  if [[ "$skills_count" -eq 0 && "$roles_count" -eq 0 ]]; then
    warn "Role has no skills/roles list (will be no-op): $f"
  fi

  if [[ "$skills_count" -gt 0 ]]; then
    while read -r s; do
      [[ "$s" == skill.* ]] || fail "Role skills must start with skill.* in $f (got: $s)"
    done < <(list_items_under "$f" "skills")
  fi

  if [[ "$roles_count" -gt 0 ]]; then
    while read -r r; do
      [[ "$r" == role.* ]] || fail "Role roles must start with role.* in $f (got: $r)"
    done < <(list_items_under "$f" "roles")
  fi
}

# ---- Skills
if [[ -d "$SKILLS_DIR" ]]; then
  shopt -s nullglob
  skills=("$SKILLS_DIR"/*.yaml)
  if [[ "${#skills[@]}" -eq 0 ]]; then
    warn "No skill yaml found in $SKILLS_DIR"
  else
    for f in "${skills[@]}"; do check_skill "$f"; done
  fi
else
  warn "Missing skills dir: $SKILLS_DIR"
fi

# ---- Roles
if [[ -d "$ROLES_DIR" ]]; then
  shopt -s nullglob
  roles=("$ROLES_DIR"/*.yaml)
  if [[ "${#roles[@]}" -eq 0 ]]; then
    warn "No role yaml found in $ROLES_DIR"
  else
    for f in "${roles[@]}"; do check_role "$f"; done
  fi
else
  warn "Missing roles dir: $ROLES_DIR"
fi

echo "yaml sanity ok"
EOF
chmod +x .vision/scripts/yaml-sanity.sh
