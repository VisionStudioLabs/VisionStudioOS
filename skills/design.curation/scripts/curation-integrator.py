#!/usr/bin/env python3
"""
Design Curation Integrator — Phase 3
oss-patterns.json + dribbble-trends.json → design-loop.py stage2 벤치마크 가중치 갱신
.vision/data/curation-index.json 생성 (단일 진실 원천)

실행: python curation-integrator.py [--refresh]
  --refresh: OSS 추출 + Dribbble fetch 재실행 후 통합
"""

import json
import sys
import time
from pathlib import Path

DATA_DIR = Path(__file__).parents[3] / '.vision' / 'data'
OSS_FILE = DATA_DIR / 'oss-patterns.json'
DRIBBBLE_FILE = DATA_DIR / 'dribbble-trends.json'
OUTPUT = DATA_DIR / 'curation-index.json'


# design-loop.py stage2 domain_benchmarks 키와 동일한 도메인 목록
DOMAINS = ['gaming', 'social_media', 'ecommerce', 'payment', 'supply_chain', 'iot', 'video_streaming']

# OSS 라이브러리 → 도메인 관련도 매핑
OSS_DOMAIN_RELEVANCE = {
    'shadcn_ui':    {'general': 1.0, 'ecommerce': 0.8, 'social_media': 0.7, 'payment': 0.8},
    'radix_ui':     {'general': 1.0, 'accessibility_boost': 1.0},
    'material_ui':  {'general': 0.9, 'supply_chain': 0.8, 'iot': 0.7},
    'ant_design':   {'supply_chain': 1.0, 'iot': 0.9, 'payment': 0.8, 'general': 0.7},
    'tailwind_ui':  {'general': 1.0, 'ecommerce': 0.9, 'social_media': 0.8},
}

# OSS 카테고리 → design-loop 5차원 매핑
OSS_TO_DIMENSION = {
    'spacing':       'foundation',
    'color':         'foundation',
    'typography':    'foundation',
    'border':        'foundation',
    'shadow':        'foundation',
    'accessibility': 'intent_benchmark',
    'animation':     'latest_trends',
    'layout':        'foundation',
}


def _load_json(path: Path) -> dict:
    if path.exists():
        try:
            return json.loads(path.read_text(encoding='utf-8'))
        except Exception:
            pass
    return {}


def _oss_dimension_scores(oss_data: dict) -> dict[str, dict[str, int]]:
    """OSS 패턴에서 5차원별 토큰 수 집계 (라이브러리별)"""
    scores: dict[str, dict[str, int]] = {}
    for lib, components in oss_data.get('patterns', {}).items():
        dim_counts: dict[str, int] = {d: 0 for d in set(OSS_TO_DIMENSION.values())}
        for comp_data in components.values():
            for cat, tokens in comp_data.get('categories', {}).items():
                dim = OSS_TO_DIMENSION.get(cat, 'intent_benchmark')
                dim_counts[dim] = dim_counts.get(dim, 0) + len(tokens)
        scores[lib] = dim_counts
    return scores


def _dribbble_domain_boost(dribbble_data: dict) -> dict[str, float]:
    """Dribbble 도메인 가중치에서 도메인별 부스트 점수 (0~1)"""
    domain_weights = dribbble_data.get('domain_weights', {})
    boost = {}
    for domain in DOMAINS:
        weights = domain_weights.get(domain, {})
        if weights:
            boost[domain] = round(sum(weights.values()) / len(weights), 3)
        else:
            boost[domain] = 0.5  # fallback
    return boost


def _build_benchmark_weights(oss_scores: dict, dribbble_boost: dict) -> dict[str, dict]:
    """
    stage2 domain_benchmarks 교체용 가중치 생성
    형식: {domain: {site_name: weight, ...}}
    """
    # OSS 라이브러리를 "사이트"로 취급, 도메인 관련도 × Dribbble 부스트
    benchmark_weights: dict[str, dict[str, float]] = {}

    for domain in DOMAINS:
        domain_bw: dict[str, float] = {}
        for lib, relevance_map in OSS_DOMAIN_RELEVANCE.items():
            relevance = relevance_map.get(domain, relevance_map.get('general', 0.3))
            boost = dribbble_boost.get(domain, 0.5)
            weight = round(relevance * boost, 3)
            if weight > 0.1:
                domain_bw[lib] = weight

        # 가중치 합이 1.0이 되도록 정규화
        total = sum(domain_bw.values())
        if total > 0:
            benchmark_weights[domain] = {k: round(v / total, 3) for k, v in domain_bw.items()}

    return benchmark_weights


def _top_trends(dribbble_data: dict, n: int = 10) -> list[dict]:
    """Dribbble 태그에서 상위 n개 트렌드 추출"""
    tags = dribbble_data.get('tags', {})
    sorted_tags = sorted(tags.items(), key=lambda x: x[1].get('count', 0), reverse=True)
    return [{'tag': tag, **data} for tag, data in sorted_tags[:n]]


def integrate(refresh: bool = False) -> dict:
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    if refresh:
        print('  [REFRESH] Running OSS extractor...')
        import subprocess, sys as _sys
        extractor = Path(__file__).parent / 'oss-pattern-extractor.py'
        fetcher = Path(__file__).parent / 'dribbble-trend-fetcher.py'
        subprocess.run([_sys.executable, str(extractor)], check=False)
        subprocess.run([_sys.executable, str(fetcher)], check=False)

    oss_data = _load_json(OSS_FILE)
    dribbble_data = _load_json(DRIBBBLE_FILE)

    if not oss_data:
        print('  [WARN] oss-patterns.json not found — run oss-pattern-extractor.py first')
    if not dribbble_data:
        print('  [WARN] dribbble-trends.json not found — run dribbble-trend-fetcher.py first')

    oss_scores = _oss_dimension_scores(oss_data)
    dribbble_boost = _dribbble_domain_boost(dribbble_data)
    benchmark_weights = _build_benchmark_weights(oss_scores, dribbble_boost)
    top_trends = _top_trends(dribbble_data)

    # OSS 전체 패턴 수
    total_oss_patterns = oss_data.get('meta', {}).get('total_patterns', 0)

    index = {
        'meta': {
            'generated_at': time.strftime('%Y-%m-%d %H:%M:%S'),
            'oss_total_patterns': total_oss_patterns,
            'dribbble_tags': len(dribbble_data.get('tags', {})),
            'dribbble_source': dribbble_data.get('source', 'unknown'),
            'gate_pass': total_oss_patterns >= 150 and len(dribbble_data.get('tags', {})) >= 20,
        },
        # design-loop.py stage2에서 직접 읽는 키
        'benchmark_weights': benchmark_weights,
        # stage3 historicalTrends/latestTrends 보강용
        'top_trends': top_trends,
        # stage5 intent_benchmark 차원 보강용
        'oss_dimension_scores': oss_scores,
        # 도메인별 Dribbble 부스트
        'domain_boost': dribbble_boost,
    }

    OUTPUT.write_text(json.dumps(index, indent=2, ensure_ascii=False))

    gate = index['meta']['gate_pass']
    print(f'  [RESULT] OSS patterns: {total_oss_patterns}, Dribbble tags: {len(dribbble_data.get("tags", {}))}')
    print(f'  [GATE]   {"PASS" if gate else "FAIL"}')
    print(f'  [SAVED]  {OUTPUT}')
    return index


if __name__ == '__main__':
    print('=' * 50)
    print('Design Curation Integrator - Phase 3')
    print('=' * 50)
    refresh = '--refresh' in sys.argv
    integrate(refresh=refresh)
