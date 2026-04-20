#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import sys, tempfile, json
from pathlib import Path
ROOT = Path(__file__).parent.parent.parent.parent
sys.path.insert(0, str(ROOT / 'skills/verify.prd-code/scripts'))
sys.path.insert(0, str(ROOT / 'skills/verify.design-code/scripts'))
sys.path.insert(0, str(ROOT / 'skills/verify.coverage-drill/scripts'))

import importlib, importlib.util

def _import_run(skill_name):
    spec = importlib.util.spec_from_file_location('run', ROOT / f'skills/{skill_name}/scripts/run.py')
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod

prd_code = _import_run('verify.prd-code')

def test_prd_code_no_files():
    with tempfile.TemporaryDirectory() as tmp:
        r = prd_code.run(Path(tmp))
        assert r['gate_pass'] is True
        assert 'gaps' in r

def test_prd_code_with_prd_and_code():
    with tempfile.TemporaryDirectory() as tmp:
        p = Path(tmp)
        (p / 'feature.spec.md').write_text(
            '# Payment\n## Requirements\n- POST /payments\n- GET /health\n- JWT auth\n- Rate limit\n',
            encoding='utf-8')
        (p / 'code').mkdir(); (p / 'code/backend').mkdir()
        (p / 'code/backend/main.py').write_text(
            'from fastapi import FastAPI\napp = FastAPI()\n@app.get("/health")\ndef health(): return {"status":"ok"}\n@app.post("/payments")\ndef pay(): pass\n',
            encoding='utf-8')
        r = prd_code.run(p)
        assert 'consistency_score' in r
        assert r['consistency_score'] >= 0

if __name__ == '__main__':
    tests = [test_prd_code_no_files, test_prd_code_with_prd_and_code]
    passed = failed = 0
    for t in tests:
        try: t(); print(f'  [PASS] {t.__name__}'); passed += 1
        except Exception as e: print(f'  [FAIL] {t.__name__}: {e}'); failed += 1
    print(f'\n{passed}/{passed+failed} passed')
    sys.exit(0 if failed == 0 else 1)
