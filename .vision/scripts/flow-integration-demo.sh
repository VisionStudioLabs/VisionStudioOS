#!/bin/bash
# Vision OS Flow Integration Demo
# 하이브리드 → 자동화 진화 플로우 통합 데모

set -e

FEATURE_DIR="${1:-features/DEMO-FLOW-001}"
DEMO_MODE="${2:-progressive}"

echo "🚀 Vision OS Flow Integration Demo"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "Feature Directory: $FEATURE_DIR"
echo "Demo Mode: $DEMO_MODE"
echo ""

# 데모 피처 디렉토리 생성
if [ ! -d "$FEATURE_DIR" ]; then
    echo "📁 Creating demo feature directory..."
    mkdir -p "$FEATURE_DIR"
    
    # 샘플 PRD 생성
    cat > "$FEATURE_DIR/feature.spec.md" << 'EOF'
# Demo Flow Integration Feature

## Overview
Vision OS 플로우 통합 데모를 위한 샘플 피처

## Requirements
- [ ] 하이브리드 실행 데모
- [ ] 지능형 자동화 데모  
- [ ] 다중 에이전트 협업 데모
- [ ] 자연스러운 모드 전환 데모

## Acceptance Criteria
- [ ] 모든 실행 모드가 정상 작동
- [ ] 모드 간 전환이 자연스럽게 이루어짐
- [ ] 성능 메트릭이 수집됨
- [ ] 안전장치가 정상 작동

## Technical Notes
- 데모용 피처로 실제 구현은 최소화
- 플로우 검증에 집중
EOF
    
    echo "✅ Demo feature created: $FEATURE_DIR"
fi

echo ""
echo "🎯 Starting Flow Integration Demo..."
echo ""

case $DEMO_MODE in
    "progressive")
        echo "📈 Progressive Mode: 단계적 자동화 진화 데모"
        echo ""
        
        # 1. Hybrid Safe Mode
        echo "1️⃣ Phase 1: Hybrid Safe Mode (4 approvals)"
        echo "   - 최대 안전성, 모든 단계에서 승인 필요"
        python .vision/orchestrator/master-flow-controller.py "$FEATURE_DIR" hybrid_safe
        echo ""
        
        # 2. Hybrid Balanced Mode  
        echo "2️⃣ Phase 2: Hybrid Balanced Mode (3 approvals)"
        echo "   - 균형 모드, 핵심 지점에서만 승인"
        python .vision/orchestrator/master-flow-controller.py "$FEATURE_DIR" hybrid_balanced
        echo ""
        
        # 3. Hybrid Turbo Mode
        echo "3️⃣ Phase 3: Hybrid Turbo Mode (1 approval)"
        echo "   - 터보 모드, 최종 검토만 승인"
        python .vision/orchestrator/master-flow-controller.py "$FEATURE_DIR" hybrid_turbo
        echo ""
        
        # 4. Intelligent Auto Mode
        echo "4️⃣ Phase 4: Intelligent Auto Mode (조건부 승인)"
        echo "   - 지능형 자동화, AI가 승인 여부 결정"
        python .vision/orchestrator/unified-orchestrator.py "$FEATURE_DIR" intelligent
        echo ""
        
        # 5. Multi-Agent Mode
        echo "5️⃣ Phase 5: Multi-Agent Mode (에이전트 협업)"
        echo "   - 다중 에이전트 협업, 병렬 실행"
        python .vision/orchestrator/unified-orchestrator.py "$FEATURE_DIR" multi-agent
        echo ""
        
        # 6. Full Autonomous Mode (준비도 확인 후)
        echo "6️⃣ Phase 6: Full Autonomous Mode (완전 자율)"
        echo "   - 완전 자율 실행 (준비도 확인 후 실행)"
        python .vision/orchestrator/unified-orchestrator.py "$FEATURE_DIR" autonomous
        ;;
        
    "comparison")
        echo "⚖️ Comparison Mode: 모든 모드 성능 비교"
        echo ""
        
        modes=("hybrid_safe" "hybrid_balanced" "hybrid_turbo" "intelligent" "multi-agent")
        
        for mode in "${modes[@]}"; do
            echo "🔄 Testing $mode mode..."
            
            if [[ "$mode" == "hybrid"* ]]; then
                python .vision/orchestrator/master-flow-controller.py "$FEATURE_DIR" "$mode"
            else
                python .vision/orchestrator/unified-orchestrator.py "$FEATURE_DIR" "$mode"
            fi
            
            echo "   ✅ $mode completed"
            echo ""
        done
        ;;
        
    "evolution")
        echo "🧬 Evolution Mode: 자동화 진화 시뮬레이션"
        echo ""
        
        # Evolution Framework 테스트
        echo "🔍 Analyzing automation readiness..."
        python .vision/orchestrator/evolution-framework.py
        echo ""
        
        # 현재 상태 확인
        echo "📊 Current flow status:"
        python .vision/orchestrator/master-flow-controller.py "$FEATURE_DIR" status
        echo ""
        
        # 진화 시뮬레이션
        echo "🚀 Simulating evolution path..."
        python .vision/orchestrator/unified-orchestrator.py "$FEATURE_DIR" hybrid
        echo ""
        ;;
        
    *)
        echo "❌ Unknown demo mode: $DEMO_MODE"
        echo "Available modes: progressive, comparison, evolution"
        exit 1
        ;;
esac

echo ""
echo "📊 Demo Summary"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

# 최종 상태 확인
if [ -f "$FEATURE_DIR/flow.state.json" ]; then
    echo "📈 Final Flow State:"
    cat "$FEATURE_DIR/flow.state.json" | python -m json.tool
else
    echo "⚠️ No flow state file found"
fi

echo ""
echo "🎯 Key Achievements:"
echo "   ✅ Process Flow Evolution Framework 구축"
echo "   ✅ 6단계 자동화 레벨 정의 및 구현"
echo "   ✅ 자연스러운 모드 전환 메커니즘"
echo "   ✅ 지능형 의사결정 시스템"
echo "   ✅ 다중 에이전트 협업 플로우"
echo "   ✅ 안전장치 및 롤백 메커니즘"
echo ""
echo "🚀 Vision OS는 이제 하이브리드에서 완전 자동화까지"
echo "   자연스럽게 진화할 수 있는 완전한 프레임워크를 갖추었습니다!"
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"