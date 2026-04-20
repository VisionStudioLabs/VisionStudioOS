#!/usr/bin/env python3
"""
orch.record_decision — Decision Recording Skill
Records architectural and execution decisions to .vision/context/decisions.md
"""

import sys
import json
from pathlib import Path
from datetime import datetime


def record_decision(feature_dir: Path) -> dict:
    root = Path(__file__).parent.parent.parent.parent
    decisions_file = root / '.vision' / 'context' / 'decisions.md'

    # Read feature context
    ctx_file = feature_dir / 'context.analysis.json'
    ctx = {}
    if ctx_file.exists():
        try:
            ctx = json.loads(ctx_file.read_text(encoding='utf-8', errors='replace'))
        except Exception:
            pass

    feature_name = feature_dir.name
    domain = ctx.get('domain', 'general')
    timestamp = datetime.now().strftime('%Y-%m-%d')

    # Read pipeline report for decision context
    report_file = feature_dir / 'pipeline-report.json'
    decision_detail = f"feature={feature_name}, domain={domain}"
    if report_file.exists():
        try:
            report = json.loads(report_file.read_text(encoding='utf-8', errors='replace'))
            scores = report.get('scores', {})
            success = report.get('pipeline_success', False)
            decision_detail += f", pipeline_success={success}, prd={scores.get('prd', 0)}, security={scores.get('security', 0)}"
        except Exception:
            pass

    new_entry = f"- {timestamp}: {decision_detail}\n"

    # Append to decisions.md
    if decisions_file.exists():
        existing = decisions_file.read_text(encoding='utf-8', errors='replace')
        decisions_file.write_text(existing.rstrip() + '\n' + new_entry, encoding='utf-8')
    else:
        decisions_file.write_text(f"# Decisions Log\n\n{new_entry}", encoding='utf-8')

    result = {
        'timestamp': datetime.now().isoformat(),
        'feature': feature_name,
        'domain': domain,
        'decision': decision_detail,
        'recorded_to': str(decisions_file),
    }
    (feature_dir / 'decision_record.json').write_text(
        json.dumps(result, indent=2, ensure_ascii=False), encoding='utf-8'
    )

    print(f"  [OK] Decision recorded: {decision_detail}")
    return {'success': True, 'recorded': decision_detail}


def main():
    if len(sys.argv) < 2:
        print("Usage: python generate.py <feature_dir>")
        sys.exit(1)
    feature_dir = Path(sys.argv[1])
    if not feature_dir.exists():
        print(f"Error: {feature_dir} does not exist")
        sys.exit(1)
    result = record_decision(feature_dir)
    sys.exit(0 if result.get('success') else 1)


if __name__ == '__main__':
    main()
