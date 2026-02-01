#!/usr/bin/env python3
"""
Multi-Agent Workflow Orchestrator - Vision OS v4.2
역할 간 자동 전환 및 협업 시스템

Purpose: 자동 역할 전환, 병렬 실행, 워크플로우 관리
"""

import json
import os
import sys
import time
import threading
from datetime import datetime
from typing import Dict, List, Optional
import subprocess

class WorkflowOrchestrator:
    def __init__(self, feature_dir: str):
        self.feature_dir = feature_dir
        self.status_file = os.path.join(feature_dir, "feature.workflow.status.json")
        self.running = False
        self.workers = {}
        
    def load_execution_plan(self) -> Dict:
        """실행 계획 로드"""
        plan_file = os.path.join(self.feature_dir, "feature.execution.plan.json")
        if not os.path.exists(plan_file):
            return {}
        
        with open(plan_file, 'r', encoding='utf-8') as f:
            return json.load(f)
    
    def update_status(self, status: Dict):
        """워크플로우 상태 업데이트"""
        with open(self.status_file, 'w', encoding='utf-8') as f:
            json.dump(status, f, indent=2, ensure_ascii=False)
    
    def execute_task(self, task_id: str, role: str) -> bool:
        """단일 Task 실행"""
        print(f"Executing {task_id} with role {role}")
        
        # 역할별 스킬 매핑
        role_skills = {
            "Designer": ["design.tokens", "design.map"],
            "Developer": ["dev.scaffold", "dev.checklist"], 
            "Tester": ["test.plan"],
            "Planner": ["tasks.generate"],
            "Orchestrator": ["orch.evaluate_quality"]
        }
        
        skills = role_skills.get(role, [])
        
        for skill in skills:
            try:
                # 스킬 실행
                cmd = [sys.executable, ".vision/bin/vision", "run-skill", skill, self.feature_dir]
                result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
                
                if result.returncode != 0:
                    print(f"Skill {skill} failed: {result.stderr}")
                    return False
                    
            except subprocess.TimeoutExpired:
                print(f"Skill {skill} timed out")
                return False
            except Exception as e:
                print(f"Error executing {skill}: {e}")
                return False
        
        return True
    
    def execute_parallel_group(self, group: Dict) -> bool:
        """병렬 그룹 실행"""
        tasks = group["tasks"]
        
        if not group["parallel"]:
            # 순차 실행
            for task in tasks:
                if not self.execute_task(task, self.get_task_role(task)):
                    return False
            return True
        
        # 병렬 실행
        threads = []
        results = {}
        
        def worker(task_id):
            role = self.get_task_role(task_id)
            results[task_id] = self.execute_task(task_id, role)
        
        for task in tasks:
            thread = threading.Thread(target=worker, args=(task,))
            threads.append(thread)
            thread.start()
        
        # 모든 스레드 완료 대기
        for thread in threads:
            thread.join()
        
        # 모든 Task가 성공했는지 확인
        return all(results.values())
    
    def get_task_role(self, task_id: str) -> str:
        """Task ID에서 역할 추출"""
        # 간단한 매핑 (실제로는 task metadata에서 가져와야 함)
        if "design" in task_id.lower():
            return "Designer"
        elif "dev" in task_id.lower():
            return "Developer"
        elif "test" in task_id.lower():
            return "Tester"
        else:
            return "Developer"
    
    def run_workflow(self) -> bool:
        """전체 워크플로우 실행"""
        plan = self.load_execution_plan()
        
        if not plan or "execution_order" not in plan:
            print("No execution plan found")
            return False
        
        self.running = True
        start_time = time.time()
        
        # 초기 상태
        status = {
            "status": "running",
            "started_at": datetime.now().isoformat(),
            "current_group": 0,
            "total_groups": len(plan["execution_order"]),
            "completed_tasks": [],
            "failed_tasks": []
        }
        
        self.update_status(status)
        
        try:
            # 각 그룹 순차 실행
            for i, group in enumerate(plan["execution_order"]):
                print(f"Executing group {i+1}/{len(plan['execution_order'])}")
                
                status["current_group"] = i + 1
                self.update_status(status)
                
                if not self.execute_parallel_group(group):
                    status["status"] = "failed"
                    status["failed_at"] = datetime.now().isoformat()
                    self.update_status(status)
                    return False
                
                status["completed_tasks"].extend(group["tasks"])
                self.update_status(status)
            
            # 성공 완료
            end_time = time.time()
            duration = end_time - start_time
            
            status.update({
                "status": "completed",
                "completed_at": datetime.now().isoformat(),
                "duration_seconds": duration,
                "total_tasks": len(status["completed_tasks"])
            })
            
            self.update_status(status)
            
            print(f"Workflow completed in {duration:.1f} seconds")
            return True
            
        except Exception as e:
            status["status"] = "error"
            status["error"] = str(e)
            status["failed_at"] = datetime.now().isoformat()
            self.update_status(status)
            print(f"Workflow failed: {e}")
            return False
        
        finally:
            self.running = False
    
    def get_status(self) -> Dict:
        """현재 워크플로우 상태 조회"""
        if not os.path.exists(self.status_file):
            return {"status": "not_started"}
        
        with open(self.status_file, 'r', encoding='utf-8') as f:
            return json.load(f)

def main():
    if len(sys.argv) != 3:
        print("Usage: python workflow-orchestrator.py <command> <feature_dir>")
        print("Commands: run, status")
        sys.exit(1)
    
    command = sys.argv[1]
    feature_dir = sys.argv[2]
    
    if not os.path.exists(feature_dir):
        print(f"Error: Feature directory not found: {feature_dir}")
        sys.exit(1)
    
    orchestrator = WorkflowOrchestrator(feature_dir)
    
    if command == "run":
        print("Starting multi-agent workflow...")
        
        if orchestrator.run_workflow():
            print("Workflow completed successfully")
            sys.exit(0)
        else:
            print("Workflow failed")
            sys.exit(1)
    
    elif command == "status":
        status = orchestrator.get_status()
        
        print("Workflow Status:")
        print(f"  Status: {status.get('status', 'unknown')}")
        
        if "started_at" in status:
            print(f"  Started: {status['started_at']}")
        
        if "current_group" in status:
            print(f"  Progress: {status['current_group']}/{status['total_groups']} groups")
        
        if "completed_tasks" in status:
            print(f"  Completed tasks: {len(status['completed_tasks'])}")
        
        if "duration_seconds" in status:
            print(f"  Duration: {status['duration_seconds']:.1f}s")
    
    else:
        print(f"Unknown command: {command}")
        sys.exit(1)

if __name__ == "__main__":
    main()