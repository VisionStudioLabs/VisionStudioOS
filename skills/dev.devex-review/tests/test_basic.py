#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import json, sys, tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent / 'scripts'))
from run import run, _plan_mode_review, _live_mode_review, _detect_domain

def test_plan_mode_no_prd():
    with tempfile.TemporaryDirectory() as tmp:
        r = run(Path(tmp), mode='plan')
        assert 'dx_score' in r
        assert 'gate_pass' in r
        assert r['mode'] == 'plan'

def test_plan_mode_with_prd():
    with tempfile.TemporaryDirectory() as tmp:
        p = Path(tmp)
        (p / 'feature.spec.md').write_text(
            '# Payment API\n## Purpose\nStripe payment integration\n'
            '## Getting Started\n1. Install SDK\n2. Get API key\n3. Make first call\n'
            '## Requirements\n- JWT auth\n- curl examples\n- /health endpoint\n'
            '## TTHW\nTarget: 5 minutes to first API call\n',
            encoding='utf-8'
        )
        r = run(p, mode='plan')
        assert r['dx_score'] >= 0
        assert r['mode'] == 'plan'

def test_live_mode_no_code():
    with tempfile.TemporaryDirectory() as tmp:
        r = run(Path(tmp), mode='live')
        assert r['mode'] == 'live'
        assert r['dx_score'] == 0 or 'issues' in r

def test_detect_domain():
    class FakePath:
        name = 'FEAT-001-payment-system'
    assert _detect_domain(FakePath()) == 'payment'

def test_gate_pass_threshold():
    with tempfile.TemporaryDirectory() as tmp:
        p = Path(tmp)
        (p / 'feature.spec.md').write_text(
            '# API\n## TTHW\n5 min\n## Getting Started\n1.a\n2.b\n3.c\n'
            '## Auth\nJWT bearer token\n## Examples\n```curl -X GET /health```\n'
            '## Developer\nBackend engineers building integrations\n',
            encoding='utf-8'
        )
        r = run(p, mode='plan')
        assert isinstance(r['gate_pass'], bool)

if __name__ == '__main__':
    tests = [test_plan_mode_no_prd, test_plan_mode_with_prd,
             test_live_mode_no_code, test_detect_domain, test_gate_pass_threshold]
    passed = failed = 0
    for t in tests:
        try:
            t(); print(f'  [PASS] {t.__name__}'); passed += 1
        except Exception as e:
            print(f'  [FAIL] {t.__name__}: {e}'); failed += 1
    print(f'\n{passed}/{passed+failed} passed')
    sys.exit(0 if failed == 0 else 1)
