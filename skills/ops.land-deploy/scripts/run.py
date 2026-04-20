#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ops.land-deploy -- Merge -> CI -> Deploy -> Verify.
gstack /land-and-deploy equivalent.
One command from "approved" to "verified in production."
"""
import json
import subprocess
import sys
import time
import urllib.request
import urllib.error
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).parent.parent.parent.parent

# ── Platform detection ────────────────────────────────────────────────────────

_PLATFORM_SIGNALS = {
    "fly.io":        ["fly.toml"],
    "render":        ["render.yaml"],
    "vercel":        ["vercel.json", ".vercel"],
    "netlify":       ["netlify.toml", "_redirects"],
    "docker-compose": ["docker-compose.yml", "docker-compose.yaml"],
    "github-actions": [".github/workflows"],
}

_DEPLOY_COMMANDS = {
    "fly.io":         ["fly", "deploy"],
    "render":         None,  # webhook-based
    "vercel":         ["vercel", "--prod"],
    "netlify":        ["netlify", "deploy", "--prod"],
    "docker-compose": ["docker-compose", "up", "-d", "--build"],
    "github-actions": None,  # CI-triggered
    "custom":         None,
}

_HEALTH_URLS = {
    "fly.io":         "https://{app}.fly.dev/health",
    "vercel":         "https://{app}.vercel.app/health",
    "docker-compose": "http://localhost:8000/health",
    "custom":         "http://localhost:8000/health",
}


def _detect_platform(feature_dir: Path) -> str:
    """Detect deploy platform from project files."""
    # Check feature deploy config first
    deploy_cfg = feature_dir / ".deploy-config.json"
    if deploy_cfg.exists():
        try:
            cfg = json.loads(deploy_cfg.read_text(encoding="utf-8", errors="replace"))
            if cfg.get("platform"):
                return cfg["platform"]
        except Exception:
            pass

    # Check root-level config files
    for platform, signals in _PLATFORM_SIGNALS.items():
        for signal in signals:
            if (ROOT / signal).exists() or (feature_dir / signal).exists():
                return platform

    # Check deployment/ directory
    deploy_dir = feature_dir / "code" / "deployment"
    if deploy_dir.exists():
        for f in deploy_dir.iterdir():
            if "docker-compose" in f.name:
                return "docker-compose"

    return "custom"


def _load_deploy_config(feature_dir: Path) -> dict:
    """Load deploy configuration."""
    cfg = {}

    # Feature-level config
    deploy_cfg = feature_dir / ".deploy-config.json"
    if deploy_cfg.exists():
        try:
            cfg = json.loads(deploy_cfg.read_text(encoding="utf-8", errors="replace"))
        except Exception:
            pass

    # Defaults
    cfg.setdefault("platform", _detect_platform(feature_dir))
    cfg.setdefault("health_url", "http://localhost:8000/health")
    cfg.setdefault("health_timeout", 300)
    cfg.setdefault("health_interval", 10)
    cfg.setdefault("app_name", feature_dir.name)

    return cfg


def _run_cmd(cmd: list, cwd: Path, timeout: int = 120) -> tuple:
    """Run command, return (success, output)."""
    try:
        result = subprocess.run(
            cmd, capture_output=True, text=True,
            encoding="utf-8", errors="replace",
            cwd=str(cwd), timeout=timeout
        )
        return result.returncode == 0, result.stdout + result.stderr
    except subprocess.TimeoutExpired:
        return False, f"Command timed out after {timeout}s"
    except FileNotFoundError:
        return False, f"Command not found: {cmd[0]}"
    except Exception as e:
        return False, str(e)


def _poll_health(url: str, timeout: int = 300, interval: int = 10) -> tuple:
    """Poll health endpoint until 200 or timeout. Returns (ok, elapsed, last_status)."""
    start = time.time()
    last_status = 0
    attempts = 0

    while time.time() - start < timeout:
        attempts += 1
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "VisionOS-LandDeploy/1.0"})
            with urllib.request.urlopen(req, timeout=10) as resp:
                last_status = resp.status
                if resp.status == 200:
                    elapsed = time.time() - start
                    print(f"  [HEALTH] OK ({resp.status}) after {elapsed:.1f}s ({attempts} attempts)")
                    return True, elapsed, last_status
        except urllib.error.HTTPError as e:
            last_status = e.code
        except Exception:
            last_status = 0

        elapsed = time.time() - start
        remaining = timeout - elapsed
        print(f"  [HEALTH] Waiting... {elapsed:.0f}s elapsed, {remaining:.0f}s remaining (last: {last_status})")
        time.sleep(interval)

    return False, time.time() - start, last_status


def _git_merge(branch: str = None) -> tuple:
    """Merge current branch to main."""
    # Get current branch
    ok, out = _run_cmd(["git", "rev-parse", "--abbrev-ref", "HEAD"], ROOT)
    current = out.strip() if ok else "unknown"

    if current in ("main", "master"):
        return True, f"Already on {current}"

    # Switch to main
    ok, out = _run_cmd(["git", "checkout", "main"], ROOT)
    if not ok:
        ok, out = _run_cmd(["git", "checkout", "master"], ROOT)
        if not ok:
            return False, f"Cannot switch to main/master: {out}"

    # Merge
    merge_branch = branch or current
    ok, out = _run_cmd(["git", "merge", "--no-ff", merge_branch, "-m", f"Merge {merge_branch}"], ROOT)
    return ok, out


def _run_tests(feature_dir: Path) -> tuple:
    """Run tests before deploy."""
    tests_dir = feature_dir / "tests"
    if not tests_dir.exists():
        return True, "No tests directory -- skipping"

    ok, out = _run_cmd(
        [sys.executable, "-m", "pytest", str(tests_dir), "-x", "-q", "--tb=short"],
        ROOT, timeout=120
    )
    return ok, out


def _deploy_docker_compose(feature_dir: Path) -> tuple:
    """Deploy via docker-compose."""
    compose_file = feature_dir / "code" / "deployment" / "docker-compose.yml"
    if not compose_file.exists():
        compose_file = ROOT / "docker-compose.yml"
    if not compose_file.exists():
        return False, "docker-compose.yml not found"

    ok, out = _run_cmd(
        ["docker-compose", "-f", str(compose_file), "up", "-d", "--build"],
        ROOT, timeout=300
    )
    return ok, out


def _deploy_fly(feature_dir: Path, cfg: dict) -> tuple:
    """Deploy via Fly.io."""
    ok, out = _run_cmd(["fly", "deploy", "--remote-only"], ROOT, timeout=300)
    return ok, out


def _deploy_vercel(feature_dir: Path, cfg: dict) -> tuple:
    """Deploy via Vercel."""
    ok, out = _run_cmd(["vercel", "--prod", "--yes"], ROOT, timeout=300)
    return ok, out


def _deploy_custom(feature_dir: Path, cfg: dict) -> tuple:
    """Run custom deploy command from config."""
    cmd = cfg.get("deploy_command")
    if not cmd:
        return False, "No deploy_command in .deploy-config.json"
    if isinstance(cmd, str):
        cmd = cmd.split()
    ok, out = _run_cmd(cmd, ROOT, timeout=300)
    return ok, out


def run(feature_dir: Path, dry_run: bool = False) -> dict:
    """Full land-and-deploy flow."""
    cfg = _load_deploy_config(feature_dir)
    platform = cfg["platform"]
    health_url = cfg["health_url"]
    app_name = cfg["app_name"]

    print(f"  [LAND-DEPLOY] Platform: {platform} | App: {app_name}")
    print(f"  [LAND-DEPLOY] Health URL: {health_url}")

    steps = []
    overall_ok = True

    # Step 1: Run tests
    print("  [1/5] Running tests...")
    if not dry_run:
        test_ok, test_out = _run_tests(feature_dir)
        steps.append({"step": "tests", "ok": test_ok, "output": test_out[:500]})
        if not test_ok:
            print(f"  [WARN] Tests failed -- proceeding with caution")
    else:
        steps.append({"step": "tests", "ok": True, "output": "dry-run"})

    # Step 2: Git merge
    print("  [2/5] Merging to main...")
    if not dry_run:
        merge_ok, merge_out = _git_merge()
        steps.append({"step": "merge", "ok": merge_ok, "output": merge_out[:500]})
        if not merge_ok:
            print(f"  [WARN] Merge issue: {merge_out[:100]}")
    else:
        steps.append({"step": "merge", "ok": True, "output": "dry-run"})

    # Step 3: Deploy
    print(f"  [3/5] Deploying ({platform})...")
    if not dry_run:
        if platform == "docker-compose":
            deploy_ok, deploy_out = _deploy_docker_compose(feature_dir)
        elif platform == "fly.io":
            deploy_ok, deploy_out = _deploy_fly(feature_dir, cfg)
        elif platform == "vercel":
            deploy_ok, deploy_out = _deploy_vercel(feature_dir, cfg)
        else:
            deploy_ok, deploy_out = _deploy_custom(feature_dir, cfg)

        steps.append({"step": "deploy", "ok": deploy_ok, "output": deploy_out[:500]})
        if not deploy_ok:
            overall_ok = False
            print(f"  [FAIL] Deploy failed: {deploy_out[:200]}")
    else:
        steps.append({"step": "deploy", "ok": True, "output": "dry-run"})

    # Step 4: Health check
    print(f"  [4/5] Health check: {health_url}")
    if not dry_run and overall_ok:
        health_ok, elapsed, last_status = _poll_health(
            health_url,
            timeout=cfg["health_timeout"],
            interval=cfg["health_interval"]
        )
        steps.append({"step": "health", "ok": health_ok, "elapsed": elapsed, "last_status": last_status})
        if not health_ok:
            overall_ok = False
            print(f"  [FAIL] Health check failed after {elapsed:.0f}s (last status: {last_status})")
    else:
        steps.append({"step": "health", "ok": True, "output": "dry-run or skipped"})

    # Step 5: Canary (browse.simulate)
    print("  [5/5] Canary verification...")
    canary_findings = []
    if not dry_run and overall_ok:
        browse_skill = ROOT / "skills" / "browse.simulate" / "scripts" / "run.py"
        if browse_skill.exists():
            ok, out = _run_cmd(
                [sys.executable, str(browse_skill), str(feature_dir)],
                ROOT, timeout=120
            )
            canary_findings = [] if ok else ["browse.simulate reported issues"]
            steps.append({"step": "canary", "ok": ok, "output": out[:300]})
        else:
            steps.append({"step": "canary", "ok": True, "output": "browse.simulate not available"})
    else:
        steps.append({"step": "canary", "ok": True, "output": "dry-run or skipped"})

    # Rollback command
    rollback_cmd = cfg.get("rollback_command", f"git revert HEAD && {' '.join(_DEPLOY_COMMANDS.get(platform, ['echo no-rollback']) or ['echo no-rollback'])}")

    gate_pass = overall_ok
    report = {
        "gate_pass": gate_pass,
        "platform": platform,
        "app_name": app_name,
        "health_url": health_url,
        "steps": steps,
        "canary_findings": canary_findings,
        "rollback_command": rollback_cmd,
        "dry_run": dry_run,
        "timestamp": datetime.now().isoformat(),
    }
    (feature_dir / "land-deploy-report.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    return report


def main():
    feature_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd()
    dry_run = "--dry-run" in sys.argv

    if not feature_dir.is_absolute():
        feature_dir = ROOT / feature_dir

    report = run(feature_dir, dry_run=dry_run)

    gate = "[PASS]" if report["gate_pass"] else "[FAIL]"
    print(f"\nLand-Deploy: {gate} | Platform: {report['platform']}")

    for step in report["steps"]:
        status = "[OK]" if step["ok"] else "[FAIL]"
        print(f"  {status} {step['step']}")

    if not report["gate_pass"]:
        print(f"\n  [ROLLBACK] {report['rollback_command']}")

    sys.exit(0 if report["gate_pass"] else 1)


if __name__ == "__main__":
    main()
