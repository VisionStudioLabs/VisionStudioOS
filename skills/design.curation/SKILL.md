# design.curation

**Version:** 1.0  
**Category:** Design Intelligence  
**Phase:** 3-stage curation pipeline

## Purpose

실제 디자인 큐레이션 데이터를 수집·분석해 design-loop.py의 벤치마크 가중치를 실측 데이터 기반으로 교체한다.

## Scripts

| 스크립트 | 역할 | Gate |
|---------|------|------|
| `oss-pattern-extractor.py` | GitHub API로 shadcn/Radix/MUI/Ant/Tailwind 컴포넌트 파싱 | 150개+ 패턴 |
| `dribbble-trend-fetcher.py` | Dribbble API v2 태그 빈도 분석 (fallback 내장) | 20개+ 태그 |
| `curation-integrator.py` | 두 소스 통합 → curation-index.json 생성 | gate_pass=true |

## Output

`.vision/data/curation-index.json` — design-loop.py stage2가 직접 읽는 단일 진실 원천

```json
{
  "benchmark_weights": { "gaming": {"shadcn_ui": 0.3, ...}, ... },
  "top_trends": [{"tag": "glassmorphism", "count": 2840}, ...],
  "domain_boost": { "gaming": 0.72, ... }
}
```

## Usage

```bash
# 최초 실행 (OSS 추출 + Dribbble fetch + 통합)
python skills/design.curation/scripts/curation-integrator.py --refresh

# 통합만 (기존 데이터 재사용)
python skills/design.curation/scripts/curation-integrator.py

# Dribbble 실시간 연동
export DRIBBBLE_ACCESS_TOKEN=<your_token>
python skills/design.curation/scripts/dribbble-trend-fetcher.py
```

## Integration

design-loop.py `stage2_benchmark_integration()` → `_load_curation_index()` → `curation-index.json`  
design-loop.py `stage3_ai_visual_optimization()` → `top_trends` → `latestTrends2026` 보강
