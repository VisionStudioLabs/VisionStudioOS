#!/usr/bin/env python3
"""
Test Suite for Context Optimizer - Vision OS v4.2
컨텍스트 최적화 테스트

Purpose: Context Window Optimization 시스템 검증
"""

import json
import os
import sys
import tempfile
import shutil

def create_test_feature_with_content():
    """테스트용 feature 및 다양한 컨텐츠 생성"""
    temp_dir = tempfile.mkdtemp(prefix="test_context_")
    
    # P0: 핵심 파일
    spec_content = """# Test Feature Specification

## Purpose
Test context optimization system with various file types and sizes.

## Requirements
- Large content files
- Multiple artifact types
- Different priority levels

## Success Criteria
- Context size reduced by 75%
- Critical files preserved
- Cache system working
""" * 10  # 큰 파일 생성
    
    with open(os.path.join(temp_dir, "feature.spec.md"), 'w') as f:
        f.write(spec_content)
    
    # P1: 현재 작업 파일
    tasks_content = """# Tasks

## TASK-001: Design tokens
- Status: completed
- Artifacts: design.tokens.md

## TASK-002: Dev scaffold  
- Status: in_progress
- Artifacts: dev.scaffold.md
""" * 5
    
    with open(os.path.join(temp_dir, "feature.tasks.md"), 'w') as f:
        f.write(tasks_content)
    
    # P2: 완료된 artifact (요약 대상)
    design_content = """# Design Tokens

## Colors
- Primary: #007bff
- Secondary: #6c757d
- Success: #28a745
- Danger: #dc3545

## Typography
- Font Family: Inter, sans-serif
- Font Sizes: 12px, 14px, 16px, 18px, 24px, 32px

## Spacing
- xs: 4px
- sm: 8px  
- md: 16px
- lg: 24px
- xl: 32px
""" * 20  # 큰 파일
    
    with open(os.path.join(temp_dir, "design.tokens.md"), 'w') as f:
        f.write(design_content)
    
    # P3: 로그 파일 (제거 대상)
    log_content = "Log entry " * 1000
    with open(os.path.join(temp_dir, "debug.log"), 'w') as f:
        f.write(log_content)
    
    return temp_dir

def test_context_optimization():
    """컨텍스트 최적화 테스트"""
    print("Testing context optimization...")
    
    test_dir = create_test_feature_with_content()
    
    try:
        # Context Optimizer 실행
        script_path = os.path.join(os.path.dirname(__file__), "context-optimizer.py")
        
        import subprocess
        result = subprocess.run([
            sys.executable, script_path, test_dir, "dev"
        ], capture_output=True, text=True)
        
        if result.returncode != 0:
            print(f"[FAIL] Context optimization failed: {result.stderr}")
            return False
        
        # 출력 파일 확인
        output_file = os.path.join(test_dir, "feature.context.optimized.json")
        if not os.path.exists(output_file):
            print("[FAIL] Optimized context file not created")
            return False
        
        # 최적화 결과 검증
        with open(output_file, 'r', encoding='utf-8') as f:
            context_data = json.load(f)
        
        # 압축률 확인 (최소 50% 압축)
        if context_data["compression_ratio"] < 50:
            print(f"[FAIL] Compression ratio too low: {context_data['compression_ratio']:.1f}%")
            return False
        
        # 파일 수 확인 (로그 파일 제외됨)
        file_paths = [f["path"] for f in context_data["files"]]
        log_files = [p for p in file_paths if "debug.log" in p]
        
        if log_files:
            print("[FAIL] Log files should be excluded")
            return False
        
        # 핵심 파일 보존 확인
        spec_files = [p for p in file_paths if "feature.spec.md" in p]
        if not spec_files:
            print("[FAIL] Critical files should be preserved")
            return False
        
        print("[PASS] Context optimization test passed")
        return True
        
    except Exception as e:
        print(f"[FAIL] Test failed with exception: {e}")
        return False
    finally:
        shutil.rmtree(test_dir)

def test_cache_system():
    """캐시 시스템 테스트"""
    print("Testing cache system...")
    
    test_dir = create_test_feature_with_content()
    
    try:
        script_path = os.path.join(os.path.dirname(__file__), "context-optimizer.py")
        
        import subprocess
        
        # 첫 번째 실행 (캐시 생성)
        result1 = subprocess.run([
            sys.executable, script_path, test_dir
        ], capture_output=True, text=True)
        
        if result1.returncode != 0:
            print(f"[FAIL] First optimization failed: {result1.stderr}")
            return False
        
        # 두 번째 실행 (캐시 사용)
        result2 = subprocess.run([
            sys.executable, script_path, test_dir
        ], capture_output=True, text=True)
        
        if result2.returncode != 0:
            print(f"[FAIL] Second optimization failed: {result2.stderr}")
            return False
        
        # 캐시 디렉토리 확인
        cache_dir = os.path.join(".vision", "context_cache")
        if not os.path.exists(cache_dir):
            print("[FAIL] Cache directory not created")
            return False
        
        # 캐시 파일 확인
        cache_files = os.listdir(cache_dir)
        if not cache_files:
            print("[FAIL] No cache files created")
            return False
        
        print("[PASS] Cache system test passed")
        return True
        
    except Exception as e:
        print(f"[FAIL] Test failed with exception: {e}")
        return False
    finally:
        shutil.rmtree(test_dir)

def test_size_limits():
    """크기 제한 테스트"""
    print("Testing size limits...")
    
    test_dir = create_test_feature_with_content()
    
    try:
        # 매우 큰 파일 생성
        huge_content = "Large content line\n" * 10000  # ~150KB
        with open(os.path.join(test_dir, "huge_file.md"), 'w') as f:
            f.write(huge_content)
        
        script_path = os.path.join(os.path.dirname(__file__), "context-optimizer.py")
        
        import subprocess
        result = subprocess.run([
            sys.executable, script_path, test_dir
        ], capture_output=True, text=True)
        
        if result.returncode != 0:
            print(f"[FAIL] Size limit test failed: {result.stderr}")
            return False
        
        # 결과 확인
        output_file = os.path.join(test_dir, "feature.context.optimized.json")
        with open(output_file, 'r', encoding='utf-8') as f:
            context_data = json.load(f)
        
        # 최대 크기 제한 확인 (50KB)
        if context_data["total_size"] > 60 * 1024:  # 여유분 포함
            print(f"[FAIL] Context size too large: {context_data['total_size']} bytes")
            return False
        
        print("[PASS] Size limits test passed")
        return True
        
    except Exception as e:
        print(f"[FAIL] Test failed with exception: {e}")
        return False
    finally:
        shutil.rmtree(test_dir)

def main():
    """메인 테스트 실행"""
    print("Context Optimizer Test Suite")
    print("=" * 50)
    
    tests = [
        test_context_optimization,
        test_cache_system,
        test_size_limits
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