#!/usr/bin/env python3
"""
orch.trigger_roles — Role Trigger Planning Skill
Generates a trigger plan for role execution sequence.
Produces a plan only — actual execution requires separate approval.
"""

import sys
import json
from pathlib import Path
from datetime import datetime


ROLE_SEQUENCE = {
    'new_feature': [
        'Planner', 'Designer', 'Developer', 'Tester', 'Securer', 'Operator', 'Documenter'
    ],
    'fix_feature': [
        'Planner', 'Developer', 'Tester', 'Securer'
    ],
    'design_only': [
        'Designer', 'Documenter'
    ],
    'security_review': [
        'Securer', 'Operator'
    ],
    'default': [
        'Orchestrator', 'Planner', 'Designer', 'Developer',
        'Tester', 'Securer', 'Operator', 'Approver', 'Documenter'
    ],
}

ROLE_OUTPUTS = {
    'Orchestrator': ['feature.status.md', 'feature.next.md'],
    'Planner':      ['feature.spec.md', 'feature.tasks.md'],
    'Designer':     ['design.tokens.md', 'design.map.md'],
    'Developer':    ['code/', 'dev.scaffold.md'],
    'Tester':       ['test.plan.md', 'tests/'],
    'Securer':      ['security.review.md'],
    'Operator':     ['ops.plan.md', 'runbook.md'],
    'Approver':     ['feature.approval.md'],
    'Documenter':   ['docs updates', 'decisions log'],
}


def generate_trigger_plan(feature_dir: Path) -> dict:
    ctx_file = feature_dir / 'context.analysis.json'
    ctx = {}
    if ctx_file.exists():
        try:
            ctx = json.loads(ctx_file.read_text(encoding='utf-8', errors='replace'))
        except Exception:
            pass

    # Determine workflow type from context
    workflow = ctx.get('workflow_type', 'default')
    sequence = ROLE_SEQUENCE.get(workflow, ROLE_SEQUENCE['default'])

    trigger_plan = {
        'timestamp': datetime.now().isoformat(),
        'feature': feature_dir.name,
        'workflow_type': workflow,
        'role_sequence': sequence,
        'total_roles': len(sequence),
        'steps': [
            {
                'step': i + 1,
                'role': role,
                'expected_outputs': ROLE_OUTPUTS.get(role, []),
                'requires_approval': role in ('Approver', 'Securer'),
                'risk': 'high' if role in ('Developer', 'Securer', 'Operator', 'Approver') else 'medium',
            }
            for i, role in enumerate(sequence)
        ],
        'safety_note': 'This is a PLAN only. Execution requires explicit approval per role.',
    }

    # Write outputs to feature_dir
    (feature_dir / 'trigger_plan.json').write_text(
        json.dumps(trigger_plan, indent=2, ensure_ascii=False), encoding='utf-8'
    )

    exec_order_lines = [
        f'# Execution Order -- {feature_dir.name}',
        f'Generated: {trigger_plan["timestamp"]}',
        f'Workflow: {workflow}',
        '',
        '## Role Sequence',
    ]
    for step in trigger_plan['steps']:
        approval_flag = ' [APPROVAL REQUIRED]' if step['requires_approval'] else ''
        exec_order_lines.append(
            f'{step["step"]}. **{step["role"]}** (risk={step["risk"]}){approval_flag}'
        )
        for out in step['expected_outputs']:
            exec_order_lines.append(f'   - -> {out}')

    exec_order_lines += [
        '',
        '## Safety',
        '- This plan is proposal only',
        '- Each high-risk role requires `vision approve role <role_id>` before execution',
    ]

    (feature_dir / 'execution_order.md').write_text(
        '\n'.join(exec_order_lines), encoding='utf-8'
    )

    print(f'  [OK] trigger_plan.json generated — {len(sequence)} roles in sequence')
    return {'success': True, 'roles': sequence, 'workflow': workflow}


def main():
    if len(sys.argv) < 2:
        print('Usage: python generate.py <feature_dir>')
        sys.exit(1)
    feature_dir = Path(sys.argv[1])
    if not feature_dir.exists():
        print(f'Error: {feature_dir} does not exist')
        sys.exit(1)
    result = generate_trigger_plan(feature_dir)
    sys.exit(0 if result.get('success') else 1)


if __name__ == '__main__':
    main()
