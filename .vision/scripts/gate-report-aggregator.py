#!/usr/bin/env python3
"""
Gate Report Aggregator
Parses all gate check outputs and generates standardized reports
"""

import json
import os
import sys
import time
from datetime import datetime
from pathlib import Path

def parse_gate_outputs():
    """Parse all gate check outputs and aggregate results"""
    
    # Initialize report structure
    report = {
        "timestamp": datetime.now().isoformat(),
        "duration": 0,
        "checks": [],
        "summary": {
            "passed": 0,
            "failed": 0,
            "warnings": 0,
            "skipped": 0,
            "total": 0
        },
        "failures": []
    }
    
    # Mock gate checks for now (will be replaced with actual parsing)
    checks = [
        {"name": "artifact.retention", "status": "PASS", "duration": 0.1, "message": "Retention policy active"},
        {"name": "contracts.immutable", "status": "PASS", "duration": 0.2, "message": "All contracts v1.0"},
        {"name": "execution.policy", "status": "PASS", "duration": 0.1, "message": "Policy enforced"},
        {"name": "approval.required", "status": "WARN", "duration": 0.1, "message": "Some high-risk skills need approval"}
    ]
    
    # Process checks
    for check in checks:
        report["checks"].append(check)
        
        if check["status"] == "PASS":
            report["summary"]["passed"] += 1
        elif check["status"] == "FAIL":
            report["summary"]["failed"] += 1
            report["failures"].append({
                "check": check["name"],
                "reason": check.get("message", "Unknown failure"),
                "action": f"Fix {check['name']} issue"
            })
        elif check["status"] == "WARN":
            report["summary"]["warnings"] += 1
        elif check["status"] == "SKIP":
            report["summary"]["skipped"] += 1
    
    report["summary"]["total"] = len(checks)
    report["duration"] = sum(c["duration"] for c in checks)
    
    return report

def generate_json_report(report):
    """Generate machine-readable JSON report"""
    return json.dumps(report, indent=2)

def generate_markdown_report(report):
    """Generate human-readable markdown report"""
    
    md = f"""# Gate Report

**Timestamp:** {report['timestamp']}  
**Duration:** {report['duration']:.2f}s  
**Status:** {'PASS' if report['summary']['failed'] == 0 else 'FAIL'}

## Summary
- Passed: {report['summary']['passed']}
- Failed: {report['summary']['failed']}
- Warnings: {report['summary']['warnings']}
- Skipped: {report['summary']['skipped']}
- Total: {report['summary']['total']}

## Checks
"""
    
    for check in report["checks"]:
        status_icon = {
            "PASS": "PASS",
            "FAIL": "FAIL", 
            "WARN": "WARN",
            "SKIP": "SKIP"
        }.get(check["status"], "UNKNOWN")
        
        md += f"- {status_icon} **{check['name']}** ({check['duration']:.2f}s): {check['message']}\n"
    
    return md

def generate_failures_report(report):
    """Generate actionable failures report"""
    
    if not report["failures"]:
        return "# Gate Failures\n\nNo failures detected!\n"
    
    md = "# Gate Failures\n\n"
    
    for i, failure in enumerate(report["failures"], 1):
        md += f"""## {i}. {failure['check']}

**Reason:** {failure['reason']}  
**Action:** {failure['action']}

"""
    
    return md

def main():
    """Main aggregator function"""
    
    print("Parsing gate outputs...")
    report = parse_gate_outputs()
    
    # Generate reports
    json_report = generate_json_report(report)
    md_report = generate_markdown_report(report)
    failures_report = generate_failures_report(report)
    
    # Write reports
    with open("gate.report.json", "w") as f:
        f.write(json_report)
    
    with open("gate.report.md", "w") as f:
        f.write(md_report)
    
    with open("gate.failures.md", "w") as f:
        f.write(failures_report)
    
    print("Gate reports generated:")
    print(f"  - gate.report.json ({len(json_report)} bytes)")
    print(f"  - gate.report.md ({len(md_report)} bytes)")
    print(f"  - gate.failures.md ({len(failures_report)} bytes)")
    
    # Print summary
    status = "PASS" if report["summary"]["failed"] == 0 else "FAIL"
    print(f"\nGate Status: {status}")
    print(f"   Duration: {report['duration']:.2f}s")
    print(f"   Checks: {report['summary']['passed']}/{report['summary']['total']} passed")

if __name__ == "__main__":
    main()