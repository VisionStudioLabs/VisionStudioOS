#!/usr/bin/env python3
"""
Vision OS - Unified Design System Validator
최신 트렌드 + 목적 기반 디자인 시스템 통합 검증
"""
from pathlib import Path
import json

# 2024-2026 최신 디자인 트렌드
DESIGN_TRENDS_2024 = {
    "glassmorphism": {"score": 10, "keywords": ["backdrop-filter", "blur", "rgba"]},
    "neumorphism": {"score": 8, "keywords": ["box-shadow", "inset", "soft"]},
    "gradient_mesh": {"score": 10, "keywords": ["linear-gradient", "radial-gradient", "conic-gradient"]},
    "micro_interactions": {"score": 10, "keywords": ["transition", "transform", "hover", "@keyframes"]},
    "dark_mode": {"score": 10, "keywords": ["#000", "dark", "rgba(0,0,0"]},
    "minimalism": {"score": 10, "keywords": ["clean", "simple", "white-space"]},
    "bold_typography": {"score": 10, "keywords": ["font-weight: 700", "font-weight: 800", "font-weight: 900"]},
    "3d_elements": {"score": 8, "keywords": ["perspective", "transform-style", "rotateX", "rotateY"]},
    "organic_shapes": {"score": 8, "keywords": ["border-radius", "clip-path", "path"]},
    "accessibility": {"score": 10, "keywords": ["aria-", "role=", "focus", "contrast"]}
}

def validate_design_system(html_file):
    """통합 디자인 시스템 검증"""
    if not Path(html_file).exists():
        return None
    
    content = Path(html_file).read_text(encoding='utf-8')
    
    results = {
        "file": html_file,
        "trends": {},
        "vision_tokens": {},
        "intent_match": {},
        "overall_score": 0
    }
    
    # 1. 최신 트렌드 검증 (40점)
    trend_score = 0
    for trend, data in DESIGN_TRENDS_2024.items():
        matched = sum(1 for keyword in data["keywords"] if keyword in content)
        if matched > 0:
            score = min(data["score"], matched * 3)
            trend_score += score
            results["trends"][trend] = {"matched": matched, "score": score}
    
    results["trends"]["total"] = min(40, trend_score)
    
    # 2. Vision Design Tokens 검증 (30점)
    token_checks = {
        "golden_ratio": ["1.618", "Golden Ratio"],
        "hsl_colors": ["hsl("],
        "spacing_system": ["space-", "gap-", "padding"],
        "typography_scale": ["text-xs", "text-sm", "text-base", "text-lg"],
        "shadow_system": ["shadow-xs", "shadow-sm", "shadow-md"]
    }
    
    token_score = 0
    for check, keywords in token_checks.items():
        if any(keyword in content for keyword in keywords):
            token_score += 6
            results["vision_tokens"][check] = True
    
    results["vision_tokens"]["total"] = token_score
    
    # 3. 목적 기반 최적화 검증 (30점)
    intent_score = 0
    
    # Financial Trading 특화
    if any(word in content.lower() for word in ["trading", "market", "portfolio"]):
        if "monospace" in content.lower():
            intent_score += 10
        if "real-time" in content.lower() or "latency" in content.lower():
            intent_score += 10
        if "grid-cols-4" in content or "high density" in content.lower():
            intent_score += 10
    
    # Luxury E-commerce 특화
    elif any(word in content.lower() for word in ["luxury", "premium", "exclusive"]):
        if "Playfair" in content or "serif" in content:
            intent_score += 10
        if "elegant" in content.lower() or "sophisticated" in content.lower():
            intent_score += 10
        if "gold" in content.lower() or "#D4AF37" in content:
            intent_score += 10
    
    results["intent_match"]["total"] = intent_score
    
    # 전체 점수 계산
    results["overall_score"] = results["trends"]["total"] + results["vision_tokens"]["total"] + results["intent_match"]["total"]
    
    # 등급 산정
    score = results["overall_score"]
    if score >= 95:
        results["grade"] = "WORLD-CLASS"
    elif score >= 85:
        results["grade"] = "EXCELLENT"
    elif score >= 75:
        results["grade"] = "VERY GOOD"
    elif score >= 65:
        results["grade"] = "GOOD"
    else:
        results["grade"] = "NEEDS IMPROVEMENT"
    
    return results

def generate_report(results):
    """검증 리포트 생성"""
    print("=" * 70)
    print("VISION OS - UNIFIED DESIGN SYSTEM VALIDATION")
    print("=" * 70)
    print(f"\n[FILE] {Path(results['file']).name}")
    print("-" * 70)
    
    # 1. 최신 트렌드
    print(f"\n[1] DESIGN TRENDS 2024-2026: {results['trends']['total']}/40")
    for trend, data in results["trends"].items():
        if trend != "total" and data.get("score", 0) > 0:
            print(f"  [OK] {trend.replace('_', ' ').title()}: {data['score']} points")
    
    # 2. Vision Tokens
    print(f"\n[2] VISION DESIGN TOKENS: {results['vision_tokens']['total']}/30")
    for token, matched in results["vision_tokens"].items():
        if token != "total" and matched:
            print(f"  [OK] {token.replace('_', ' ').title()}")
    
    # 3. 목적 기반
    print(f"\n[3] INTENT-BASED OPTIMIZATION: {results['intent_match']['total']}/30")
    if results['intent_match']['total'] > 0:
        print(f"  [OK] Purpose-optimized design")
    
    # 전체 점수
    print(f"\n{'=' * 70}")
    print(f"OVERALL SCORE: {results['overall_score']}/100")
    print(f"GRADE: {results['grade']}")
    print(f"{'=' * 70}")
    
    # 개선 제안
    if results['overall_score'] < 95:
        print(f"\n[RECOMMENDATIONS]")
        if results['trends']['total'] < 35:
            print("  - Apply more 2024-2026 design trends")
        if results['vision_tokens']['total'] < 25:
            print("  - Use Vision Design System tokens")
        if results['intent_match']['total'] < 25:
            print("  - Optimize for specific purpose/intent")
    
    return results

def main():
    print("\n" + "=" * 70)
    print("VISION OS DESIGN SYSTEM VALIDATOR")
    print("Latest Trends + Purpose-Based + Vision Tokens")
    print("=" * 70)
    
    # 검증할 파일들
    files = [
        "features/FEAT-FIN-DASHBOARD/trading-dashboard-elite.html",
        "vision-luxury-store-optimized.html"
    ]
    
    all_results = []
    
    for file in files:
        if Path(file).exists():
            results = validate_design_system(file)
            if results:
                generate_report(results)
                all_results.append(results)
                print("\n")
    
    # 전체 요약
    if all_results:
        avg_score = sum(r['overall_score'] for r in all_results) / len(all_results)
        print("=" * 70)
        print(f"AVERAGE SCORE: {avg_score:.1f}/100")
        print("=" * 70)
    
    # JSON 저장
    output = {
        "validation_date": "2026-02-09",
        "results": all_results,
        "average_score": avg_score if all_results else 0
    }
    
    Path(".vision/runs/design-validation-result.json").parent.mkdir(parents=True, exist_ok=True)
    Path(".vision/runs/design-validation-result.json").write_text(json.dumps(output, indent=2), encoding='utf-8')
    
    print(f"\n[SAVED] .vision/runs/design-validation-result.json")

if __name__ == "__main__":
    main()
