#!/usr/bin/env python3
import json
import os
from datetime import datetime

def main():
    components = int(os.getenv('COMPONENTS', '10'))
    issues = int(os.getenv('ISSUES', '2'))
    
    health = "GOOD" if issues < 3 else "WARNING"
    
    report = {
        "overall_health": health,
        "components": components,
        "active_issues": issues,
        "collected_at": datetime.now().isoformat()
    }
    
    os.makedirs('outputs', exist_ok=True)
    
    with open('outputs/status_report.json', 'w') as f:
        json.dump(report, f, indent=2)
    
    with open('outputs/dashboard.md', 'w') as f:
        f.write(f"# Project Status: {health}\nComponents: {components}\nIssues: {issues}")
    
    print(f"Status collected: {health} ({components} components, {issues} issues)")

if __name__ == "__main__":
    main()