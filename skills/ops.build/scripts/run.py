#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ops.build — Docker Build Execution Skill
Input:  feature_dir/code/backend/Dockerfile
Output: feature_dir/ops-build-report.json
Gate:   build_success or no_dockerfile
"""
import json
import sys
import subprocess
from pathlib import Path


def run(feature_dir: Path) -> dict:
    dockerfile = feature_dir / "code" / "backend" / "Dockerfile"

    if not dockerfile.exists():
        # No Dockerfile is not a failure — pipeline may not need Docker
        report = {"gate_pass": True, "build_success": False, "reason": "no_dockerfile"}
        (feature_dir / "ops-build-report.json").write_text(
            json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8"
        )
        print("  [SKIP] No Dockerfile found — skipping build")
        print("  [GATE] PASS")
        return report

    image_name = f"visionos-{feature_dir.name}:latest"
    print(f"  [RUN] docker build -t {image_name} ...")

    result = subprocess.run(
        ["docker", "build", "-t", image_name, "."],
        cwd=str(dockerfile.parent),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=300,
    )

    build_success = result.returncode == 0
    gate_pass = build_success

    if build_success:
        print(f"  [OK] Build successful: {image_name}")
    else:
        err = result.stderr.strip().splitlines()[-1] if result.stderr.strip() else "unknown"
        print(f"  [FAIL] Build failed: {err[:200]}")

    report = {
        "gate_pass": gate_pass,
        "build_success": build_success,
        "image": image_name,
        "returncode": result.returncode,
    }
    (feature_dir / "ops-build-report.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    print(f"  [GATE] {'PASS' if gate_pass else 'FAIL'}")
    return report


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python run.py <feature_dir>")
        sys.exit(1)
    r = run(Path(sys.argv[1]))
    sys.exit(0 if r["gate_pass"] else 1)
