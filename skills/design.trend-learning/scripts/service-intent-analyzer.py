#!/usr/bin/env python3
"""
Vision OS 서비스 기획의도 기반 동적 디자인 시스템
2026년 UI/UX 트렌드 자동 분석 및 적용
"""

import json
import re
from datetime import datetime
from typing import Dict, List, Any

class ServiceIntentAnalyzer:
    def __init__(self):
        self.trend_2026 = {
            "analog_mood": {
                "keywords": ["손맛", "아날로그", "종이질감", "손그림", "따뜻한", "친근함", "진정성"],
                "elements": ["paper_texture", "hand_drawn", "irregular_lines", "warm_spacing"]
            },
            "anti_design": {
                "keywords": ["불완전함", "파괴감", "삐딱한", "불규칙", "브루탈리즘", "Z세대"],
                "elements": ["intentional_asymmetry", "bold_contrast", "broken_grid", "collage_style"]
            },
            "tactile_texture": {
                "keywords": ["텍스처", "질감", "만져지는", "촉감", "몰입감", "실재감"],
                "elements": ["leather_texture", "glass_morphism", "fabric_feel", "depth_layers"]
            },
            "high_saturation": {
                "keywords": ["고채도", "시선집중", "에너지", "활기", "강렬한", "도파민"],
                "elements": ["neon_colors", "vibrant_gradients", "attention_grabbing", "energetic_palette"]
            },
            "micro_motion": {
                "keywords": ["마이크로모션", "인터랙션", "반응", "피드백", "연속성", "브랜드시그니처"],
                "elements": ["subtle_animations", "state_feedback", "brand_personality", "accessibility_motion"]
            }
        }
    
    def analyze_service_intent(self, service_description: str) -> Dict[str, Any]:
        """서비스 기획의도 분석"""
        intent_analysis = {
            "core_purpose": self._extract_core_purpose(service_description),
            "target_emotion": self._analyze_target_emotion(service_description),
            "user_journey": self._analyze_user_journey(service_description),
            "brand_personality": self._extract_brand_personality(service_description),
            "competitive_advantage": self._identify_competitive_advantage(service_description),
            "trend_alignment": self._analyze_trend_alignment(service_description)
        }
        
        return intent_analysis
    
    def _extract_core_purpose(self, description: str) -> Dict[str, Any]:
        """핵심 목적 추출"""
        purpose_patterns = {
            "problem_solving": ["해결", "문제", "개선", "효율", "최적화"],
            "entertainment": ["재미", "즐거움", "엔터테인먼트", "게임", "놀이"],
            "productivity": ["생산성", "업무", "효율성", "관리", "도구"],
            "social_connection": ["소통", "연결", "커뮤니티", "공유", "네트워킹"],
            "education": ["학습", "교육", "지식", "성장", "발전"],
            "health_wellness": ["건강", "웰빙", "치료", "관리", "케어"]
        }
        
        purpose_scores = {}
        for purpose, keywords in purpose_patterns.items():
            score = sum(1 for keyword in keywords if keyword in description)
            if score > 0:
                purpose_scores[purpose] = score
        
        primary_purpose = max(purpose_scores.items(), key=lambda x: x[1])[0] if purpose_scores else "general"
        
        return {
            "primary": primary_purpose,
            "scores": purpose_scores,
            "confidence": max(purpose_scores.values()) / len(description.split()) * 100 if purpose_scores else 50
        }
    
    def _analyze_target_emotion(self, description: str) -> Dict[str, Any]:
        """타겟 감정 분석"""
        emotion_patterns = {
            "trust": ["신뢰", "안전", "보안", "믿음", "안정"],
            "excitement": ["흥미", "재미", "신나는", "활기", "에너지"],
            "calm": ["평온", "차분", "안정", "편안", "휴식"],
            "professional": ["전문", "비즈니스", "업무", "공식", "기업"],
            "innovative": ["혁신", "창의", "새로운", "미래", "첨단"],
            "friendly": ["친근", "따뜻", "편안", "접근", "인간적"]
        }
        
        emotion_scores = {}
        for emotion, keywords in emotion_patterns.items():
            score = sum(1 for keyword in keywords if keyword in description)
            if score > 0:
                emotion_scores[emotion] = score
        
        primary_emotion = max(emotion_scores.items(), key=lambda x: x[1])[0] if emotion_scores else "neutral"
        
        return {
            "primary": primary_emotion,
            "secondary": sorted(emotion_scores.items(), key=lambda x: x[1], reverse=True)[1:3],
            "intensity": "high" if max(emotion_scores.values()) > 2 else "medium" if emotion_scores else "low"
        }
    
    def _analyze_user_journey(self, description: str) -> Dict[str, Any]:
        """사용자 여정 분석"""
        journey_patterns = {
            "discovery": ["발견", "찾기", "검색", "탐색", "브라우징"],
            "onboarding": ["가입", "시작", "등록", "설정", "튜토리얼"],
            "engagement": ["사용", "참여", "활동", "인터랙션", "경험"],
            "conversion": ["구매", "결제", "신청", "등록", "완료"],
            "retention": ["지속", "반복", "습관", "충성", "재방문"]
        }
        
        journey_focus = {}
        for stage, keywords in journey_patterns.items():
            score = sum(1 for keyword in keywords if keyword in description)
            if score > 0:
                journey_focus[stage] = score
        
        return {
            "primary_stage": max(journey_focus.items(), key=lambda x: x[1])[0] if journey_focus else "engagement",
            "complexity": "high" if len(journey_focus) > 3 else "medium" if len(journey_focus) > 1 else "low",
            "focus_areas": journey_focus
        }
    
    def _extract_brand_personality(self, description: str) -> Dict[str, Any]:
        """브랜드 개성 추출"""
        personality_patterns = {
            "playful": ["재미있는", "장난스러운", "유쾌한", "활발한", "발랄한"],
            "sophisticated": ["세련된", "고급스러운", "우아한", "품격있는", "프리미엄"],
            "reliable": ["믿을만한", "안정적인", "신뢰할수있는", "견고한", "확실한"],
            "innovative": ["혁신적인", "창의적인", "진보적인", "미래지향적", "첨단의"],
            "approachable": ["친근한", "접근하기쉬운", "편안한", "따뜻한", "인간적인"]
        }
        
        personality_scores = {}
        for trait, keywords in personality_patterns.items():
            score = sum(1 for keyword in keywords if keyword in description)
            if score > 0:
                personality_scores[trait] = score
        
        return {
            "dominant_trait": max(personality_scores.items(), key=lambda x: x[1])[0] if personality_scores else "balanced",
            "traits": personality_scores,
            "archetype": self._determine_brand_archetype(personality_scores)
        }
    
    def _determine_brand_archetype(self, personality_scores: Dict[str, int]) -> str:
        """브랜드 아키타입 결정"""
        archetype_mapping = {
            "playful": "jester",
            "sophisticated": "ruler",
            "reliable": "caregiver",
            "innovative": "creator",
            "approachable": "everyman"
        }
        
        if not personality_scores:
            return "sage"
        
        dominant_trait = max(personality_scores.items(), key=lambda x: x[1])[0]
        return archetype_mapping.get(dominant_trait, "sage")
    
    def _identify_competitive_advantage(self, description: str) -> Dict[str, Any]:
        """경쟁 우위 식별"""
        advantage_patterns = {
            "speed": ["빠른", "신속한", "즉시", "실시간", "효율적"],
            "simplicity": ["간단한", "쉬운", "직관적", "편리한", "단순한"],
            "personalization": ["맞춤", "개인화", "커스텀", "개별", "특화"],
            "quality": ["고품질", "프리미엄", "최고", "우수한", "완벽한"],
            "innovation": ["새로운", "혁신적", "독창적", "차별화", "특별한"]
        }
        
        advantage_scores = {}
        for advantage, keywords in advantage_patterns.items():
            score = sum(1 for keyword in keywords if keyword in description)
            if score > 0:
                advantage_scores[advantage] = score
        
        return {
            "primary_advantage": max(advantage_scores.items(), key=lambda x: x[1])[0] if advantage_scores else "quality",
            "advantages": advantage_scores,
            "differentiation_level": "high" if max(advantage_scores.values()) > 2 else "medium" if advantage_scores else "low"
        }
    
    def _analyze_trend_alignment(self, description: str) -> Dict[str, Any]:
        """2026년 트렌드 정렬 분석"""
        trend_scores = {}
        
        for trend_name, trend_data in self.trend_2026.items():
            score = 0
            matched_keywords = []
            
            for keyword in trend_data["keywords"]:
                if keyword in description:
                    score += 1
                    matched_keywords.append(keyword)
            
            if score > 0:
                trend_scores[trend_name] = {
                    "score": score,
                    "matched_keywords": matched_keywords,
                    "elements": trend_data["elements"]
                }
        
        return {
            "aligned_trends": trend_scores,
            "primary_trend": max(trend_scores.items(), key=lambda x: x[1]["score"])[0] if trend_scores else "analog_mood",
            "trend_intensity": "high" if trend_scores and max(t["score"] for t in trend_scores.values()) > 2 else "medium"
        }
    
    def generate_intent_based_design(self, service_description: str) -> Dict[str, Any]:
        """기획의도 기반 디자인 시스템 생성"""
        intent_analysis = self.analyze_service_intent(service_description)
        
        design_system = {
            "colors": self._generate_intent_colors(intent_analysis),
            "typography": self._generate_intent_typography(intent_analysis),
            "layout": self._generate_intent_layout(intent_analysis),
            "interactions": self._generate_intent_interactions(intent_analysis),
            "components": self._generate_intent_components(intent_analysis),
            "trend_elements": self._apply_trend_elements(intent_analysis)
        }
        
        return {
            "intent_analysis": intent_analysis,
            "design_system": design_system,
            "implementation_guide": self._generate_implementation_guide(intent_analysis, design_system)
        }
    
    def _generate_intent_colors(self, intent: Dict[str, Any]) -> Dict[str, Any]:
        """기획의도 기반 색상 생성"""
        emotion = intent["target_emotion"]["primary"]
        purpose = intent["core_purpose"]["primary"]
        personality = intent["brand_personality"]["dominant_trait"]
        
        color_strategies = {
            "trust": {"primary": "#0066cc", "secondary": "#10b981", "accent": "#f0f9ff"},
            "excitement": {"primary": "#ff0080", "secondary": "#00ff80", "accent": "#ffff00"},
            "calm": {"primary": "#06b6d4", "secondary": "#8b5cf6", "accent": "#f0fdf4"},
            "professional": {"primary": "#1f2937", "secondary": "#6b7280", "accent": "#f9fafb"},
            "innovative": {"primary": "#8b5cf6", "secondary": "#06b6d4", "accent": "#fef3c7"},
            "friendly": {"primary": "#f59e0b", "secondary": "#10b981", "accent": "#fef7ed"}
        }
        
        base_colors = color_strategies.get(emotion, color_strategies["trust"])
        
        # 2026년 트렌드 적용
        if intent["trend_alignment"]["primary_trend"] == "high_saturation":
            base_colors["gradient"] = "linear-gradient(135deg, #ff6b6b, #4ecdc4, #45b7d1)"
            base_colors["saturation"] = "high"
        elif intent["trend_alignment"]["primary_trend"] == "analog_mood":
            base_colors["texture"] = "paper"
            base_colors["warmth"] = "high"
        
        return base_colors
    
    def _generate_intent_typography(self, intent: Dict[str, Any]) -> Dict[str, Any]:
        """기획의도 기반 타이포그래피 생성"""
        personality = intent["brand_personality"]["dominant_trait"]
        emotion = intent["target_emotion"]["primary"]
        
        typography_systems = {
            "playful": {
                "font_family": "'Comic Neue', 'Nunito', sans-serif",
                "weight_range": "400-800",
                "character": "rounded"
            },
            "sophisticated": {
                "font_family": "'Playfair Display', 'Crimson Text', serif",
                "weight_range": "300-700",
                "character": "elegant"
            },
            "reliable": {
                "font_family": "'Inter', 'Source Sans Pro', sans-serif",
                "weight_range": "400-600",
                "character": "stable"
            },
            "innovative": {
                "font_family": "'Space Grotesk', 'JetBrains Mono', monospace",
                "weight_range": "300-900",
                "character": "futuristic"
            },
            "approachable": {
                "font_family": "'Open Sans', 'Lato', sans-serif",
                "weight_range": "300-700",
                "character": "friendly"
            }
        }
        
        base_typography = typography_systems.get(personality, typography_systems["reliable"])
        
        # 2026년 트렌드 적용
        if intent["trend_alignment"]["primary_trend"] == "anti_design":
            base_typography["style"] = "brutalist"
            base_typography["transform"] = "skew(-2deg)"
        elif intent["trend_alignment"]["primary_trend"] == "analog_mood":
            base_typography["texture"] = "hand_drawn"
            base_typography["irregularity"] = "subtle"
        
        return base_typography
    
    def _generate_intent_layout(self, intent: Dict[str, Any]) -> Dict[str, Any]:
        """기획의도 기반 레이아웃 생성"""
        complexity = intent["user_journey"]["complexity"]
        purpose = intent["core_purpose"]["primary"]
        
        layout_strategies = {
            "low": {"grid": "simple", "hierarchy": "clear", "spacing": "generous"},
            "medium": {"grid": "flexible", "hierarchy": "structured", "spacing": "balanced"},
            "high": {"grid": "complex", "hierarchy": "layered", "spacing": "compact"}
        }
        
        base_layout = layout_strategies[complexity]
        
        # 트렌드 적용
        if intent["trend_alignment"]["primary_trend"] == "anti_design":
            base_layout["asymmetry"] = "intentional"
            base_layout["grid_breaking"] = True
        
        return base_layout
    
    def _generate_intent_interactions(self, intent: Dict[str, Any]) -> Dict[str, Any]:
        """기획의도 기반 인터랙션 생성"""
        emotion = intent["target_emotion"]["primary"]
        advantage = intent["competitive_advantage"]["primary_advantage"]
        
        interaction_styles = {
            "excitement": {"animation": "bouncy", "feedback": "immediate", "intensity": "high"},
            "calm": {"animation": "smooth", "feedback": "gentle", "intensity": "low"},
            "trust": {"animation": "stable", "feedback": "clear", "intensity": "medium"},
            "professional": {"animation": "minimal", "feedback": "precise", "intensity": "low"}
        }
        
        base_interactions = interaction_styles.get(emotion, interaction_styles["trust"])
        
        # 트렌드 적용
        if intent["trend_alignment"]["primary_trend"] == "micro_motion":
            base_interactions["micro_animations"] = True
            base_interactions["brand_signature"] = True
        
        return base_interactions
    
    def _generate_intent_components(self, intent: Dict[str, Any]) -> Dict[str, Any]:
        """기획의도 기반 컴포넌트 생성"""
        purpose = intent["core_purpose"]["primary"]
        personality = intent["brand_personality"]["dominant_trait"]
        
        component_sets = {
            "problem_solving": ["solution_cards", "process_steps", "result_metrics"],
            "entertainment": ["media_players", "game_elements", "social_features"],
            "productivity": ["task_managers", "progress_bars", "efficiency_tools"],
            "social_connection": ["user_profiles", "chat_interfaces", "community_feeds"]
        }
        
        base_components = component_sets.get(purpose, ["basic_cards", "forms", "navigation"])
        
        # 트렌드 요소 추가
        trend_components = []
        if intent["trend_alignment"]["primary_trend"] == "tactile_texture":
            trend_components.extend(["textured_buttons", "glass_cards", "depth_layers"])
        
        return {
            "core_components": base_components,
            "trend_components": trend_components,
            "style_variants": self._generate_component_variants(intent)
        }
    
    def _generate_component_variants(self, intent: Dict[str, Any]) -> Dict[str, Any]:
        """컴포넌트 변형 생성"""
        variants = {}
        
        if intent["trend_alignment"]["primary_trend"] == "anti_design":
            variants["buttons"] = ["brutalist", "asymmetric", "bold_shadow"]
        elif intent["trend_alignment"]["primary_trend"] == "analog_mood":
            variants["buttons"] = ["paper_texture", "hand_drawn", "warm_shadow"]
        else:
            variants["buttons"] = ["glass_morphism", "subtle_shadow", "smooth_corners"]
        
        return variants
    
    def _apply_trend_elements(self, intent: Dict[str, Any]) -> Dict[str, Any]:
        """트렌드 요소 적용"""
        primary_trend = intent["trend_alignment"]["primary_trend"]
        trend_data = self.trend_2026.get(primary_trend, {})
        
        return {
            "primary_trend": primary_trend,
            "elements": trend_data.get("elements", []),
            "implementation": self._get_trend_implementation(primary_trend),
            "intensity": intent["trend_alignment"]["trend_intensity"]
        }
    
    def _get_trend_implementation(self, trend: str) -> Dict[str, Any]:
        """트렌드 구현 방법"""
        implementations = {
            "analog_mood": {
                "css_filters": "sepia(0.1) contrast(1.1)",
                "textures": ["paper", "canvas", "linen"],
                "animations": "hand_drawn_path"
            },
            "anti_design": {
                "transforms": "rotate(-0.5deg) skew(1deg)",
                "shadows": "8px 8px 0px #000",
                "layouts": "broken_grid"
            },
            "tactile_texture": {
                "backdrop_filter": "blur(20px) saturate(180%)",
                "gradients": "depth_layers",
                "interactions": "haptic_feedback"
            },
            "high_saturation": {
                "colors": "hsl(300, 100%, 50%)",
                "gradients": "rainbow_shift",
                "animations": "color_pulse"
            },
            "micro_motion": {
                "easing": "cubic-bezier(0.68, -0.55, 0.265, 1.55)",
                "duration": "0.3s",
                "triggers": "hover_focus_active"
            }
        }
        
        return implementations.get(trend, {})
    
    def _generate_implementation_guide(self, intent: Dict[str, Any], design_system: Dict[str, Any]) -> Dict[str, Any]:
        """구현 가이드 생성"""
        return {
            "priority_order": [
                "colors",
                "typography", 
                "layout",
                "components",
                "interactions",
                "trend_elements"
            ],
            "development_phases": {
                "phase_1": "Core design tokens and basic components",
                "phase_2": "Layout system and interactions",
                "phase_3": "Trend elements and advanced features"
            },
            "testing_checklist": [
                "Accessibility compliance",
                "Performance optimization",
                "Cross-device compatibility",
                "User feedback integration"
            ]
        }

def main():
    """메인 실행 함수"""
    analyzer = ServiceIntentAnalyzer()
    
    # 예시 서비스 기획의도들
    service_examples = [
        {
            "name": "혁신적인 핀테크 앱",
            "description": "Z세대를 위한 재미있고 신뢰할 수 있는 투자 플랫폼. 복잡한 금융을 간단하고 직관적으로 만들어 누구나 쉽게 투자할 수 있도록 돕는다. 게임처럼 즐겁게 배우고 성장하는 경험을 제공한다."
        },
        {
            "name": "따뜻한 헬스케어 서비스",
            "description": "환자와 의료진을 연결하는 친근하고 따뜻한 플랫폼. 불안한 마음을 달래주고 신뢰감을 주는 디자인으로 치료 과정을 편안하게 만든다. 개인맞춤 케어로 특별함을 느끼게 한다."
        },
        {
            "name": "창의적인 협업 도구",
            "description": "디자이너와 개발자가 함께 만드는 혁신적인 협업 플랫폼. 아날로그적 감성과 디지털 효율성을 결합해 창의적 작업을 돕는다. 손맛 나는 인터페이스로 영감을 자극한다."
        }
    ]
    
    for example in service_examples:
        print(f"\n=== {example['name']} ===")
        result = analyzer.generate_intent_based_design(example['description'])
        
        # 분석 결과 출력
        intent = result['intent_analysis']
        print(f"Core Purpose: {intent['core_purpose']['primary']}")
        print(f"Target Emotion: {intent['target_emotion']['primary']}")
        print(f"Brand Personality: {intent['brand_personality']['dominant_trait']}")
        print(f"Primary Trend: {intent['trend_alignment']['primary_trend']}")
        
        # 디자인 시스템 저장
        filename = f"design-system-{example['name'].replace(' ', '-').lower()}.json"
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(result, f, ensure_ascii=False, indent=2)
        
        print(f"Design System saved: {filename}")

if __name__ == "__main__":
    main()