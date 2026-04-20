#!/usr/bin/env python3
"""Basic tests for ops.guard skill."""
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "scripts"))
from run import check_command, check_file_edit, set_freeze, clear_freeze, _is_whitelisted


def test_dangerous_rm_detected():
    warnings = check_command("rm -rf /var/data")
    assert warnings, "rm -rf should be flagged"
    print(f"[OK] rm -rf detected: {warnings[0]['warning']}")


def test_drop_table_detected():
    warnings = check_command("DROP TABLE users;")
    assert warnings, "DROP TABLE should be flagged"
    print(f"[OK] DROP TABLE detected: {warnings[0]['warning']}")


def test_force_push_detected():
    warnings = check_command("git push --force origin main")
    assert warnings, "force push should be flagged"
    print(f"[OK] force push detected: {warnings[0]['warning']}")


def test_whitelist_node_modules():
    warnings = check_command("rm -rf node_modules")
    assert not warnings, f"node_modules cleanup should be whitelisted: {warnings}"
    print("[OK] rm -rf node_modules is whitelisted")


def test_whitelist_pycache():
    warnings = check_command("rm -rf __pycache__")
    assert not warnings, f"__pycache__ cleanup should be whitelisted: {warnings}"
    print("[OK] rm -rf __pycache__ is whitelisted")


def test_safe_command():
    warnings = check_command("python -m pytest tests/")
    assert not warnings, f"pytest should be safe: {warnings}"
    print("[OK] pytest is safe")


def test_freeze_boundary():
    with tempfile.TemporaryDirectory() as d:
        boundary = str(Path(d) / "src" / "billing")
        set_freeze(boundary)
        # File inside boundary
        result = check_file_edit(str(Path(d) / "src" / "billing" / "service.py"))
        assert result["allowed"], "File inside boundary should be allowed"
        # File outside boundary
        result = check_file_edit(str(Path(d) / "src" / "auth" / "middleware.py"))
        assert not result["allowed"], "File outside boundary should be blocked"
        clear_freeze()
        print("[OK] freeze boundary works correctly")


if __name__ == "__main__":
    test_dangerous_rm_detected()
    test_drop_table_detected()
    test_force_push_detected()
    test_whitelist_node_modules()
    test_whitelist_pycache()
    test_safe_command()
    test_freeze_boundary()
    print("ALL TESTS PASSED")
