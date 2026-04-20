#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ai.model-benchmark -- Cross-model performance tracking.
gstack gstack-model-benchmark equivalent.

Tracks which AI model performs best per task type.
Saves baselines to knowledge.json for automatic model routing.
Does NOT make actual API calls -- tracks results from pipeline execution.
"""
import json
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).parent.parent.parent.parent
KNOWLEDGE_FILE = ROOT / '.vision' / 'learn' / 'knowledge.json'

# ── 모델 성능 기준 (Vision OS 기본값) ────────────────────────────────────────
_DEFAULT_MODEL_SCORES = {
    'claude-3-5-sonnet': {
        'design':   9.2,  # OKLCH, 5차원 디자인 스코어링
        'code':     9.0,  # FastAPI, React 코드 품질
        'test':     8.8,  # 테스트 커버리지 달성
        'security': 9.1,  # OWASP + STRIDE 분석
        'general':  9.0,
    },
    'claude-3-opus': {
        'design':   8.8,
        'code':     8.5,
        'test':     8.3,
        'security': 9.3,  # 보안 분석 강점
        'general':  8.7,
    },
    'gpt-4o': {
        'design':   8.5,
        'code':     8.7,
        'test':     8.5,
        'security': 8.4,
        'general':  8.5,
    },
    'gemini-1.5-pro': {
        'design':   8.0,
        'code':     8.2,
        'test':     8.0,
        'security': 7.8,
        'general':  8.0,
    },
}

_TASK_TYPES = ['design', 'code', 'test', 'security', 'general']


def _load(path: Path) -> dict:
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text(encoding='utf-8', errors='replace'))
    except Exception:
        return {}


def _get_best_model(task_type: str, knowledge: dict) -> str:
    """현재 knowledge.json 기반으로 최적 모델 추천."""
    model_perf = knowledge.get('model_performance', _DEFAULT_MODEL_SCORES)
    best_model = 'claude-3-5-sonnet'
    best_score = 0
    for model, scores in model_perf.items():
        score = scores.get(task_type, scores.get('general', 0))
        if score > best_score:
            best_score = score
            best_model = model
    return best_model


def _update_model_performance(knowledge: dict, pipeline_report: dict) -> dict:
    """파이프라인 실행 결과로 모델 성능 업데이트."""
    scores = pipeline_report.get('scores', {})
    model_perf = knowledge.setdefault('model_performance', {})

    # 현재 사용 중인 모델 (Vision OS 기본: claude-3-5-sonnet)
    current_model = 'claude-3-5-sonnet'

    if current_model not in model_perf:
        model_perf[current_model] = dict(_DEFAULT_MODEL_SCORES[current_model])

    # 실제 파이프라인 점수로 업데이트 (지수 이동 평균)
    alpha = 0.1  # 학습률
    mp = model_perf[current_model]

    if scores.get('design'):
        mp['design'] = round(mp['design'] * (1 - alpha) + scores['design'] / 10 * alpha, 2)
    if scores.get('prd'):
        mp['code'] = round(mp['code'] * (1 - alpha) + scores['prd'] / 10 * alpha, 2)
    if scores.get('coverage'):
        mp['test'] = round(mp['test'] * (1 - alpha) + scores['coverage'] / 100 * 10 * alpha, 2)
    if scores.get('security'):
        mp['security'] = round(mp['security'] * (1 - alpha) + scores['security'] / 10 * alpha, 2)

    return knowledge


def run(feature_dir: Path) -> dict:
    knowledge = _load(KNOWLEDGE_FILE)
    pipe_report = _load(feature_dir / 'pipeline-report.json')

    # 파이프라인 결과로 모델 성능 업데이트
    if pipe_report:
        knowledge = _update_model_performance(knowledge, pipe_report)
        KNOWLEDGE_FILE.parent.mkdir(parents=True, exist_ok=True)
        KNOWLEDGE_FILE.write_text(
            json.dumps(knowledge, indent=2, ensure_ascii=False), encoding='utf-8'
        )

    # 각 태스크별 최적 모델 추천
    recommendations = {}
    for task in _TASK_TYPES:
        best = _get_best_model(task, knowledge)
        model_perf = knowledge.get('model_performance', _DEFAULT_MODEL_SCORES)
        score = model_perf.get(best, {}).get(task, 0)
        recommendations[task] = {'model': best, 'score': score}

    # 모델 성능 요약
    model_perf = knowledge.get('model_performance', _DEFAULT_MODEL_SCORES)
    model_summary = {}
    for model, scores in model_perf.items():
        avg = round(sum(scores.values()) / len(scores), 2)
        model_summary[model] = {'avg_score': avg, 'scores': scores}

    report = {
        'gate_pass':       True,  # benchmark never blocks
        'recommendations': recommendations,
        'model_summary':   model_summary,
        'best_overall':    max(model_summary, key=lambda m: model_summary[m]['avg_score']),
        'timestamp':       datetime.now().isoformat(),
    }

    (feature_dir / 'model-benchmark-report.json').write_text(
        json.dumps(report, indent=2, ensure_ascii=False), encoding='utf-8'
    )
    return report


def main():
    feature_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd()
    if not feature_dir.is_absolute():
        feature_dir = ROOT / feature_dir

    report = run(feature_dir)
    print(f'Model Benchmark: [PASS] | Best overall: {report["best_overall"]}')
    print(f'\n  Recommendations by task:')
    for task, rec in report['recommendations'].items():
        print(f'  {task:<12} -> {rec["model"]:<25} (score: {rec["score"]:.1f}/10)')
    sys.exit(0)


if __name__ == '__main__':
    main()
