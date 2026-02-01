#!/usr/bin/env python3
"""
Test Suite for Task Dependency Resolver - Vision OS v4.2
의존성 해결기 테스트

Purpose: Task 의존성 해결 및 병렬 실행 최적화 검증
"""

import json
import os
import sys
import tempfile
import shutil
from pathlib import Path

# 테스트용 임시 디렉토리 생성
def create_test_feature():
    """테스트용 feature 디렉토리 생성"""
    temp_dir = tempfile.mkdtemp(prefix="test_feat_")
    
    # feature.dependencies.json 생성
    dependencies = {
        "tasks": {
            "TASK-001": {
                "title": "Design tokens",
                "role": "Designer",
                "depends_on": []
            },
            "TASK-002": {
                "title": "Design map", 
                "role": "Designer",
                "depends_on": []
            },
            "TASK-003": {
                "title": "Dev scaffold",
                "role": "Developer", 
                "depends_on": ["TASK-001", "TASK-002"]
            },
            "TASK-004": {
                "title": "Dev checklist",
                "role": "Developer",
                "depends_on": ["TASK-003"]
            },
            "TASK-005": {
                "title": "Test plan",
                "role": "Tester",
                "depends_on": ["TASK-003"]
            }
        }
    }
    
    deps_file = os.path.join(temp_dir, "feature.dependencies.json")
    with open(deps_file, 'w') as f:
        json.dump(dependencies, f, indent=2)
    
    return temp_dir

def test_dependency_resolution():
    """의존성 해결 테스트"""
    print("Testing dependency resolution...")
    
    # 테스트 feature 생성
    test_dir = create_test_feature()
    
    try:
        # 의존성 해결기 실행
        script_path = os.path.join(os.path.dirname(__file__), "task-dependency-resolver.py")
        
        import subprocess
        result = subprocess.run([
            sys.executable, script_path, test_dir
        ], capture_output=True, text=True)
        
        if result.returncode != 0:
            print(f"❌ Dependency resolution failed: {result.stderr}")
            return False
        
        # 실행 계획 파일 확인
        plan_file = os.path.join(test_dir, "feature.execution.plan.json")
        if not os.path.exists(plan_file):
            print("❌ Execution plan file not created")
            return False
        
        # 계획 내용 검증
        with open(plan_file, 'r') as f:
            plan = json.load(f)
        
        # 기본 구조 검증
        required_keys = ["total_tasks", "parallel_groups", "estimated_time", "execution_order"]
        for key in required_keys:
            if key not in plan:
                print(f"❌ Missing key in plan: {key}")
                return False
        
        # Task 수 검증
        if plan["total_tasks"] != 5:
            print(f"❌ Expected 5 tasks, got {plan['total_tasks']}")
            return False
        
        # 병렬 그룹 검증 (TASK-001, TASK-002는 병렬 실행 가능)
        if plan["parallel_groups"] < 2:
            print(f"❌ Expected at least 2 parallel groups, got {plan['parallel_groups']}")
            return False
        
        # 첫 번째 그룹이 병렬인지 확인
        first_group = plan["execution_order"][0]
        if not first_group["parallel"]:
            print("❌ First group should be parallel (TASK-001, TASK-002)")
            return False
        
        if len(first_group["tasks"]) != 2:
            print(f"❌ First group should have 2 tasks, got {len(first_group['tasks'])}")
            return False
        
        print("✅ Dependency resolution test passed")
        return True
        
    finally:
        # 임시 디렉토리 정리
        shutil.rmtree(test_dir)

def test_circular_dependency():
    """순환 의존성 감지 테스트"""
    print("Testing circular dependency detection...")
    
    temp_dir = tempfile.mkdtemp(prefix="test_circular_")
    
    try:
        # 순환 의존성이 있는 dependencies 생성
        dependencies = {
            "tasks": {
                "TASK-001": {
                    "title": "Task A",
                    "depends_on": ["TASK-002"]
                },
                "TASK-002": {
                    "title": "Task B", 
                    "depends_on": ["TASK-003"]
                },
                "TASK-003": {
                    "title": "Task C",
                    "depends_on": ["TASK-001"]  # 순환!
                }
            }
        }
        
        deps_file = os.path.join(temp_dir, "feature.dependencies.json")
        with open(deps_file, 'w') as f:
            json.dump(dependencies, f, indent=2)
        
        # 의존성 해결기 실행
        script_path = os.path.join(os.path.dirname(__file__), "task-dependency-resolver.py")
        
        import subprocess
        result = subprocess.run([
            sys.executable, script_path, temp_dir
        ], capture_output=True, text=True)
        
        # 순환 의존성이 감지되어 실패해야 함
        if result.returncode == 0:
            print("❌ Circular dependency not detected")
            return False
        
        # 에러 메시지에 "Circular dependencies" 포함되어야 함
        if "Circular dependencies" not in result.stdout:
            print(f"❌ Expected circular dependency error, got: {result.stdout}")
            return False
        
        print("✅ Circular dependency detection test passed")
        return True
        
    finally:
        shutil.rmtree(temp_dir)

def test_task_manager():
    """Task Manager 테스트"""
    print("Testing task manager...")
    
    temp_dir = tempfile.mkdtemp(prefix="test_task_mgr_")
    
    try:
        # Task Manager 스크립트 경로
        script_path = os.path.join(os.path.dirname(__file__), "task-manager.py")
        
        import subprocess
        
        # Task 생성 테스트
        result = subprocess.run([
            sys.executable, script_path, "create", temp_dir, "Test Task", "Developer"
        ], capture_output=True, text=True)
        
        if result.returncode != 0:
            print(f"❌ Task creation failed: {result.stderr}")
            return False
        
        # Task ID 추출
        output_lines = result.stdout.strip().split('\n')
        task_id = None
        for line in output_lines:
            if line.startswith("Task created:"):
                task_id = line.split(":")[1].strip()
                break
        
        if not task_id:
            print("❌ Task ID not found in output")
            return False
        
        # Task 상태 조회 테스트
        result = subprocess.run([
            sys.executable, script_path, "status", task_id
        ], capture_output=True, text=True, cwd=temp_dir)
        
        if result.returncode != 0:
            print(f"❌ Task status query failed: {result.stderr}")
            return False
        
        if "Status: pending" not in result.stdout:
            print("❌ Task status should be 'pending'")
            return False
        
        # Task 완료 테스트
        result = subprocess.run([
            sys.executable, script_path, "complete", task_id, "test.artifact"
        ], capture_output=True, text=True, cwd=temp_dir)
        
        if result.returncode != 0:
            print(f"❌ Task completion failed: {result.stderr}")
            return False
        
        # 완료 상태 확인
        result = subprocess.run([
            sys.executable, script_path, "status", task_id
        ], capture_output=True, text=True, cwd=temp_dir)
        
        if "Status: completed" not in result.stdout:
            print("❌ Task status should be 'completed'")
            return False
        
        print("✅ Task manager test passed")
        return True
        
    finally:
        shutil.rmtree(temp_dir)

def main():
    """메인 테스트 실행"""
    print("Task Dependency Resolver Test Suite")
    print("=" * 50)
    
    tests = [
        test_dependency_resolution,
        test_circular_dependency,
        test_task_manager
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        try:
            if test():
                passed += 1
            print()
        except Exception as e:
            print(f"❌ Test failed with exception: {e}")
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