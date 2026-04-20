#!/usr/bin/env python3
"""Basic test for docs.release-sync skill."""
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "scripts"))
from run import _sync_skill_counts, _mark_todos


def test_skill_count_sync():
    content = "We have 22/22 skills implemented and 22 skills total."
    result, updated = _sync_skill_counts(content, 35)
    assert updated, "Expected update"
    assert "35" in result, f"Expected 35 in result: {result}"
    print(f"[OK] skill count synced: {result[:60]}")


def test_todo_marking():
    content = "- [ ] Complete FEAT-0001-payment-system\n- [ ] Other task"
    result, updated = _mark_todos(content, "FEAT-0001-payment-system")
    assert updated, "Expected update"
    assert "[x]" in result, "Expected [x] marker"
    assert "- [ ] Other task" in result, "Other task should be unchanged"
    print(f"[OK] TODO marked: {result.splitlines()[0]}")


def test_no_change_when_current():
    content = "We have 35 skills implemented."
    result, updated = _sync_skill_counts(content, 35)
    assert not updated, "Should not update when count is current"
    print("[OK] no change when count is current")


if __name__ == "__main__":
    test_skill_count_sync()
    test_todo_marking()
    test_no_change_when_current()
    print("ALL TESTS PASSED")
