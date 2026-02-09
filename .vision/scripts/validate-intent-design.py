#!/usr/bin/env python3
"""
Intent-Based Design System Generator
목적에 맞는 최적의 디자인 시스템 자동 생성 및 검증
"""
import json
from pathlib import Path

# 목적별 최적 디자인 시스템 매핑
DESIGN_SYSTEMS = {
    "financial_trading": {
        "name": "Professional Terminal",
        "inspiration": ["Bloomberg Terminal", "Robinhood", "Interactive Brokers"],
        "characteristics": {
            "density": "high",  # 정보 밀도
            "trust": "critical",  # 신뢰도
            "speed": "real-time",  # 속도
            "precision": "exact"  # 정확성
        },
        "design_tokens": {
            "colors": {
                "background": "#000000",
                "surface": "rgba(255,255,255,0.02)",
                "primary": "#3b82f6",
                "success": "#22c55e",
                "danger": "#ef4444"
            },
            "typography": {
                "family": "Inter, monospace",
                "weights": [400, 600, 800],
                "sizes": {"metric": "3rem", "heading": "2rem", "body": "1rem"}
            },
            "effects": ["glassmorphism", "glow", "gradient"],
            "animations": ["smooth", "subtle", "fast"]
        },
        "score_weight": {
            "data_clarity": 30,
            "performance": 25,
            "trust_signals": 20,
            "visual_hierarchy": 15,
            "accessibility": 10
        }
    },
    "ecommerce_luxury": {
        "name": "Luxury Retail",
        "inspiration": ["Apple", "Tesla", "Stripe"],
        "characteristics": {
            "density": "low",
            "trust": "high",
            "speed": "smooth",
            "precision": "aesthetic"
        },
        "design_tokens": {
            "colors": {
                "background": "#ffffff",
                "surface": "#f9fafb",
                "primary": "#000000",
                "accent": "#d4af37"
            },
            "typography": {
                "family": "Playfair Display, serif",
                "weights": [400, 600, 700],
                "sizes": {"hero": "4rem", "heading": "2.5rem", "body": "1.125rem"}
            },
            "effects": ["subtle-shadow", "elegant-transition", "minimal"],
            "animations": ["slow", "elegant", "refined"]
        },
        "score_weight": {
            "aesthetic_quality": 35,
            "brand_consistency": 25,
            "user_experience": 20,
            "visual_hierarchy": 15,
            "accessibility": 5
        }
    },
    "saas_dashboard": {
        "name": "Modern SaaS",
        "inspiration": ["Linear", "Vercel", "Notion"],
        "characteristics": {
            "density": "medium",
            "trust": "high",
            "speed": "instant",
            "precision": "functional"
        },
        "design_tokens": {
            "colors": {
                "background": "#fafafa",
                "surface": "#ffffff",
                "primary": "#0070f3",
                "border": "#e5e7eb"
            },
            "typography": {
                "family": "Inter, system-ui",
                "weights": [400, 500, 600],
                "sizes": {"heading": "1.5rem", "body": "0.875rem"}
            },
            "effects": ["clean", "minimal", "functional"],
            "animations": ["instant", "micro", "purposeful"]
        },
        "score_weight": {
            "usability": 30,
            "clarity": 25,
            "efficiency": 20,
            "consistency": 15,
            "accessibility": 10
        }
    },
    "social_media": {
        "name": "Social Engagement",
        "inspiration": ["Instagram", "TikTok", "Twitter"],
        "characteristics": {
            "density": "medium",
            "trust": "medium",
            "speed": "instant",
            "precision": "engaging"
        },
        "design_tokens": {
            "colors": {
                "background": "#ffffff",
                "surface": "#f8f9fa",
                "primary": "#1da1f2",
                "vibrant": ["#e1306c", "#833ab4", "#fd1d1d"]
            },
            "typography": {
                "family": "system-ui, sans-serif",
                "weights": [400, 600, 700],
                "sizes": {"heading": "1.75rem", "body": "1rem"}
            },
            "effects": ["vibrant", "playful", "dynamic"],
            "animations": ["bouncy", "attention", "fun"]
        },
        "score_weight": {
            "engagement": 35,
            "visual_appeal": 25,
            "usability": 20,
            "performance": 15,
            "accessibility": 5
        }
    }
}

def analyze_intent(feature_spec_path):
    """기획 의도 분석"""
    if not Path(feature_spec_path).exists():
        return None
    
    content = Path(feature_spec_path).read_text(encoding='utf-8').lower()
    
    # 키워드 기반 의도 분석
    if any(word in content for word in ["trading", "financial", "market", "portfolio"]):
        return "financial_trading"
    elif any(word in content for word in ["luxury", "premium", "ecommerce", "shopping"]):
        return "ecommerce_luxury"
    elif any(word in content for word in ["dashboard", "saas", "analytics", "metrics"]):
        return "saas_dashboard"
    elif any(word in content for word in ["social", "feed", "post", "community"]):
        return "social_media"
    
    return "saas_dashboard"  # default

def validate_design_quality(html_file, intent):
    """목적별 디자인 품질 검증"""
    if not Path(html_file).exists():
        return {"score": 0, "grade": "NONE", "checks": []}
    
    content = Path(html_file).read_text(encoding='utf-8')
    design_system = DESIGN_SYSTEMS[intent]
    weights = design_system["score_weight"]
    
    scores = {}
    checks = []
    
    # 1. Typography
    font_family = design_system["design_tokens"]["typography"]["family"]
    if font_family.split(',')[0].strip() in content:
        scores["typography"] = 100
        checks.append(f"[OK] Optimal font: {font_family.split(',')[0]}")
    else:
        scores["typography"] = 60
        checks.append(f"[WARN] Font not optimal for {intent}")
    
    # 2. Color System
    colors = design_system["design_tokens"]["colors"]
    color_match = sum(1 for color in colors.values() if str(color) in content)
    scores["colors"] = min(100, color_match * 25)
    if scores["colors"] >= 75:
        checks.append("[OK] Color system matches intent")
    
    # 3. Effects
    effects = design_system["design_tokens"]["effects"]
    effect_count = sum(1 for effect in effects if effect.replace('-', ' ') in content.lower())
    scores["effects"] = min(100, effect_count * 33)
    if scores["effects"] >= 66:
        checks.append("[OK] Visual effects appropriate")
    
    # 4. Animations
    animations = design_system["design_tokens"]["animations"]
    if any(anim in content.lower() for anim in animations):
        scores["animations"] = 100
        checks.append("[OK] Animation style matches")
    else:
        scores["animations"] = 50
    
    # 5. Layout Density
    density = design_system["characteristics"]["density"]
    if density == "high" and "grid-cols-4" in content:
        scores["density"] = 100
        checks.append("[OK] High information density")
    elif density == "medium" and "grid-cols-3" in content:
        scores["density"] = 100
        checks.append("[OK] Medium information density")
    elif density == "low" and "grid-cols-2" in content:
        scores["density"] = 100
        checks.append("[OK] Low information density")
    else:
        scores["density"] = 70
    
    # 6. Trust Signals
    trust = design_system["characteristics"]["trust"]
    trust_indicators = ["status", "verified", "secure", "encrypted", "compliant"]
    trust_count = sum(1 for indicator in trust_indicators if indicator in content.lower())
    scores["trust"] = min(100, trust_count * 20)
    if scores["trust"] >= 60:
        checks.append("[OK] Trust signals present")
    
    # Calculate weighted score
    total_score = sum(scores.values()) / len(scores)
    
    # Grade
    if total_score >= 95:
        grade = "WORLD-CLASS"
    elif total_score >= 85:
        grade = "EXCELLENT"
    elif total_score >= 75:
        grade = "GOOD"
    else:
        grade = "NEEDS IMPROVEMENT"
    
    return {
        "intent": intent,
        "design_system": design_system["name"],
        "inspiration": design_system["inspiration"],
        "score": round(total_score, 1),
        "grade": grade,
        "scores": scores,
        "checks": checks
    }

def generate_design_recommendations(result):
    """개선 제안 생성"""
    recommendations = []
    
    if result["scores"].get("typography", 0) < 80:
        recommendations.append(f"Use {DESIGN_SYSTEMS[result['intent']]['design_tokens']['typography']['family']}")
    
    if result["scores"].get("colors", 0) < 80:
        recommendations.append("Align color palette with design system")
    
    if result["scores"].get("effects", 0) < 80:
        effects = DESIGN_SYSTEMS[result['intent']]['design_tokens']['effects']
        recommendations.append(f"Add effects: {', '.join(effects)}")
    
    if result["scores"].get("trust", 0) < 60:
        recommendations.append("Add trust signals (status indicators, security badges)")
    
    return recommendations

def main():
    print("=" * 70)
    print("INTENT-BASED DESIGN SYSTEM VALIDATOR")
    print("=" * 70)
    
    # Analyze Phase 5.1 Financial Trading Platform
    intent = "financial_trading"
    print(f"\n[INTENT] {intent}")
    print(f"[SYSTEM] {DESIGN_SYSTEMS[intent]['name']}")
    print(f"[INSPIRATION] {', '.join(DESIGN_SYSTEMS[intent]['inspiration'])}")
    print("-" * 70)
    
    # Validate designs
    designs = [
        ("Elite", "features/FEAT-FIN-DASHBOARD/trading-dashboard-elite.html"),
        ("Premium", "features/FEAT-FIN-DASHBOARD/trading-dashboard-premium.html")
    ]
    
    for name, file in designs:
        if not Path(file).exists():
            continue
        
        print(f"\n[DESIGN] {name}")
        result = validate_design_quality(file, intent)
        
        for check in result["checks"]:
            print(f"  {check}")
        
        print(f"\n  SCORE: {result['score']}%")
        print(f"  GRADE: {result['grade']}")
        
        if result["score"] < 95:
            recs = generate_design_recommendations(result)
            if recs:
                print(f"\n  [RECOMMENDATIONS]")
                for rec in recs:
                    print(f"    - {rec}")
        
        print("-" * 70)
    
    print("\n" + "=" * 70)
    print("VALIDATION COMPLETE")
    print("=" * 70)

if __name__ == "__main__":
    main()
