"""Tests for design.curation — curation-integrator integration"""
import json
import sys
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).parents[4]
sys.path.insert(0, str(Path(__file__).parents[2] / 'scripts'))


def test_integrate_with_missing_data(tmp_path):
    """integrate() handles missing OSS/Dribbble data gracefully."""
    from curation_integrator import integrate, DATA_DIR, OUTPUT
    import curation_integrator as ci

    # Redirect output to tmp_path
    ci.DATA_DIR = tmp_path
    ci.OSS_FILE = tmp_path / 'oss-patterns.json'
    ci.DRIBBBLE_FILE = tmp_path / 'dribbble-trends.json'
    ci.OUTPUT = tmp_path / 'curation-index.json'

    result = ci.integrate(refresh=False)

    assert isinstance(result, dict)
    assert 'meta' in result
    assert 'benchmark_weights' in result
    assert (tmp_path / 'curation-index.json').exists()


def test_integrate_gate_pass(tmp_path):
    """gate_pass=True when OSS patterns >= 150 and Dribbble tags >= 20."""
    import curation_integrator as ci

    ci.DATA_DIR = tmp_path
    ci.OSS_FILE = tmp_path / 'oss-patterns.json'
    ci.DRIBBBLE_FILE = tmp_path / 'dribbble-trends.json'
    ci.OUTPUT = tmp_path / 'curation-index.json'

    oss_data = {'meta': {'total_patterns': 185}, 'patterns': {}}
    dribbble_data = {'tags': {f'tag{i}': {'count': i} for i in range(25)}, 'domain_weights': {}}
    ci.OSS_FILE.write_text(json.dumps(oss_data), encoding='utf-8')
    ci.DRIBBBLE_FILE.write_text(json.dumps(dribbble_data), encoding='utf-8')

    result = ci.integrate(refresh=False)
    assert result['meta']['gate_pass'] is True


def test_integrate_gate_fail(tmp_path):
    """gate_pass=False when data is insufficient."""
    import curation_integrator as ci

    ci.DATA_DIR = tmp_path
    ci.OSS_FILE = tmp_path / 'oss-patterns.json'
    ci.DRIBBBLE_FILE = tmp_path / 'dribbble-trends.json'
    ci.OUTPUT = tmp_path / 'curation-index.json'

    oss_data = {'meta': {'total_patterns': 10}, 'patterns': {}}
    dribbble_data = {'tags': {'tag1': {'count': 1}}, 'domain_weights': {}}
    ci.OSS_FILE.write_text(json.dumps(oss_data), encoding='utf-8')
    ci.DRIBBBLE_FILE.write_text(json.dumps(dribbble_data), encoding='utf-8')

    result = ci.integrate(refresh=False)
    assert result['meta']['gate_pass'] is False
