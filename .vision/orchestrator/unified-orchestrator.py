#!/usr/bin/env python3
"""
Unified Orchestrator - Seamless Flow Integration
Vision OS v5.0 - Complete Process & Flow Architecture

하이브리드 → 지능형 자동화 → 다중 에이전트 협업의 자연스러운 통합
"""

import asyncio
import json
import time
from pathlib import Path
from typing import Dict, List, Optional, Any
from dataclasses import dataclass
from enum import Enum

# Import existing components
import sys
sys.path.append(str(Path(__file__).parent.parent / "scripts"))

class ExecutionMode(Enum):
    HYBRID_SAFE = "hybrid_safe"
    HYBRID_BALANCED = "hybrid_balanced" 
    HYBRID_TURBO = "hybrid_turbo"
    INTELLIGENT_AUTO = "intelligent_auto"
    MULTI_AGENT = "multi_agent"
    FULL_AUTONOMOUS = "full_autonomous"

@dataclass
class FlowContext:
    """실행 플로우 컨텍스트"""
    feature_dir: Path
    execution_mode: ExecutionMode
    user_preferences: Dict[str, Any]
    session_state: Dict[str, Any]
    performance_metrics: Dict[str, float]

class UnifiedOrchestrator:
    """통합 오케스트레이터 - 자연스러운 플로우 통합"""
    
    def __init__(self, feature_dir: str):
        self.feature_dir = Path(feature_dir)
        self.root_dir = Path(__file__).parent.parent.parent
        
        # 컴포넌트 초기화
        self.hybrid_orchestrator = None
        self.multi_agent_workflow = None
        self.evolution_framework = None
        
        # 플로우 상태
        self.flow_context = FlowContext(
            feature_dir=self.feature_dir,
            execution_mode=ExecutionMode.HYBRID_BALANCED,
            user_preferences={},
            session_state={},
            performance_metrics={}
        )
        
    async def execute_unified_flow(self, target_mode: ExecutionMode = None) -> Dict:
        """통합 플로우 실행"""
        print("🚀 Vision OS Unified Orchestrator")
        print("━" * 50)
        
        # 1. 실행 모드 결정
        execution_mode = target_mode or self._determine_optimal_mode()
        self.flow_context.execution_mode = execution_mode
        
        print(f"📋 Execution Mode: {execution_mode.value}")
        
        # 2. 플로우 실행
        if execution_mode in [ExecutionMode.HYBRID_SAFE, ExecutionMode.HYBRID_BALANCED, ExecutionMode.HYBRID_TURBO]:
            return await self._execute_hybrid_flow()
        elif execution_mode == ExecutionMode.INTELLIGENT_AUTO:
            return await self._execute_intelligent_flow()
        elif execution_mode == ExecutionMode.MULTI_AGENT:
            return await self._execute_multi_agent_flow()
        elif execution_mode == ExecutionMode.FULL_AUTONOMOUS:
            return await self._execute_autonomous_flow()
        else:
            return {"status": "error", "message": f"Unknown execution mode: {execution_mode}"}
    
    def _determine_optimal_mode(self) -> ExecutionMode:
        """최적 실행 모드 결정"""
        # 프로젝트 복잡도 분석
        complexity = self._analyze_project_complexity()
        
        # 사용자 경험 수준 평가
        user_experience = self._assess_user_experience()
        
        # 시스템 신뢰도 확인
        system_reliability = self._check_system_reliability()
        
        # 모드 결정 로직
        if complexity > 0.8 or user_experience < 0.5:
            return ExecutionMode.HYBRID_SAFE
        elif system_reliability > 0.9 and user_experience > 0.8:
            return ExecutionMode.MULTI_AGENT
        else:
            return ExecutionMode.HYBRID_BALANCED
    
    async def _execute_hybrid_flow(self) -> Dict:
        """하이브리드 플로우 실행"""
        print("🤖 Executing Hybrid Flow...")
        
        try:
            # 기존 하이브리드 오케스트레이터 활용
            from enhanced_hybrid_orchestrator import EnhancedHybridOrchestrator
            
            mode_mapping = {
                ExecutionMode.HYBRID_SAFE: "safe",
                ExecutionMode.HYBRID_BALANCED: "balanced",
                ExecutionMode.HYBRID_TURBO: "turbo"
            }
            
            orchestrator = EnhancedHybridOrchestrator(
                str(self.feature_dir), 
                mode_mapping[self.flow_context.execution_mode]
            )
            
            success = orchestrator.run()
            
            return {
                "status": "success" if success else "failed",
                "execution_mode": self.flow_context.execution_mode.value,
                "flow_type": "hybrid",
                "human_interventions": self._count_interventions(),
                "execution_time": time.time()  # 실제로는 측정 필요
            }
            
        except Exception as e:
            return {"status": "error", "message": str(e)}
    
    async def _execute_intelligent_flow(self) -> Dict:
        """지능형 자동화 플로우 실행"""
        print("🧠 Executing Intelligent Automation Flow...")
        
        # 지능형 의사결정 시스템
        decisions = await self._make_intelligent_decisions()
        
        # 조건부 자동 실행
        if decisions["auto_approve_execution"]:
            return await self._execute_with_minimal_intervention()
        else:
            return await self._execute_hybrid_flow()
    
    async def _execute_multi_agent_flow(self) -> Dict:
        """다중 에이전트 협업 플로우 실행"""
        print("👥 Executing Multi-Agent Collaboration Flow...")
        
        try:
            from multi_agent_workflow import MultiAgentWorkflow
            
            workflow = MultiAgentWorkflow(str(self.feature_dir))
            
            # 작업 생성 및 로드
            tasks = await self._generate_intelligent_tasks()
            workflow.load_tasks(tasks)
            
            # 비동기 워크플로우 실행
            result = await asyncio.get_event_loop().run_in_executor(
                None, workflow.run_workflow
            )
            
            return {
                "status": "success",
                "execution_mode": "multi_agent",
                "flow_type": "collaborative",
                "agents_used": result.get("agents_used", 0),
                "success_rate": result.get("success_rate", 0),
                "execution_time": result.get("execution_time", 0)
            }
            
        except Exception as e:
            return {"status": "error", "message": str(e)}
    
    async def _execute_autonomous_flow(self) -> Dict:
        """완전 자율 플로우 실행"""
        print("🤖 Executing Fully Autonomous Flow...")
        
        # 자율 실행 준비도 확인
        readiness = await self._check_autonomous_readiness()
        
        if readiness["ready"]:
            # 완전 자율 실행
            return await self._run_autonomous_execution()
        else:
            # 준비되지 않았으면 다중 에이전트로 폴백
            print("⚠️ Not ready for full autonomy, falling back to multi-agent")
            return await self._execute_multi_agent_flow()
    
    async def _make_intelligent_decisions(self) -> Dict:
        """지능형 의사결정"""
        # PRD 품질 분석
        prd_quality = await self._analyze_prd_quality()
        
        # 프로젝트 위험도 평가
        risk_assessment = await self._assess_project_risks()
        
        # 자동 승인 결정
        auto_approve = (
            prd_quality > 0.85 and
            risk_assessment["overall_risk"] < 0.3 and
            self._check_system_reliability() > 0.9
        )
        
        return {
            "auto_approve_execution": auto_approve,
            "prd_quality": prd_quality,
            "risk_level": risk_assessment["overall_risk"],
            "confidence": 0.9 if auto_approve else 0.6
        }
    
    async def _execute_with_minimal_intervention(self) -> Dict:
        """최소 개입 실행"""
        print("⚡ Executing with minimal human intervention...")
        
        # 자동 실행 + 중요 지점에서만 확인
        checkpoints = ["execution_start", "quality_gate", "deployment_ready"]
        interventions = 0
        
        for checkpoint in checkpoints:
            decision = await self._evaluate_checkpoint(checkpoint)
            if decision["requires_approval"]:
                if await self._request_approval(checkpoint, decision):
                    interventions += 1
                else:
                    return {"status": "cancelled", "checkpoint": checkpoint}
        
        return {
            "status": "success",
            "execution_mode": "intelligent_auto",
            "interventions": interventions,
            "automation_rate": (len(checkpoints) - interventions) / len(checkpoints)
        }
    
    async def _generate_intelligent_tasks(self) -> List[Dict]:
        """지능형 작업 생성"""
        # 컨텍스트 기반 작업 생성
        context = await self._analyze_feature_context()
        
        base_tasks = [
            {"id": "TASK-001", "name": "PRD Analysis", "role": "Planner", "dependencies": []},
            {"id": "TASK-002", "name": "Design System", "role": "Designer", "dependencies": ["TASK-001"]},
            {"id": "TASK-003", "name": "Development", "role": "Developer", "dependencies": ["TASK-002"]},
            {"id": "TASK-004", "name": "Testing", "role": "Tester", "dependencies": ["TASK-003"]},
            {"id": "TASK-005", "name": "Quality Gate", "role": "Operator", "dependencies": ["TASK-004"]}
        ]
        
        # 컨텍스트에 따른 추가 작업
        if context.get("has_database"):
            base_tasks.append({
                "id": "TASK-006", "name": "Database Design", "role": "Developer",
                "dependencies": ["TASK-002"]
            })
        
        if context.get("has_api"):
            base_tasks.append({
                "id": "TASK-007", "name": "API Development", "role": "Developer", 
                "dependencies": ["TASK-003"]
            })
        
        return base_tasks
    
    async def _check_autonomous_readiness(self) -> Dict:
        """자율 실행 준비도 확인"""
        try:
            from evolution_framework import EvolutionFramework
            
            framework = EvolutionFramework()
            from evolution_framework import AutomationLevel
            
            readiness = framework.assess_readiness(AutomationLevel.HYBRID_BALANCED)
            
            return {
                "ready": readiness["overall_readiness"] > 0.9,
                "readiness_score": readiness["overall_readiness"],
                "blocking_issues": readiness["blocking_issues"]
            }
        except:
            return {"ready": False, "readiness_score": 0.0, "blocking_issues": ["Framework not available"]}
    
    async def _run_autonomous_execution(self) -> Dict:
        """완전 자율 실행"""
        print("🚀 Running fully autonomous execution...")
        
        # 자율 실행 로직 (향후 구현)
        await asyncio.sleep(1)  # 시뮬레이션
        
        return {
            "status": "success",
            "execution_mode": "full_autonomous",
            "human_interventions": 0,
            "automation_level": "100%",
            "execution_time": 180  # 3분
        }
    
    # 헬퍼 메서드들
    def _analyze_project_complexity(self) -> float:
        """프로젝트 복잡도 분석"""
        # PRD 크기, 의존성 수, 기술 스택 등 분석
        return 0.6  # 임시값
    
    def _assess_user_experience(self) -> float:
        """사용자 경험 수준 평가"""
        # 사용 이력, 성공률 등 분석
        return 0.7  # 임시값
    
    def _check_system_reliability(self) -> float:
        """시스템 신뢰도 확인"""
        # 최근 성공률, 오류율 등 확인
        return 0.95  # 임시값
    
    def _count_interventions(self) -> int:
        """개입 횟수 계산"""
        return 2  # 임시값
    
    async def _analyze_prd_quality(self) -> float:
        """PRD 품질 분석"""
        return 0.9  # 임시값
    
    async def _assess_project_risks(self) -> Dict:
        """프로젝트 위험도 평가"""
        return {"overall_risk": 0.2}  # 임시값
    
    async def _analyze_feature_context(self) -> Dict:
        """피처 컨텍스트 분석"""
        prd_file = self.feature_dir / "feature.spec.md"
        if prd_file.exists():
            content = prd_file.read_text().lower()
            return {
                "has_database": "database" in content,
                "has_api": "api" in content,
                "has_auth": "auth" in content
            }
        return {}
    
    async def _evaluate_checkpoint(self, checkpoint: str) -> Dict:
        """체크포인트 평가"""
        return {"requires_approval": False}  # 임시값
    
    async def _request_approval(self, checkpoint: str, decision: Dict) -> bool:
        """승인 요청"""
        print(f"🤔 Approval needed for {checkpoint}")
        return True  # 임시값

async def main():
    """통합 오케스트레이터 테스트"""
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python unified-orchestrator.py <feature_dir> [mode]")
        return
    
    feature_dir = sys.argv[1]
    target_mode = None
    
    if len(sys.argv) > 2:
        mode_map = {
            "hybrid": ExecutionMode.HYBRID_BALANCED,
            "intelligent": ExecutionMode.INTELLIGENT_AUTO,
            "multi-agent": ExecutionMode.MULTI_AGENT,
            "autonomous": ExecutionMode.FULL_AUTONOMOUS
        }
        target_mode = mode_map.get(sys.argv[2])
    
    orchestrator = UnifiedOrchestrator(feature_dir)
    result = await orchestrator.execute_unified_flow(target_mode)
    
    print(f"\n{'='*50}")
    print(f"🎯 Unified Execution Result")
    print(f"{'='*50}")
    print(f"Status: {result['status']}")
    print(f"Mode: {result.get('execution_mode', 'unknown')}")
    print(f"Flow: {result.get('flow_type', 'unified')}")
    
    if result['status'] == 'success':
        print("✅ Unified flow completed successfully!")
    else:
        print(f"❌ Flow failed: {result.get('message', 'Unknown error')}")

if __name__ == "__main__":
    asyncio.run(main())