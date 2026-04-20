#!/usr/bin/env python3
"""
ops.guard -- Safety guardrails (gstack /careful + /freeze).
Warns before destructive commands. Restricts edits during debugging.
Accident prevention, not access control. Override any warning.
"""
import json
import re
import sys
from datetime import datetime
from pathlib import Path

# ── Dangerous patterns ────────────────────────────────────────────────────────
_DANGEROUS = [
    (re.compile(r'\brm\s+-[rf]+\s+(?!node_modules|dist|\.next|__pycache__|build|coverage|\.mypy_cache|\.pytest_cache)', re.IGNORECASE),
     "Recursive delete -- verify target before running"),
    (re.compile(r'\b(DROP\s+TABLE|DROP\s+DATABASE|TRUNCATE)\b', re.IGNORECASE),
     "Data destruction SQL -- ensure you have a backup"),
    (re.compile(r'\bgit\s+push\s+(-f|--force)\b', re.IGNORECASE),
     "Force push rewrites history -- coordinate with team"),
    (re.compile(r'\bgit\s+reset\s+--hard\b', re.IGNORECASE),
     "Hard reset discards uncommitted work -- stash first"),
    (re.compile(r'\bgit\s+(checkout|restore)\s+\.\b', re.IGNORECASE),
     "Discards all uncommitted changes -- stash first"),
    (re.compile(r'\bkubectl\s+delete\b', re.IGNORECASE),
     "Kubernetes resource deletion -- verify namespace and resource"),
    (re.compile(r'\bdocker\s+(rm\s+-f|system\s+prune)\b', re.IGNORECASE),
     "Docker cleanup -- may remove running containers or volumes"),
    (re.compile(r'\bDROP\s+SCHEMA\b', re.IGNORECASE),
     "Schema drop destroys all tables -- ensure backup exists"),
    (re.compile(r'\btruncate\s+\w+\s+cascade\b', re.IGNORECASE),
     "Cascade truncate -- will delete related records"),
]

# ── Whitelisted safe cleanups ─────────────────────────────────────────────────
_WHITELIST = [
    re.compile(r'\brm\s+-rf?\s+(node_modules|dist|\.next|__pycache__|build|coverage|\.mypy_cache|\.pytest_cache)\b', re.IGNORECASE),
    re.compile(r'\bdocker\s+system\s+prune\s+--volumes=false\b', re.IGNORECASE),
    re.compile(r'\bpip\s+cache\s+purge\b', re.IGNORECASE),
]

# ── Freeze state (session-scoped, stored in .vision/cache/) ──────────────────
ROOT = Path(__file__).parent.parent.parent.parent
_FREEZE_FILE = ROOT / ".vision" / "cache" / ".freeze-boundary.json"


def _is_whitelisted(cmd: str) -> bool:
    return any(p.search(cmd) for p in _WHITELIST)


def check_command(cmd: str) -> list:
    """Check a command string for dangerous patterns. Returns list of warnings."""
    if _is_whitelisted(cmd):
        return []
    warnings = []
    for pat, msg in _DANGEROUS:
        if pat.search(cmd):
            warnings.append({"pattern": pat.pattern[:50], "warning": msg, "command": cmd[:100]})
    return warnings


def set_freeze(directory: str) -> dict:
    """Set freeze boundary to restrict edits to a directory."""
    _FREEZE_FILE.parent.mkdir(parents=True, exist_ok=True)
    freeze_data = {
        "active": True,
        "boundary": str(Path(directory).resolve()),
        "set_at": datetime.now().isoformat(),
    }
    _FREEZE_FILE.write_text(json.dumps(freeze_data, indent=2), encoding="utf-8")
    return freeze_data


def get_freeze() -> dict:
    """Get current freeze boundary."""
    if not _FREEZE_FILE.exists():
        return {"active": False}
    try:
        return json.loads(_FREEZE_FILE.read_text(encoding="utf-8"))
    except Exception:
        return {"active": False}


def clear_freeze() -> None:
    """Remove freeze boundary."""
    if _FREEZE_FILE.exists():
        _FREEZE_FILE.write_text(json.dumps({"active": False}), encoding="utf-8")


def check_file_edit(file_path: str) -> dict:
    """Check if a file edit is allowed under current freeze boundary."""
    freeze = get_freeze()
    if not freeze.get("active"):
        return {"allowed": True, "reason": "No freeze boundary active"}
    boundary = freeze.get("boundary", "")
    resolved = str(Path(file_path).resolve())
    if resolved.startswith(boundary):
        return {"allowed": True, "reason": f"Within freeze boundary: {boundary}"}
    return {
        "allowed": False,
        "reason": f"BLOCKED -- Edit outside freeze boundary ({boundary}). Run 'vision unfreeze' to remove.",
    }


def run(feature_dir: Path, cmd: str = "", freeze_dir: str = "", mode: str = "check") -> dict:
    """
    mode: 'check' -- check command for dangers
          'freeze' -- set freeze boundary
          'unfreeze' -- clear freeze boundary
          'status' -- show current freeze status
    """
    result = {
        "gate_pass": True,  # guardrails are advisory
        "mode": mode,
        "warnings": [],
        "freeze": get_freeze(),
        "timestamp": datetime.now().isoformat(),
    }

    if mode == "check" and cmd:
        result["warnings"] = check_command(cmd)
        result["command"] = cmd
        result["safe"] = len(result["warnings"]) == 0

    elif mode == "freeze" and freeze_dir:
        freeze_data = set_freeze(freeze_dir)
        result["freeze"] = freeze_data
        result["message"] = f"Edits restricted to {freeze_data['boundary']}"

    elif mode == "unfreeze":
        clear_freeze()
        result["freeze"] = {"active": False}
        result["message"] = "Freeze boundary removed -- edits allowed everywhere"

    elif mode == "status":
        freeze = get_freeze()
        if freeze.get("active"):
            result["message"] = f"FROZEN: edits restricted to {freeze.get('boundary')}"
        else:
            result["message"] = "No freeze boundary active"

    out = feature_dir / "guard-report.json"
    out.write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
    return result


def main():
    """
    Usage:
      run.py <feature_dir> check "<command>"
      run.py <feature_dir> freeze <directory>
      run.py <feature_dir> unfreeze
      run.py <feature_dir> status
    """
    feature_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd()
    mode = sys.argv[2] if len(sys.argv) > 2 else "status"
    arg = sys.argv[3] if len(sys.argv) > 3 else ""

    if mode == "check":
        report = run(feature_dir, cmd=arg, mode="check")
        if report["warnings"]:
            print(f"[WARN] {len(report['warnings'])} dangerous pattern(s) detected:")
            for w in report["warnings"]:
                print(f"  [DANGEROUS] {w['warning']}")
                print(f"  Command: {w['command']}")
            print("\nOverride: add --force to proceed anyway")
        else:
            print(f"[OK] Command is safe: {arg[:60]}")

    elif mode == "freeze":
        report = run(feature_dir, freeze_dir=arg, mode="freeze")
        print(f"[FREEZE] {report['message']}")

    elif mode == "unfreeze":
        report = run(feature_dir, mode="unfreeze")
        print(f"[UNFREEZE] {report['message']}")

    elif mode == "status":
        report = run(feature_dir, mode="status")
        print(f"[GUARD] {report['message']}")

    sys.exit(0)  # guardrails never block -- always advisory


if __name__ == "__main__":
    main()
