#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify.data-integrity -- DB 스키마 -> 코드 모델 일관성 검증.
Layer 2: schema.sql의 테이블/컬럼이 SQLAlchemy 모델에 반영됐는지 검증.
gate_pass=False -> stage10 재실행 트리거.
"""
import json, re, sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).parent.parent.parent.parent


def _load(p: Path) -> str:
    return p.read_text(encoding='utf-8', errors='replace') if p.exists() else ''


def _extract_sql_tables(sql: str) -> dict:
    """schema.sql에서 테이블/컬럼 추출."""
    tables = {}
    for m in re.finditer(r'CREATE\s+TABLE\s+(?:IF\s+NOT\s+EXISTS\s+)?(\w+)\s*\(([^;]+)\)',
                         sql, re.IGNORECASE | re.DOTALL):
        table_name = m.group(1).lower()
        body = m.group(2)
        cols = re.findall(r'^\s*(\w+)\s+\w+', body, re.MULTILINE)
        tables[table_name] = [c.lower() for c in cols if c.upper() not in
                              ('PRIMARY', 'FOREIGN', 'UNIQUE', 'INDEX', 'KEY', 'CONSTRAINT')]
    return tables


def _extract_model_tables(code: str) -> dict:
    """main.py/models에서 SQLAlchemy 모델 추출."""
    models = {}
    # class 기반 모델
    for m in re.finditer(r'class\s+(\w+)\s*\([^)]*Base[^)]*\).*?(?=^class\s|\Z)',
                         code, re.MULTILINE | re.DOTALL):
        model_name = m.group(1).lower()
        body = m.group(0)
        cols = re.findall(r'(\w+)\s*=\s*Column\s*\(', body)
        if cols:
            models[model_name] = [c.lower() for c in cols]
    return models


def run(feature_dir: Path) -> dict:
    schema_sql = _load(feature_dir / 'code' / 'database' / 'schema.sql')
    main_py    = _load(feature_dir / 'code' / 'backend' / 'main.py')

    if not schema_sql:
        return {'gate_pass': True, 'gaps': [], 'integrity_score': 100,
                'note': 'No schema.sql yet', 'timestamp': datetime.now().isoformat()}

    sql_tables   = _extract_sql_tables(schema_sql)
    model_tables = _extract_model_tables(main_py)
    gaps = []

    # SQL 테이블이 모델에 없는 경우
    for table in sql_tables:
        if table not in model_tables and table not in ('alembic_version',):
            gaps.append({
                'type': 'TABLE_NOT_IN_MODEL',
                'severity': 'HIGH',
                'table': table,
                'fix': f'Add SQLAlchemy model class for table: {table}',
            })

    # 필수 컬럼 누락 (id, created_at)
    for table, cols in sql_tables.items():
        if 'id' not in cols and 'uuid' not in cols:
            gaps.append({
                'type': 'MISSING_PRIMARY_KEY',
                'severity': 'CRITICAL',
                'table': table,
                'fix': f'Add primary key (id/uuid) to table: {table}',
            })
        if 'created_at' not in cols:
            gaps.append({
                'type': 'MISSING_TIMESTAMP',
                'severity': 'LOW',
                'table': table,
                'fix': f'Add created_at timestamp to table: {table}',
            })

    critical = sum(1 for g in gaps if g['severity'] == 'CRITICAL')
    high     = sum(1 for g in gaps if g['severity'] == 'HIGH')
    score    = max(0, 100 - critical * 30 - high * 10 - len(gaps) * 3)

    report = {
        'gate_pass':       critical == 0,
        'gaps':            gaps,
        'gap_count':       len(gaps),
        'sql_tables':      len(sql_tables),
        'model_tables':    len(model_tables),
        'integrity_score': score,
        'timestamp':       datetime.now().isoformat(),
    }
    (feature_dir / 'verify-data-integrity.json').write_text(
        json.dumps(report, indent=2, ensure_ascii=False), encoding='utf-8')
    return report


def main():
    fd = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd()
    if not fd.is_absolute(): fd = ROOT / fd
    r = run(fd)
    print(f'Data Integrity: {"[PASS]" if r["gate_pass"] else "[FAIL]"} | Score: {r["integrity_score"]}/100 | Gaps: {r["gap_count"]}')
    for g in r['gaps'][:5]: print(f'  [{g["severity"]}] {g["table"]}: {g["fix"][:70]}')
    sys.exit(0 if r['gate_pass'] else 1)

if __name__ == '__main__': main()
