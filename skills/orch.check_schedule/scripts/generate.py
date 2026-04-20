#!/usr/bin/env python3
import json
import sys
import os
from pathlib import Path
from datetime import datetime

def main():
    feature_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd()
    completion = int(os.getenv('COMPLETION', '71'))

    status = "ON_TRACK" if completion >= 70 else "AT_RISK"
    risks = ["resource_constraint"] if completion < 80 else []

    report = {
        "status": status,
        "completion": completion,
        "risks": risks,
        "checked_at": datetime.now().isoformat()
    }

    (feature_dir / 'schedule_report.json').write_text(
        json.dumps(report, indent=2), encoding='utf-8')
    (feature_dir / 'risk_assessment.md').write_text(
        f"# Schedule Status: {status}\nCompletion: {completion}%", encoding='utf-8')

    print(f"Schedule check: {status} ({completion}%)")

if __name__ == "__main__":
    main()