#!/usr/bin/env python3
"""Basic test for design.html skill."""
import json
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).parent.parent.parent.parent
sys.path.insert(0, str(ROOT / "skills" / "design.html" / "scripts"))
from run import run, _parse_design_md, _build_css, _build_jsx


def test_parse_design_md_defaults():
    tokens = _parse_design_md("")
    assert "color_primary" in tokens
    assert "font_body" in tokens
    assert "spacing_base" in tokens


def test_parse_design_md_extracts_color():
    md = "## Colors\nPrimary: #e50914 (Netflix red)"
    tokens = _parse_design_md(md)
    assert tokens["color_primary"] == "#e50914"


def test_parse_design_md_extracts_font():
    md = "Typography: 'Outfit' for body, 'Cormorant Garamond' for display"
    tokens = _parse_design_md(md)
    assert "Outfit" in tokens["font_body"]


def test_build_css_contains_required_vars():
    from run import _parse_design_md
    tokens = _parse_design_md("")
    css = _build_css(tokens, {})
    assert "--color-primary" in css
    assert "--font-body" in css
    assert "--space-md" in css
    assert "prefers-reduced-motion" in css
    assert "prefers-color-scheme: dark" in css


def test_build_jsx_contains_exports():
    from run import _parse_design_md
    tokens = _parse_design_md("")
    jsx = _build_jsx(tokens, {}, "test-feature")
    assert "export const tokens" in jsx
    assert "export function ThemeProvider" in jsx
    assert "export function ColorPalette" in jsx
    assert "export const meta" in jsx


def test_run_no_design_md():
    with tempfile.TemporaryDirectory() as tmp:
        feature_dir = Path(tmp)
        report = run(feature_dir)
        assert report["gate_pass"] is True
        assert (feature_dir / "design-html-report.json").exists()
        assert (feature_dir / "code" / "frontend" / "src" / "DesignSystem.jsx").exists()
        assert (feature_dir / "code" / "frontend" / "src" / "DesignSystem.css").exists()


def test_run_with_design_md():
    with tempfile.TemporaryDirectory() as tmp:
        feature_dir = Path(tmp)
        (feature_dir / "DESIGN.md").write_text(
            "## Design System\nPrimary: #0d9488\nTypography: 'DM Sans' for body\nAesthetic: trustworthy",
            encoding="utf-8"
        )
        report = run(feature_dir)
        assert report["gate_pass"] is True
        assert report["color_primary"] == "#0d9488"
        jsx = (feature_dir / "code" / "frontend" / "src" / "DesignSystem.jsx").read_text(encoding="utf-8")
        assert "DM Sans" in jsx


def test_run_with_consultation_report():
    with tempfile.TemporaryDirectory() as tmp:
        feature_dir = Path(tmp)
        (feature_dir / "design-consultation-report.json").write_text(
            json.dumps({"chosen_variant": {"name": "TEAL TRUST", "color": "oklch(45% 0.14 180)", "typography": "'Inter', sans-serif"}}),
            encoding="utf-8"
        )
        report = run(feature_dir)
        assert report["variant_used"] == "TEAL TRUST"
        assert "oklch" in report["color_primary"]


if __name__ == "__main__":
    tests = [
        test_parse_design_md_defaults,
        test_parse_design_md_extracts_color,
        test_parse_design_md_extracts_font,
        test_build_css_contains_required_vars,
        test_build_jsx_contains_exports,
        test_run_no_design_md,
        test_run_with_design_md,
        test_run_with_consultation_report,
    ]
    passed = failed = 0
    for t in tests:
        try:
            t()
            print(f"  [PASS] {t.__name__}")
            passed += 1
        except Exception as e:
            print(f"  [FAIL] {t.__name__}: {e}")
            failed += 1
    print(f"\n{passed}/{passed+failed} tests passed")
    sys.exit(0 if failed == 0 else 1)
