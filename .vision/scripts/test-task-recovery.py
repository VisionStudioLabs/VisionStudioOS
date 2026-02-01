#!/usr/bin/env python3
"""
Test Suite for Task Recovery - Vision OS v4.2
Task 실패 복구 시스템 테스트

Purpose: Task Recovery Manager 검증
"""

import json
import os
import sys
import tempfile
import shutil

def create_test_feature():
    """테스트용 feature 디렉토리 생성"""
    temp_dir = tempfile.mkdtemp(prefix="test_recovery_")
    
    # 테스트 파일 생성
    with open(os.path.join(temp_dir, "feature.spec.md"), 'w') as f:
        f.write("# Test Feature\n\nTest recovery system")
    
    return temp_dir

def test_successful_execution():
    """성공적인 실행 테스트"""
    print("Testing successful task execution...")
    
    test_dir = create_test_feature()
    
    try:
        script_path = os.path.join(os.path.dirname(__file__), "task-recovery.py")
        
        import subprocess
        result = subprocess.run([
            sys.executable, script_path, "test-success", test_dir, "TASK-SUCCESS"
        ], capture_output=True, text=True)
        
        if result.returncode != 0:
            print(f"[FAIL] Successful execution test failed: {result.stderr}")
            return False
        
        if "Result: success" not in result.stdout:
            print(f"[FAIL] Expected success result: {result.stdout}")
            return False
        
        if "Attempts: 1" not in result.stdout:
            print(f"[FAIL] Expected 1 attempt: {result.stdout}")
            return False
        
        print("[PASS] Successful execution test passed")
        return True
        
    except Exception as e:
        print(f"[FAIL] Test failed with exception: {e}")
        return False
    finally:
        shutil.rmtree(test_dir)

def test_retry_mechanism():
    """재시도 메커니즘 테스트"""
    print("Testing retry mechanism...")
    
    test_dir = create_test_feature()
    
    try:
        script_path = os.path.join(os.path.dirname(__file__), "task-recovery.py")
        
        import subprocess
        result = subprocess.run([
            sys.executable, script_path, "test-retry", test_dir, "TASK-RETRY"
        ], capture_output=True, text=True)
        
        if result.returncode != 0:
            print(f"[FAIL] Retry test failed: {result.stderr}")
            return False
        
        # 최종적으로 성공해야 함
        if "Result: success" not in result.stdout:
            print(f"[FAIL] Expected eventual success: {result.stdout}")
            return False
        
        # 3번 시도해야 함 (2번 실패 + 1번 성공)
        if "Attempts: 3" not in result.stdout:
            print(f"[FAIL] Expected 3 attempts: {result.stdout}")
            return False
        
        print("[PASS] Retry mechanism test passed")
        return True
        
    except Exception as e:
        print(f"[FAIL] Test failed with exception: {e}")
        return False
    finally:
        shutil.rmtree(test_dir)

def test_permanent_failure():
    """영구적 실패 테스트"""
    print("Testing permanent failure handling...")
    
    test_dir = create_test_feature()
    
    try:
        script_path = os.path.join(os.path.dirname(__file__), "task-recovery.py")
        
        import subprocess
        result = subprocess.run([
            sys.executable, script_path, "test-failure", test_dir, "TASK-FAIL"
        ], capture_output=True, text=True)
        
        if result.returncode != 0:
            print(f"[FAIL] Permanent failure test failed: {result.stderr}")
            return False
        
        # 영구적 실패로 판정되어야 함
        if "Result: failed_permanent" not in result.stdout:
            print(f"[FAIL] Expected permanent failure: {result.stdout}")
            return False
        
        # 1번만 시도해야 함 (재시도 불가능)
        if "Attempts: 1" not in result.stdout:
            print(f"[FAIL] Expected 1 attempt only: {result.stdout}")
            return False
        
        print("[PASS] Permanent failure test passed")
        return True
        
    except Exception as e:
        print(f"[FAIL] Test failed with exception: {e}")
        return False
    finally:
        shutil.rmtree(test_dir)

def test_recovery_history():
    """복구 이력 테스트"""
    print("Testing recovery history...")
    
    test_dir = create_test_feature()
    
    try:
        script_path = os.path.join(os.path.dirname(__file__), "task-recovery.py")
        
        import subprocess
        
        # 몇 개의 테스트 실행
        subprocess.run([
            sys.executable, script_path, "test-success", test_dir, "TASK-HIST-1"
        ], capture_output=True, text=True)
        
        subprocess.run([
            sys.executable, script_path, "test-failure", test_dir, "TASK-HIST-2"
        ], capture_output=True, text=True)
        
        # 이력 조회
        result = subprocess.run([
            sys.executable, script_path, "history", test_dir
        ], capture_output=True, text=True)
        
        if result.returncode != 0:
            print(f"[FAIL] History query failed: {result.stderr}")
            return False
        
        # 실행된 Task들이 이력에 있어야 함
        if "TASK-HIST-2" not in result.stdout:
            print(f"[FAIL] Task not found in history: {result.stdout}")
            return False
        
        print("[PASS] Recovery history test passed")
        return True
        
    except Exception as e:
        print(f"[FAIL] Test failed with exception: {e}")
        return False
    finally:
        shutil.rmtree(test_dir)

def main():
    """메인 테스트 실행"""
    print("Task Recovery Test Suite")
    print("=" * 50)
    
    tests = [
        test_successful_execution,
        test_retry_mechanism,
        test_permanent_failure,
        test_recovery_history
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