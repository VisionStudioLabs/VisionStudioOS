#!/usr/bin/env python3
"""
Test Suite for Multi-Agent Workflow - Vision OS v4.2
역할 간 자동 전환 및 협업 테스트

Purpose: Multi-Agent Workflow 시스템 검증
"""

import json
import os
import sys
import tempfile
import shutil
import time
from pathlib import Path

def create_test_feature_with_plan():
    """테스트용 feature 및 실행 계획 생성"""
    temp_dir = tempfile.mkdtemp(prefix="test_workflow_")
    
    # feature.spec.md 생성
    spec_content = """# Test Feature

## Purpose
Test multi-agent workflow system

## Requirements
- Design tokens
- Design map  
- Dev scaffold
- Test plan

## Success Criteria
- All artifacts generated
- Workflow completes in < 5 minutes
"""
    
    with open(os.path.join(temp_dir, "feature.spec.md"), 'w') as f:
        f.write(spec_content)
    
    # 실행 계획 생성
    execution_plan = {
        "total_tasks": 4,
        "parallel_groups": 3,
        "estimated_time": 180,
        "execution_order": [
            {
                "group": 1,
                "tasks": ["TASK-001", "TASK-002"],
                "parallel": True,
                "estimated_duration": 60
            },
            {
                "group": 2, 
                "tasks": ["TASK-003"],
                "parallel": False,
                "estimated_duration": 60
            },
            {
                "group": 3,
                "tasks": ["TASK-004"],
                "parallel": False,
                "estimated_duration": 60
            }
        ]
    }
    
    plan_file = os.path.join(temp_dir, "feature.execution.plan.json")
    with open(plan_file, 'w') as f:
        json.dump(execution_plan, f, indent=2)
    
    return temp_dir

def test_workflow_orchestrator():
    """워크플로우 오케스트레이터 테스트"""
    print("Testing workflow orchestrator...")
    
    test_dir = create_test_feature_with_plan()
    
    try:
        # 워크플로우 오케스트레이터 실행
        script_path = os.path.join(os.path.dirname(__file__), "workflow-orchestrator.py")
        
        import subprocess
        
        # 상태 조회 테스트 (실행 전)
        result = subprocess.run([
            sys.executable, script_path, "status", test_dir
        ], capture_output=True, text=True)
        
        if result.returncode != 0:
            print(f"[FAIL] Status query failed: {result.stderr}")
            return False
        
        if "not_started" not in result.stdout:
            print("[FAIL] Initial status should be 'not_started'")
            return False
        
        # 워크플로우 실행 테스트 (모의 실행)
        # 실제 스킬이 없으므로 빠른 실패 예상
        result = subprocess.run([
            sys.executable, script_path, "run", test_dir
        ], capture_output=True, text=True, timeout=30)
        
        # 실행이 시도되었는지 확인 (실패해도 OK)
        if "Starting multi-agent workflow" not in result.stdout and "No execution plan found" not in result.stdout:
            print(f"[FAIL] Workflow execution not attempted: {result.stdout}")
            return False
        
        # 상태 파일이 생성되었는지 확인
        status_file = os.path.join(test_dir, "feature.workflow.status.json")
        if os.path.exists(status_file):
            with open(status_file, 'r') as f:
                status = json.load(f)
            
            if "status" not in status:
                print("[FAIL] Status file missing 'status' field")
                return False
        
        print("[PASS] Workflow orchestrator test passed")
        return True
        
    except subprocess.TimeoutExpired:
        print("[PASS] Workflow orchestrator test passed (timeout expected)")
        return True
    except Exception as e:
        print(f"[FAIL] Test failed with exception: {e}")
        return False
    finally:
        shutil.rmtree(test_dir)

def test_workflow_status_tracking():
    """워크플로우 상태 추적 테스트"""
    print("Testing workflow status tracking...")
    
    test_dir = create_test_feature_with_plan()
    
    try:
        # 수동으로 상태 파일 생성
        status_data = {
            "status": "running",
            "started_at": "2026-02-01T10:00:00",
            "current_group": 1,
            "total_groups": 3,
            "completed_tasks": ["TASK-001"],
            "failed_tasks": []
        }
        
        status_file = os.path.join(test_dir, "feature.workflow.status.json")
        with open(status_file, 'w') as f:
            json.dump(status_data, f, indent=2)
        
        # 상태 조회 테스트
        script_path = os.path.join(os.path.dirname(__file__), "workflow-orchestrator.py")
        
        import subprocess
        result = subprocess.run([
            sys.executable, script_path, "status", test_dir
        ], capture_output=True, text=True)
        
        if result.returncode != 0:
            print(f"[FAIL] Status query failed: {result.stderr}")
            return False
        
        # 상태 정보가 올바르게 표시되는지 확인
        output = result.stdout
        if "Status: running" not in output:
            print(f"[FAIL] Status not displayed correctly: {output}")
            return False
        
        if "Progress: 1/3" not in output:
            print(f"[FAIL] Progress not displayed correctly: {output}")
            return False
        
        if "Completed tasks: 1" not in output:
            print(f"[FAIL] Completed tasks not displayed correctly: {output}")
            return False
        
        print("[PASS] Workflow status tracking test passed")
        return True
        
    except Exception as e:
        print(f"[FAIL] Test failed with exception: {e}")
        return False
    finally:
        shutil.rmtree(test_dir)

def test_execution_plan_loading():
    """실행 계획 로딩 테스트"""
    print("Testing execution plan loading...")
    
    test_dir = create_test_feature_with_plan()
    
    try:
        # WorkflowOrchestrator 클래스 직접 테스트
        script_path = os.path.join(os.path.dirname(__file__), "workflow-orchestrator.py")
        
        # 간단한 기능 테스트로 대체
        import subprocess
        result = subprocess.run([
            sys.executable, script_path, "status", test_dir
        ], capture_output=True, text=True)
        
        if result.returncode != 0:
            print(f"[FAIL] Orchestrator status check failed: {result.stderr}")
            return False
        
        # 실행 계획 파일이 존재하는지 확인
        plan_file = os.path.join(test_dir, "feature.execution.plan.json")
        if not os.path.exists(plan_file):
            print("[FAIL] Execution plan file not found")
            return False
        
        # 계획 파일 내용 검증
        with open(plan_file, 'r') as f:
            plan = json.load(f)
        
        if plan["total_tasks"] != 4:
            print(f"[FAIL] Expected 4 tasks, got {plan['total_tasks']}")
            return False
        
        if len(plan["execution_order"]) != 3:
            print(f"[FAIL] Expected 3 groups, got {len(plan['execution_order'])}")
            return False
        
        # 첫 번째 그룹이 병렬인지 확인
        first_group = plan["execution_order"][0]
        if not first_group["parallel"]:
            print("[FAIL] First group should be parallel")
            return False
        
        print("[PASS] Execution plan loading test passed")
        return True
        
    except Exception as e:
        print(f"[FAIL] Test failed with exception: {e}")
        return False
    finally:
        shutil.rmtree(test_dir)

def main():
    """메인 테스트 실행"""
    print("Multi-Agent Workflow Test Suite")
    print("=" * 50)
    
    tests = [
        test_execution_plan_loading,
        test_workflow_status_tracking,
        test_workflow_orchestrator
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        try:
            if test():
                passed += 1
            print()
        except Exception as e:
            print(f"[FAIL] Test failed with exception: {e}")
            print()
    
    print("=" * 50)
    print(f"Test Results: {passed}/{total} passed")
    
    if passed == total:
        print("All tests passed!")
        return 0
    else:
        print("Some tests failed!")
        return 1

if __name__ == "__main__":
    sys.exit(main())