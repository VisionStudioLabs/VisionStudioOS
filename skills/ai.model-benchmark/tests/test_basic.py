#!/usr/bin/env python3
import sys, tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent / 'scripts'))
from run import run, _get_best_model, _DEFAULT_MODEL_SCORES

def test_run_no_pipeline():
    with tempfile.TemporaryDirectory() as tmp:
        r = run(Path(tmp))
        assert r['gate_pass'] is True
        assert 'recommendations' in r
        assert 'best_overall' in r

def test_recommendations_all_tasks():
    with tempfile.TemporaryDirectory() as tmp:
        r = run(Path(tmp))
        for task in ['design', 'code', 'test', 'security', 'general']:
            assert task in r['recommendations']
            assert 'model' in r['recommendations'][task]

def test_best_model_default():
    best = _get_best_model('code', {})
    assert best in _DEFAULT_MODEL_SCORES

if __name__ == '__main__':
    tests = [test_run_no_pipeline, test_recommendations_all_tasks, test_best_model_default]
    passed = failed = 0
    for t in tests:
        try:
            t(); print(f'  [PASS] {t.__name__}'); passed += 1
        except Exception as e:
            print(f'  [FAIL] {t.__name__}: {e}'); failed += 1
    print(f'\n{passed}/{passed+failed} passed')
    sys.exit(0 if failed == 0 else 1)
