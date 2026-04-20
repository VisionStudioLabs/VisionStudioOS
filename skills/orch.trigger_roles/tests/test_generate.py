#!/usr/bin/env python3
"""Minimal smoke test for orch.trigger_roles"""
import sys
import json
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / 'scripts'))
from generate import generate_trigger_plan


def test_trigger_plan_default():
    with tempfile.TemporaryDirectory() as tmp:
        feat = Path(tmp) / 'FEAT-TEST-trigger'
        feat.mkdir()
        (feat / 'feature.spec.md').write_text('# Title\nTest\n## Purpose\nTest\n')
        result = generate_trigger_plan(feat)
        assert result['success']
        assert len(result['roles']) > 0
        print(f'  [PASS] default workflow: {result["roles"]}')


def test_trigger_plan_with_context():
    with tempfile.TemporaryDirectory() as tmp:
        feat = Path(tmp) / 'FEAT-TEST-trigger2'
        feat.mkdir()
        (feat / 'feature.spec.md').write_text('# Title\nTest\n## Purpose\nTest\n')
        (feat / 'context.analysis.json').write_text(
            json.dumps({'workflow_type': 'fix_feature'})
        )
        result = generate_trigger_plan(feat)
        assert result['success']
        assert result['workflow'] == 'fix_feature'
        print(f'  [PASS] fix_feature workflow: {result["roles"]}')


if __name__ == '__main__':
    test_trigger_plan_default()
    test_trigger_plan_with_context()
    print('[OK] orch.trigger_roles tests passed')
