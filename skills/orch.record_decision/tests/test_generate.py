#!/usr/bin/env python3
"""Minimal smoke test for orch.record_decision"""
import sys
import json
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / 'scripts'))
from generate import record_decision


def test_record_decision_basic():
    with tempfile.TemporaryDirectory() as tmp:
        feat = Path(tmp) / 'FEAT-TEST-decision'
        feat.mkdir()
        (feat / 'feature.spec.md').write_text('# Title\nTest\n## Purpose\nTest\n')
        result = record_decision(feat)
        assert result['success']
        out_dir = Path(__file__).parent.parent / 'outputs'
        assert (out_dir / 'decision_record.json').exists()
        print(f'  [PASS] decision recorded: {result["recorded"]}')


if __name__ == '__main__':
    test_record_decision_basic()
    print('[OK] orch.record_decision tests passed')
