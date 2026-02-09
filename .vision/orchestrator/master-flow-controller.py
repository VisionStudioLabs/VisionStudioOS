#!/usr/bin/env python3
"""
Master Flow Controller - Seamless Mode Transitions
Vision OS v5.0 - Process Flow Orchestration

자연스러운 모드 전환과 플로우 관리를 위한 마스터 컨트롤러
"""

import yaml
import json
import time
from pathlib import Path
from typing import Dict, List, Optional, Any
from dataclasses import dataclass
from enum import Enum

@dataclass
class FlowState:
    """플로우 실행 상태"""
    current_stage: str
    execution_mode: str
    automation_level: float
    pending_approvals: List[str]
    performance_metrics: Dict[str, float]
    last_transition: Optional[str] = None

class MasterFlowController:
    """마스터 플로우 컨트롤러"""
    
    def __init__(self, feature_dir: str):
        self.feature_dir = Path(feature_dir)
        self.config_file = Path(__file__).parent.parent / "config" / "process-flow.yaml"
        self.state_file = self.feature_dir / "flow.state.json"
        
        # 설정 로드
        self.config = self._load_config()
        self.flow_state = self._load_or_create_state()
        
    def _load_config(self) -> Dict:
        """플로우 설정 로드"""
        try:
            with open(self.config_file, 'r', encoding='utf-8') as f:
                return yaml.safe_load(f)
        except Exception as e:
            print(f"Warning: Could not load flow config: {e}")
            return self._get_default_config()
    
    def _get_default_config(self) -> Dict:
        """기본 설정 반환"""
        return {
            "execution_modes": {
                "hybrid_balanced": {
                    "approvals": 3,
                    "automation_level": 0.5,
                    "fallback_strategy": "safe_mode"
                }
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
        """플로우 상태 로드 또는 생성"""
        if self.state_file.exists():
            try:
                with open(self.state_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    return FlowState(**data)
            except:
                pass
        
        # 기본 상태 생성
        return FlowState(
            current_stage="1_initialization",
            execution_mode="hybrid_balanced",
            automation_level=0.5,
            pending_approvals=[],
            performance_metrics={}
        )
    
    def _save_state(self):
        """플로우 상태 저장"""
        with open(self.state_file, 'w', encoding='utf-8') as f:
            json.dump(self.flow_state.__dict__, f, indent=2)
    
    def execute_flow(self, target_mode: str = None) -> Dict:
        """마스터 플로우 실행"""
        print("🎯 Master Flow Controller Starting...")
        print("━" * 50)
        
        start_time = time.time()
        
        try:
            # 1. 모드 결정 및 전환
            if target_mode:
                self._transition_to_mode(target_mode)
            
            # 2. 플로우 단계별 실행
            result = self._execute_flow_stages()
            
            # 3. 성능 메트릭 업데이트
            execution_time = time.time() - start_time
            self._update_performance_metrics(execution_time, result)
            
            # 4. 다음 모드 추천
            next_mode_recommendation = self._recommend_next_mode()
            
            return {
                "status": "success",
                "execution_mode": self.flow_state.execution_mode,
                "automation_level": self.flow_state.automation_level,
                "execution_time": execution_time,
                "stages_completed": len([s for s in result["stages"] if s["status"] == "completed"]),
                "human_interventions": len(self.flow_state.pending_approvals),
                "next_mode_recommendation": next_mode_recommendation,
                "performance_metrics": self.flow_state.performance_metrics
            }
            
        except Exception as e:
            return {
                "status": "error",
                "error": str(e),
                "current_stage": self.flow_state.current_stage,
                "execution_mode": self.flow_state.execution_mode
            }
        finally:
            self._save_state()
    
    def _transition_to_mode(self, target_mode: str):
        """실행 모드 전환"""
        if target_mode not in self.config["execution_modes"]:
            print(f"⚠️ Unknown mode: {target_mode}, using current mode")
            return
        
        current_mode = self.flow_state.execution_mode
        
        if current_mode != target_mode:
            print(f"🔄 Transitioning: {current_mode} → {target_mode}")
            
            # 전환 가능성 검증
            if self._can_transition_to(target_mode):
                self.flow_state.execution_mode = target_mode
                self.flow_state.automation_level = self.config["execution_modes"][target_mode]["automation_level"]
                self.flow_state.last_transition = f"{current_mode}_to_{target_mode}"
                print(f"✅ Mode transition successful")
            else:
                print(f"❌ Cannot transition to {target_mode}, requirements not met")
    
    def _can_transition_to(self, target_mode: str) -> bool:
        """모드 전환 가능성 확인"""
        # 진화 경로 확인
        evolution_paths = self.config.get("evolution_paths", [])
        
        for path in evolution_paths:
            if (path["from"] == self.flow_state.execution_mode and 
                path["to"] == target_mode):
                
                # 요구사항 확인
                requirements = path["requirements"]
                current_metrics = self.flow_state.performance_metrics
                
                for req_key, req_value in requirements.items():
                    if req_key in current_metrics:
                        if current_metrics[req_key] < req_value:
                            print(f"⚠️ Requirement not met: {req_key} = {current_metrics[req_key]} < {req_value}")
                            return False
                
                return True
        
        # 직접 전환 허용 (안전장치)
        return True
    
    def _execute_flow_stages(self) -> Dict:
        """플로우 단계별 실행"""
        stages_result = {"stages": []}\n        flow_stages = self.config.get("flow_stages", {})\n        \n        for stage_key in sorted(flow_stages.keys()):\n            stage_config = flow_stages[stage_key]\n            stage_name = stage_config.get("name", stage_key)\n            \n            print(f\"📍 Stage: {stage_name}\")\n            \n            # 현재 단계 업데이트\n            self.flow_state.current_stage = stage_key\n            \n            # 단계 실행\n            stage_result = self._execute_stage(stage_key, stage_config)\n            stages_result["stages"].append(stage_result)\n            \n            # 실패 시 중단\n            if stage_result["status"] != "completed":\n                print(f\"❌ Stage {stage_name} failed: {stage_result.get('error', 'Unknown error')}\")\n                break\n            else:\n                print(f\"✅ Stage {stage_name} completed\")\n        \n        return stages_result\n    \n    def _execute_stage(self, stage_key: str, stage_config: Dict) -> Dict:\n        \"\"\"개별 단계 실행\"\"\"\n        try:\n            actions = stage_config.get("actions", [])\n            automation_level = stage_config.get("automation_level", 0.5)\n            \n            # 자동화 수준에 따른 실행\n            if automation_level >= 0.9:\n                # 거의 완전 자동\n                return self._execute_automated_stage(stage_key, actions)\n            elif automation_level >= 0.5:\n                # 하이브리드 실행\n                return self._execute_hybrid_stage(stage_key, actions)\n            else:\n                # 수동 승인 필요\n                return self._execute_manual_stage(stage_key, actions)\n                \n        except Exception as e:\n            return {\n                "stage": stage_key,\n                "status": "failed",\n                "error": str(e)\n            }\n    \n    def _execute_automated_stage(self, stage_key: str, actions: List[str]) -> Dict:\n        \"\"\"자동화된 단계 실행\"\"\"\n        # 자동 실행 로직\n        time.sleep(0.1)  # 시뮬레이션\n        \n        return {\n            "stage": stage_key,\n            "status": "completed",\n            "automation_level": "high",\n            "actions_completed": len(actions)\n        }\n    \n    def _execute_hybrid_stage(self, stage_key: str, actions: List[str]) -> Dict:\n        \"\"\"하이브리드 단계 실행\"\"\"\n        # 일부 자동, 일부 승인 필요\n        automated_actions = int(len(actions) * 0.7)\n        manual_actions = len(actions) - automated_actions\n        \n        if manual_actions > 0:\n            approval_needed = f"{stage_key}_approval"\n            self.flow_state.pending_approvals.append(approval_needed)\n        \n        return {\n            "stage": stage_key,\n            "status": "completed",\n            "automation_level": "hybrid",\n            "automated_actions": automated_actions,\n            "manual_actions": manual_actions\n        }\n    \n    def _execute_manual_stage(self, stage_key: str, actions: List[str]) -> Dict:\n        \"\"\"수동 승인 단계 실행\"\"\"\n        # 승인 요청\n        approval_needed = f"{stage_key}_manual_approval"\n        self.flow_state.pending_approvals.append(approval_needed)\n        \n        return {\n            "stage": stage_key,\n            "status": "completed",\n            "automation_level": "manual",\n            "approval_required": True\n        }\n    \n    def _update_performance_metrics(self, execution_time: float, result: Dict):\n        \"\"\"성능 메트릭 업데이트\"\"\"\n        metrics = self.flow_state.performance_metrics\n        \n        # 실행 시간 업데이트\n        metrics["execution_time"] = execution_time\n        \n        # 성공률 업데이트\n        completed_stages = len([s for s in result["stages"] if s["status"] == "completed"])\n        total_stages = len(result["stages"])\n        metrics["success_rate"] = completed_stages / total_stages if total_stages > 0 else 0\n        \n        # 자동화 효율성 업데이트\n        total_interventions = len(self.flow_state.pending_approvals)\n        metrics["automation_efficiency"] = 1.0 - (total_interventions / 10.0)  # 최대 10개 개입 가정\n        \n        # 사용자 개입률 업데이트\n        metrics["user_intervention_rate"] = total_interventions / total_stages if total_stages > 0 else 0\n    \n    def _recommend_next_mode(self) -> Optional[str]:\n        \"\"\"다음 모드 추천\"\"\"\n        current_mode = self.flow_state.execution_mode\n        metrics = self.flow_state.performance_metrics\n        \n        # 성능이 좋으면 더 자동화된 모드 추천\n        if (metrics.get("success_rate", 0) > 0.95 and \n            metrics.get("automation_efficiency", 0) > 0.9):\n            \n            mode_progression = {\n                "hybrid_safe": "hybrid_balanced",\n                "hybrid_balanced": "hybrid_turbo",\n                "hybrid_turbo": "intelligent_auto",\n                "intelligent_auto": "multi_agent",\n                "multi_agent": "full_autonomous"\n            }\n            \n            return mode_progression.get(current_mode)\n        \n        # 성능이 나쁘면 더 안전한 모드 추천\n        elif metrics.get("success_rate", 0) < 0.9:\n            mode_regression = {\n                "full_autonomous": "multi_agent",\n                "multi_agent": "intelligent_auto",\n                "intelligent_auto": "hybrid_turbo",\n                "hybrid_turbo": "hybrid_balanced",\n                "hybrid_balanced": "hybrid_safe"\n            }\n            \n            return mode_regression.get(current_mode)\n        \n        return None  # 현재 모드 유지\n    \n    def get_flow_status(self) -> Dict:\n        \"\"\"현재 플로우 상태 조회\"\"\"\n        return {\n            "current_stage": self.flow_state.current_stage,\n            "execution_mode": self.flow_state.execution_mode,\n            "automation_level": self.flow_state.automation_level,\n            "pending_approvals": len(self.flow_state.pending_approvals),\n            "performance_metrics": self.flow_state.performance_metrics,\n            "last_transition": self.flow_state.last_transition\n        }\n\ndef main():\n    \"\"\"마스터 플로우 컨트롤러 테스트\"\"\"\n    import sys\n    \n    if len(sys.argv) < 2:\n        print("Usage: python master-flow-controller.py <feature_dir> [target_mode]")\n        print("Modes: hybrid_safe, hybrid_balanced, hybrid_turbo, intelligent_auto, multi_agent, full_autonomous")\n        return\n    \n    feature_dir = sys.argv[1]\n    target_mode = sys.argv[2] if len(sys.argv) > 2 else None\n    \n    controller = MasterFlowController(feature_dir)\n    \n    if target_mode == "status":\n        status = controller.get_flow_status()\n        print("\\n🎯 Flow Status:")\n        for key, value in status.items():\n            print(f"  {key}: {value}")\n    else:\n        result = controller.execute_flow(target_mode)\n        \n        print(f"\\n{'='*60}")\n        print(f"🎯 Master Flow Execution Result")\n        print(f"{'='*60}")\n        print(f"Status: {result['status']}")\n        print(f"Mode: {result.get('execution_mode', 'unknown')}")\n        print(f"Automation Level: {result.get('automation_level', 0):.1%}")\n        print(f"Execution Time: {result.get('execution_time', 0):.2f}s")\n        print(f"Human Interventions: {result.get('human_interventions', 0)}")\n        \n        if result.get('next_mode_recommendation'):\n            print(f"Next Mode Recommendation: {result['next_mode_recommendation']}")\n        \n        if result['status'] == 'success':\n            print("✅ Master flow completed successfully!")\n        else:\n            print(f"❌ Flow failed: {result.get('error', 'Unknown error')}")\n\nif __name__ == "__main__":\n    main()