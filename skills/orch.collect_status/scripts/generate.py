#!/usr/bin/env python3
import json
import sys
import os
from pathlib import Path
from datetime import datetime

def main():
    feature_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd()
    components = int(os.getenv('COMPONENTS', '10'))
    issues = int(os.getenv('ISSUES', '2'))

    health = "GOOD" if issues < 3 else "WARNING"

    report = {
        "overall_health": health,
        "components": components,
        "active_issues": issues,
        "collected_at": datetime.now().isoformat()
    }

    (feature_dir / 'status_report.json').write_text(
        json.dumps(report, indent=2, ensure_ascii=False), encoding='utf-8')
    (feature_dir / 'dashboard.md').write_text(
        f"# Project Status: {health}\nComponents: {components}\nIssues: {issues}",
        encoding='utf-8')

    print(f"Status collected: {health} ({components} components, {issues} issues)")

if __name__ == "__main__":
    main()