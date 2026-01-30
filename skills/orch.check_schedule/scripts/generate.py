#!/usr/bin/env python3
import json
import os
from datetime import datetime

def main():
    completion = int(os.getenv('COMPLETION', '71'))
    
    status = "ON_TRACK" if completion >= 70 else "AT_RISK"
    risks = ["resource_constraint"] if completion < 80 else []
    
    report = {
        "status": status,
        "completion": completion,
        "risks": risks,
        "checked_at": datetime.now().isoformat()
    }
    
    os.makedirs('outputs', exist_ok=True)
    
    with open('outputs/schedule_report.json', 'w') as f:
        json.dump(report, f, indent=2)
    
    with open('outputs/risk_assessment.md', 'w') as f:
        f.write(f"# Schedule Status: {status}\nCompletion: {completion}%")
    
    print(f"Schedule check: {status} ({completion}%)")

if __name__ == "__main__":
    main()