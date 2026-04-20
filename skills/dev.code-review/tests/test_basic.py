#!/usr/bin/env python3
"""Basic tests for dev.code-review skill."""
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "scripts"))
from run import (
    check_n_plus_one, check_hardcoded_secrets, check_sql_injection,
    check_race_conditions, check_missing_rate_limiting, run
)

CODE_N_PLUS_ONE = """
def get_users():
    users = db.query(User).all()
    for user in users:
        orders = db.query(Order).filter(Order.user_id == user.id).all()
    return users
"""

CODE_SECRET = """
password = "super_secret_123"
api_key = "sk-abc123def456ghi789"
"""

CODE_SQL_INJECT = """
def search(term):
    db.execute(f"SELECT * FROM users WHERE name = '{term}'")
"""

CODE_CLEAN = """
import os
from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI()

class UserCreate(BaseModel):
    email: str
    password: str

@app.get("/health")
def health():
    return {"status": "healthy"}
"""


def test_n_plus_one_detected():
    findings = check_n_plus_one(CODE_N_PLUS_ONE)
    assert any(f["severity"] == "CRITICAL" for f in findings), "N+1 not detected"
    print(f"[OK] N+1 detected: {len(findings)} findings")


def test_secret_detected():
    findings = check_hardcoded_secrets(CODE_SECRET)
    assert len(findings) > 0, "Secrets not detected"
    print(f"[OK] Secrets detected: {len(findings)} findings")


def test_sql_injection_detected():
    findings = check_sql_injection(CODE_SQL_INJECT)
    assert len(findings) > 0, "SQL injection not detected"
    print(f"[OK] SQL injection detected: {len(findings)} findings")


def test_clean_code_passes():
    with tempfile.TemporaryDirectory() as d:
        p = Path(d)
        backend = p / "code" / "backend"
        backend.mkdir(parents=True)
        (backend / "main.py").write_text(CODE_CLEAN, encoding="utf-8")
        report = run(p)
        assert report["gate_pass"], f"Clean code should pass: {report['findings']}"
        print(f"[OK] Clean code passes: score={report['score']}")


def test_no_code_passes():
    with tempfile.TemporaryDirectory() as d:
        report = run(Path(d))
        assert report["gate_pass"], "No code should pass (nothing to review)"
        print("[OK] No code returns gate_pass=True")


if __name__ == "__main__":
    test_n_plus_one_detected()
    test_secret_detected()
    test_sql_injection_detected()
    test_clean_code_passes()
    test_no_code_passes()
    print("ALL TESTS PASSED")
