"""Tests for design.validator — measurable design quality checks"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[2] / 'scripts'))

from run import contrast_ratio, check_contrast, check_spacing, check_components, validate


def test_contrast_ratio_white_on_dark():
    ratio = contrast_ratio('#ffffff', '#1f2937')
    assert ratio >= 4.5, f'Expected WCAG AA pass, got {ratio}'


def test_contrast_ratio_low():
    ratio = contrast_ratio('#cccccc', '#ffffff')
    assert ratio < 4.5, f'Expected WCAG AA fail, got {ratio}'


def test_check_contrast_no_css(tmp_path):
    """Returns default white/dark pair when no CSS files exist."""
    result = check_contrast(tmp_path)
    assert 'min_ratio' in result
    assert 'pass' in result
    assert result['min_ratio'] > 0


def test_check_spacing_no_css(tmp_path):
    """Returns 100% compliance when no CSS files exist."""
    result = check_spacing(tmp_path)
    assert result['compliance_pct'] == 100
    assert result['pass'] is True


def test_check_components_empty(tmp_path):
    """Returns 0 components when directory is empty."""
    result = check_components(tmp_path)
    assert result['count'] == 0
    assert result['pass'] is False


def test_check_components_with_files(tmp_path):
    """Detects .tsx component files."""
    comp_dir = tmp_path / 'code' / 'frontend' / 'components'
    comp_dir.mkdir(parents=True)
    for i in range(6):
        (comp_dir / f'Component{i}.tsx').write_text('export default () => null;')

    result = check_components(tmp_path)
    assert result['count'] == 6
    assert result['pass'] is True


def test_validate_produces_report(tmp_path):
    """validate() writes design-quality-report.json."""
    report = validate(tmp_path)
    assert (tmp_path / 'design-quality-report.json').exists()
    assert 'gate_pass' in report
    assert 'overall_score' in report
    assert 'enterprise' in report
