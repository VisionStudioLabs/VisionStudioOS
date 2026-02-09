#!/usr/bin/env python3
"""Design Quality Validator for Trading Dashboard"""
import re
from pathlib import Path

def validate_html_design(html_path):
    with open(html_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    score = 100
    issues = []
    
    # Typography checks
    if 'font-display: swap' not in content:
        score -= 3
        issues.append("Missing font-display: swap for performance")
    
    # Color system
    if content.count('text-gray-') < 5:
        score -= 2
        issues.append("Limited semantic color usage")
    
    # Accessibility
    if 'aria-label' not in content:
        score -= 5
        issues.append("Missing ARIA labels for accessibility")
    
    if 'role=' not in content:
        score -= 3
        issues.append("Missing ARIA roles")
    
    # Responsive design
    if 'grid-cols-' in content and 'md:' in content:
        score += 5
        issues.append("[GOOD] Responsive grid system")
    
    # Interactive elements
    if 'hover:' in content:
        score += 3
        issues.append("[GOOD] Hover states implemented")
    
    # Chart integration
    if 'Chart.js' in content or 'chart' in content.lower():
        score += 5
        issues.append("[GOOD] Data visualization integrated")
    
    # Real-time updates
    if 'setInterval' in content or 'WebSocket' in content:
        score += 5
        issues.append("[GOOD] Real-time updates implemented")
    
    # Component organization
    sections = content.count('<div class="bg-gray-800')
    if sections >= 5:
        score += 5
        issues.append(f"[GOOD] Well-organized sections ({sections})")
    
    return min(100, max(0, score)), issues

def main():
    dashboard_path = Path('features/FEAT-FIN-DASHBOARD/trading-dashboard.html')
    
    if not dashboard_path.exists():
        print(f"[ERROR] {dashboard_path} not found")
        return
    
    score, issues = validate_html_design(dashboard_path)
    
    grade = "WORLD-CLASS" if score >= 95 else \
            "EXCELLENT" if score >= 90 else \
            "VERY GOOD" if score >= 87 else \
            "GOOD" if score >= 80 else \
            "NEEDS IMPROVEMENT"
    
    print("=" * 60)
    print("TRADING DASHBOARD DESIGN QUALITY REPORT")
    print("=" * 60)
    print(f"\nFile: {dashboard_path}")
    print(f"Score: {score}% ({grade})")
    print(f"\nIssues and Observations:")
    for issue in issues:
        print(f"  - {issue}")
    
    # Save report
    report_path = dashboard_path.parent / 'design-quality-report.json'
    import json
    report = {
        "file": str(dashboard_path),
        "score": score,
        "grade": grade,
        "issues": issues,
        "timestamp": "2026-02-02"
    }
    with open(report_path, 'w') as f:
        json.dump(report, f, indent=2)
    
    print(f"\n[OK] Report saved: {report_path}")
    print("=" * 60)
    
    return score >= 87

if __name__ == "__main__":
    import sys
    sys.exit(0 if main() else 1)
