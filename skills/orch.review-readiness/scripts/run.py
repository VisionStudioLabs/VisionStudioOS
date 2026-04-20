#!/usr/bin/env python3
"""
orch.review-readiness -- Review Readiness Dashboard for Approver.
Reads all review artifacts and produces approval-ready summary.
"""
import json
import sys
from datetime import datetime
from pathlib import Path


def _load(path: Path) -> dict:
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8", errors="replace"))
    except Exception:
        return {}


def _ts(data: dict, key: str = "timestamp") -> str:
    ts = data.get(key, "")
    if ts and "T" in ts:
        return ts[:16].replace("T", " ")
    return ts[:16] if ts else "--"


def run(feature_dir: Path) -> dict:
    prd     = _load(feature_dir / "feature.prd.report.json")
    design  = _load(feature_dir / "design.plan-review.json")
    pipe    = _load(feature_dir / "pipeline-report.json")
    sprint  = _load(feature_dir / "sprint-contract.json")

    reviews = [
        {
            "name":     "PRD Normalize",
            "runs":     1 if prd else 0,
            "last_run": _ts(prd),
            "status":   "CLEAR" if prd.get("score", 0) >= 80 else ("FAIL" if prd else "--"),
            "required": True,
            "detail":   f"score={prd.get('score', 0)}/100 health={prd.get('health', 'N/A')}",
        },
        {
            "name":     "Design Plan Review",
            "runs":     1 if design else 0,
            "last_run": _ts(design),
            "status":   "CLEAR" if design.get("gate_pass") else ("FAIL" if design else "--"),
            "required": True,
            "detail":   f"score={design.get('score', 0)}/10 issues={design.get('total_issues', 0)}",
        },
        {
            "name":     "Pipeline",
            "runs":     1 if pipe else 0,
            "last_run": _ts(pipe),
            "status":   "CLEAR" if pipe.get("pipeline_success") else ("FAIL" if pipe else "--"),
            "required": True,
            "detail":   f"coverage={pipe.get('scores', {}).get('coverage', 0)}%",
        },
        {
            "name":     "Sprint Contract",
            "runs":     1 if sprint else 0,
            "last_run": _ts(sprint),
            "status":   "CLEAR" if sprint.get("evaluator_verdict") == "approved" else ("PENDING" if sprint else "--"),
            "required": False,
            "detail":   f"verdict={sprint.get('evaluator_verdict', 'N/A')}",
        },
    ]

    required_clear = all(
        r["status"] == "CLEAR" for r in reviews if r["required"]
    )
    verdict = "CLEARED -- All required reviews passed" if required_clear else "BLOCKED -- Required reviews not passed"

    report = {
        "gate_pass":  required_clear,
        "verdict":    verdict,
        "reviews":    reviews,
        "timestamp":  datetime.now().isoformat(),
    }
    out = feature_dir / "review-readiness.json"
    out.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    return report


def _print_dashboard(report: dict) -> None:
    W = 66
    print("")
    print("  +" + "=" * W + "+")
    print("  |" + "REVIEW READINESS DASHBOARD".center(W) + "|")
    print("  +" + "=" * W + "+")
    hdr = f"  | {'Review':<20} | {'Runs':>4} | {'Last Run':<17} | {'Status':<7} | {'Req':<5} |"
    print(hdr)
    print("  |" + "-" * W + "|")
    for r in report["reviews"]:
        req = "YES" if r["required"] else "no"
        print(f"  | {r['name']:<20} | {r['runs']:>4} | {r['last_run']:<17} | {r['status']:<7} | {req:<5} |")
    print("  +" + "-" * W + "+")
    print(f"  | VERDICT: {report['verdict']:<{W - 10}}|")
    print("  +" + "=" * W + "+")
    print("")


def main():
    feature_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd()
    report = run(feature_dir)
    _print_dashboard(report)
    sys.exit(0 if report["gate_pass"] else 1)


if __name__ == "__main__":
    main()
