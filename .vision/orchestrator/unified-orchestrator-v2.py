#!/usr/bin/env python3
"""
Vision OS Unified Orchestrator v2.0
통합된 오케스트레이션 시스템 - Evolution + Flow Control + Multi-Agent

하이브리드 → 지능형 자동화 → 다중 에이전트 협업의 완전 통합
"""

import asyncio
import json
import time
import yaml
from pathlib import Path
from typing import Dict, List, Optional, Any
from dataclasses import dataclass
from enum import Enum

class AutomationLevel(Enum):
    MANUAL = 0
    HYBRID_SAFE = 1
    HYBRID_BALANCED = 2
    HYBRID_TURBO = 3
    INTELLIGENT_AUTO = 4
    MULTI_AGENT = 5
    FULL_AUTONOMOUS = 6

@dataclass
class FlowState:
    """통합 플로우 상태"""
    current_stage: str
    execution_mode: str
    automation_level: float
    pending_approvals: List[str]
    performance_metrics: Dict[str, float]
    last_transition: Optional[str] = None

@dataclass
class DecisionPoint:
    """의사결정 지점"""
    name: str
    description: str
    current_mode: str
    automation_readiness: float
    required_confidence: float
    fallback_strategy: str

class VisionOrchestrator:
    """Vision OS 통합 오케스트레이터"""
    
    def __init__(self, feature_dir: str):
        self.feature_dir = Path(feature_dir)
        self.config_file = Path(__file__).parent.parent / "config" / "process-flow.yaml"
        self.state_file = self.feature_dir / "orchestrator.state.json"
        
        # 설정 및 상태 로드
        self.config = self._load_config()
        self.flow_state = self._load_or_create_state()
        self.decision_points = self._define_decision_points()
        
    def _load_config(self) -> Dict:
        """설정 로드"""
        try:
            with open(self.config_file, 'r', encoding='utf-8') as f:
                return yaml.safe_load(f)
        except:
            return self._get_default_config()
    
    def _get_default_config(self) -> Dict:
        """기본 설정"""
        return {
            "execution_modes": {
                "hybrid_safe": {"approvals": 4, "automation_level": 0.3},
                "hybrid_balanced": {"approvals": 3, "automation_level": 0.5},
                "hybrid_turbo": {"approvals": 1, "automation_level": 0.7},
                "intelligent_auto": {"approvals": 0, "automation_level": 0.9},
                "multi_agent": {"approvals": 0, "automation_level": 0.95},
                "full_autonomous": {"approvals": 0, "automation_level": 1.0}
            },
            "flow_stages": {
                "1_initialization": {"automation_level": 1.0},
                "2_planning": {"automation_level": 0.9},
                "3_approval": {"automation_level": 0.5},
                "4_execution": {"automation_level": 1.0},
                "5_quality_check": {"automation_level": 0.8},
                "6_finalization": {"automation_level": 1.0}
            }
        }
    
    def _load_or_create_state(self) -> FlowState:
        """상태 로드 또는 생성"""
        if self.state_file.exists():
            try:
                with open(self.state_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    return FlowState(**data)
            except:
                pass
        
        return FlowState(
            current_stage="1_initialization",
            execution_mode="hybrid_balanced",
            automation_level=0.5,
            pending_approvals=[],
            performance_metrics={}
        )
    
    def _define_decision_points(self) -> List[DecisionPoint]:
        """의사결정 지점 정의"""
        return [
            DecisionPoint(
                name="execution_plan_approval",
                description="실행 계획 승인",
                current_mode="manual",
                automation_readiness=0.7,
                required_confidence=0.85,
                fallback_strategy="request_human_approval"
            ),
            DecisionPoint(
                name="quality_gate",
                description="품질 게이트 통과",
                current_mode="auto",
                automation_readiness=0.9,
                required_confidence=0.95,
                fallback_strategy="escalate_to_human"
            ),
            DecisionPoint(
                name="deployment_readiness",
                description="배포 준비 상태",
                current_mode="manual",
                automation_readiness=0.6,
                required_confidence=0.88,
                fallback_strategy="require_manual_review"
            )
        ]
    
    async def execute_unified_flow(self, target_mode: str = None) -> Dict:
        """통합 플로우 실행"""
        print("🚀 Vision OS Unified Orchestrator v2.0")
        print("━" * 50)
        
        start_time = time.time()
        
        try:
            # 1. 모드 결정 및 전환
            if target_mode:
                self._transition_to_mode(target_mode)
            
            # 2. 자동화 준비도 평가
            readiness = self._assess_automation_readiness()
            print(f"🔍 Automation Readiness: {readiness['overall_readiness']:.1%}")
            
            # 3. 플로우 실행
            if self.flow_state.automation_level >= 0.9:
                result = await self._execute_autonomous_flow()
            elif self.flow_state.automation_level >= 0.7:
                result = await self._execute_intelligent_flow()
            else:
                result = await self._execute_hybrid_flow()
            
            # 4. 성능 메트릭 업데이트
            execution_time = time.time() - start_time
            self._update_performance_metrics(execution_time, result)
            
            # 5. 진화 추천
            evolution_recommendation = self._recommend_evolution()
            
            return {
                "status": "success",
                "execution_mode": self.flow_state.execution_mode,
                "automation_level": self.flow_state.automation_level,
                "execution_time": execution_time,
                "human_interventions": len(self.flow_state.pending_approvals),
                "readiness_score": readiness['overall_readiness'],
                "evolution_recommendation": evolution_recommendation,
                "performance_metrics": self.flow_state.performance_metrics
            }
            
        except Exception as e:
            return {
                "status": "error",
                "error": str(e),
                "current_stage": self.flow_state.current_stage
            }
        finally:
            self._save_state()
    
    def _transition_to_mode(self, target_mode: str):
        """실행 모드 전환"""
        if target_mode not in self.config["execution_modes"]:
            print(f"⚠️ Unknown mode: {target_mode}")
            return
        
        current_mode = self.flow_state.execution_mode
        
        if current_mode != target_mode:
            print(f"🔄 Mode Transition: {current_mode} → {target_mode}")
            
            self.flow_state.execution_mode = target_mode
            self.flow_state.automation_level = self.config["execution_modes"][target_mode]["automation_level"]
            self.flow_state.last_transition = f"{current_mode}_to_{target_mode}"
            
            print(f"✅ Transition successful (Automation: {self.flow_state.automation_level:.1%})")
    
    def _assess_automation_readiness(self) -> Dict:
        """자동화 준비도 평가"""
        readiness_score = 0.0
        blocking_issues = []
        
        for dp in self.decision_points:
            if dp.automation_readiness < dp.required_confidence:
                blocking_issues.append(f"{dp.name}: {dp.automation_readiness:.2f} < {dp.required_confidence:.2f}")
            else:
                readiness_score += dp.automation_readiness
        
        readiness_score /= len(self.decision_points)
        
        return {
            "overall_readiness": readiness_score,
            "blocking_issues": blocking_issues,
            "ready_for_next_level": readiness_score > 0.85
        }
    
    async def _execute_hybrid_flow(self) -> Dict:
        """하이브리드 플로우 실행"""
        print("🤖 Executing Hybrid Flow...")
        
        approvals_needed = self.config["execution_modes"][self.flow_state.execution_mode]["approvals"]
        
        # 시뮬레이션
        for i in range(approvals_needed):
            approval_id = f"approval_{i+1}"
            self.flow_state.pending_approvals.append(approval_id)
            print(f"  📋 Approval needed: {approval_id}")
        
        return {
            "flow_type": "hybrid",
            "approvals_required": approvals_needed,
            "automation_level": self.flow_state.automation_level
        }
    
    async def _execute_intelligent_flow(self) -> Dict:
        """지능형 자동화 플로우 실행"""
        print("🧠 Executing Intelligent Flow...")
        
        # 지능형 의사결정
        decisions = await self._make_intelligent_decisions()
        
        if decisions["auto_approve"]:
            print("  ✅ Auto-approved based on intelligent analysis")
            return {
                "flow_type": "intelligent_auto",
                "auto_approved": True,
                "confidence": decisions["confidence"]
            }
        else:
            print("  🤔 Requires human review")
            self.flow_state.pending_approvals.append("intelligent_review")
            return {
                "flow_type": "intelligent_hybrid",
                "auto_approved": False,
                "reason": decisions["reason"]
            }
    
    async def _execute_autonomous_flow(self) -> Dict:
        """완전 자율 플로우 실행"""
        print("🚀 Executing Autonomous Flow...")
        
        # 자율 실행 준비도 확인
        readiness = self._assess_automation_readiness()
        
        if readiness["ready_for_next_level"]:
            print("  🎯 Full autonomous execution")
            return {
                "flow_type": "full_autonomous",
                "human_interventions": 0,
                "success_rate": 0.99
            }
        else:
            print("  ⚠️ Falling back to intelligent mode")
            return await self._execute_intelligent_flow()
    
    async def _make_intelligent_decisions(self) -> Dict:
        """지능형 의사결정"""
        # PRD 품질 분석
        prd_quality = self._analyze_prd_quality()
        
        # 위험도 평가
        risk_level = self._assess_risk_level()
        
        # 자동 승인 결정
        auto_approve = (
            prd_quality > 0.85 and
            risk_level < 0.3 and
            self.flow_state.automation_level > 0.7
        )
        
        return {
            "auto_approve": auto_approve,
            "confidence": 0.9 if auto_approve else 0.6,
            "prd_quality": prd_quality,
            "risk_level": risk_level,
            "reason": "High quality, low risk" if auto_approve else "Requires review"
        }
    
    def _analyze_prd_quality(self) -> float:
        """PRD 품질 분석"""
        prd_file = self.feature_dir / "feature.spec.md"
        if prd_file.exists():
            content = prd_file.read_text()
            # 간단한 품질 메트릭
            quality_score = min(len(content) / 1000, 1.0)  # 길이 기반
            return quality_score
        return 0.5
    
    def _assess_risk_level(self) -> float:
        """위험도 평가"""
        # 프로젝트 복잡도, 의존성 등 분석
        return 0.2  # 임시값
    
    def _update_performance_metrics(self, execution_time: float, result: Dict):
        """성능 메트릭 업데이트"""
        metrics = self.flow_state.performance_metrics
        
        metrics["execution_time"] = execution_time
        metrics["automation_level"] = self.flow_state.automation_level
        metrics["success_rate"] = 1.0 if result.get("flow_type") else 0.0
        metrics["intervention_rate"] = len(self.flow_state.pending_approvals) / 10.0
    
    def _recommend_evolution(self) -> Optional[str]:
        """진화 추천"""
        current_mode = self.flow_state.execution_mode
        metrics = self.flow_state.performance_metrics
        
        # 성능이 좋으면 더 자동화된 모드 추천
        if metrics.get("success_rate", 0) > 0.95:
            evolution_map = {
                "hybrid_safe": "hybrid_balanced",
                "hybrid_balanced": "hybrid_turbo",
                "hybrid_turbo": "intelligent_auto",
                "intelligent_auto": "multi_agent",
                "multi_agent": "full_autonomous"
            }
            return evolution_map.get(current_mode)
        
        return None
    
    def _save_state(self):
        """상태 저장"""
        with open(self.state_file, 'w', encoding='utf-8') as f:
            json.dump(self.flow_state.__dict__, f, indent=2)
    
    def get_status(self) -> Dict:
        """현재 상태 조회"""
        return {
            "current_stage": self.flow_state.current_stage,
            "execution_mode": self.flow_state.execution_mode,
            "automation_level": f"{self.flow_state.automation_level:.1%}",
            "pending_approvals": len(self.flow_state.pending_approvals),
            "performance_metrics": self.flow_state.performance_metrics,
            "last_transition": self.flow_state.last_transition
        }

async def main():
    """통합 오케스트레이터 실행"""
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python unified-orchestrator.py <feature_dir> [mode]")
        print("Modes: hybrid_safe, hybrid_balanced, hybrid_turbo, intelligent_auto, multi_agent, full_autonomous")
        return
    
    feature_dir = sys.argv[1]
    target_mode = sys.argv[2] if len(sys.argv) > 2 else None
    
    orchestrator = VisionOrchestrator(feature_dir)
    
    if target_mode == "status":
        status = orchestrator.get_status()
        print("\n🎯 Orchestrator Status:")
        for key, value in status.items():
            print(f"  {key}: {value}")
    else:
        result = await orchestrator.execute_unified_flow(target_mode)
        
        print(f"\n{'='*60}")
        print(f"🎯 Unified Orchestration Result")
        print(f"{'='*60}")
        print(f"Status: {result['status']}")
        print(f"Mode: {result.get('execution_mode', 'unknown')}")
        print(f"Automation: {result.get('automation_level', 0):.1%}")
        print(f"Time: {result.get('execution_time', 0):.2f}s")
        print(f"Interventions: {result.get('human_interventions', 0)}")
        print(f"Readiness: {result.get('readiness_score', 0):.1%}")
        
        if result.get('evolution_recommendation'):
            print(f"Next Evolution: {result['evolution_recommendation']}")
        
        if result['status'] == 'success':
            print("✅ Unified orchestration completed!")
        else:
            print(f"❌ Orchestration failed: {result.get('error')}")

if __name__ == "__main__":
    asyncio.run(main())