#!/usr/bin/env python3
"""Basic tests for design.live-review skill."""
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "scripts"))
from run import run, _audit_file, _slop_grade

CSS_SLOP = """
.hero { background: linear-gradient(135deg, #667eea, #764ba2); }
.card { backdrop-filter: blur(10px); }
.text { color: #000000; font-size: 16px; }
"""

CSS_CLEAN = """
.hero { background: var(--color-surface); }
.card { box-shadow: var(--shadow-2); }
.text { color: var(--color-text); font-size: 1rem; }
"""

JSX_SLOP = """
<button style={{color: 'red'}}>Click</button>
<div style={{background: 'linear-gradient(red, blue)'}}>Hero</div>
"""


def test_slop_detected_in_css():
    with tempfile.NamedTemporaryFile(suffix=".css", mode="w", delete=False, encoding="utf-8") as f:
        f.write(CSS_SLOP)
        p = Path(f.name)
    slop, findings = _audit_file(p)
    assert slop >= 2, f"Expected >= 2 slop, got {slop}"
    print(f"[OK] CSS slop detected: {slop} patterns")
    p.unlink()


def test_clean_css_no_slop():
    with tempfile.NamedTemporaryFile(suffix=".css", mode="w", delete=False, encoding="utf-8") as f:
        f.write(CSS_CLEAN)
        p = Path(f.name)
    slop, findings = _audit_file(p)
    assert slop == 0, f"Expected 0 slop, got {slop}: {[f['message'] for f in findings]}"
    print(f"[OK] clean CSS: 0 slop patterns")
    p.unlink()


def test_slop_grade():
    assert _slop_grade(0) == "A"
    assert _slop_grade(1) == "A"
    assert _slop_grade(2) == "B"
    assert _slop_grade(4) == "C"
    assert _slop_grade(6) == "D"
    print("[OK] slop grades correct")


def test_no_frontend_passes():
    with tempfile.TemporaryDirectory() as d:
        r = run(Path(d))
        assert r["gate_pass"]
        assert r["slop_grade"] == "A"
        print("[OK] no frontend -> gate_pass=True")


def test_slop_frontend_fails():
    with tempfile.TemporaryDirectory() as d:
        p = Path(d)
        frontend = p / "code" / "frontend"
        frontend.mkdir(parents=True)
        (frontend / "App.css").write_text(CSS_SLOP * 3, encoding="utf-8")
        r = run(p)
        assert r["slop_count"] >= 2
        print(f"[OK] slop frontend: grade={r['slop_grade']}, count={r['slop_count']}")


if __name__ == "__main__":
    test_slop_detected_in_css()
    test_clean_css_no_slop()
    test_slop_grade()
    test_no_frontend_passes()
    test_slop_frontend_fails()
    print("ALL TESTS PASSED")
