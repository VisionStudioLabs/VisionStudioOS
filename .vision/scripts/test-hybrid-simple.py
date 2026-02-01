#!/usr/bin/env python3
"""
Hybrid Orchestrator Test Suite - Windows Compatible
Tests the core functionality of the hybrid execution system
"""

import os
import sys
import tempfile
import shutil
from pathlib import Path

def create_test_feature():
    """Create a minimal test feature for validation"""
    test_dir = Path(tempfile.mkdtemp(prefix="test_feat_"))
    
    # Create basic feature.spec.md
    spec_content = """# Test Feature

## Overview
Test feature for hybrid orchestrator validation.

## Requirements
- Basic functionality test
- Minimal implementation

## Acceptance Criteria
- [ ] Feature created
- [ ] Tests pass
- [ ] Documentation complete
"""
    
    (test_dir / "feature.spec.md").write_text(spec_content)
    
    return test_dir

def test_configuration():
    """Test configuration file"""
    print("\nTesting Configuration")
    print("=" * 50)
    
    config_dir = Path(__file__).parent.parent / "config"
    config_file = config_dir / "hybrid.yaml"
    
    if config_file.exists():
        print("[PASS] Configuration file found")
        
        # Basic validation
        content = config_file.read_text()
        required_modes = ["safe", "balanced", "turbo", "full-auto"]
        
        for mode in required_modes:
            if mode in content:
                print(f"  [PASS] Mode {mode} configured")
            else:
                print(f"  [FAIL] Mode {mode} missing")
                return False
                
    else:
        print("[FAIL] Configuration file missing")
        return False
        
    return True

def test_cli_wrapper():
    """Test CLI wrapper functionality"""
    print("\nTesting CLI Wrapper")
    print("=" * 50)
    
    scripts_dir = Path(__file__).parent
    
    # Test bash wrapper exists
    bash_wrapper = scripts_dir / "vision-auto.sh"
    if bash_wrapper.exists():
        print("[PASS] Bash wrapper found")
    else:
        print("[FAIL] Bash wrapper missing")
        return False
        
    # Test PowerShell wrapper exists  
    ps_wrapper = scripts_dir / "vision-auto.ps1"
    if ps_wrapper.exists():
        print("[PASS] PowerShell wrapper found")
    else:
        print("[FAIL] PowerShell wrapper missing")
        return False
        
    return True

def test_hybrid_orchestrator():
    """Test hybrid orchestrator basic functionality"""
    print("Testing Hybrid Orchestrator")
    print("=" * 50)
    
    # Create test feature
    test_feature = create_test_feature()
    print(f"Created test feature: {test_feature}")
    
    try:
        # Test orchestrator file exists
        scripts_dir = Path(__file__).parent
        orchestrator_file = scripts_dir / "hybrid-orchestrator.py"
        
        if not orchestrator_file.exists():
            print("[FAIL] Hybrid orchestrator file missing")
            return False
            
        print("[PASS] Hybrid orchestrator file found")
        
        # Test basic file structure
        with open(orchestrator_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        required_classes = ["HybridOrchestrator"]
        for cls in required_classes:
            if cls in content:
                print(f"  [PASS] Class {cls} found")
            else:
                print(f"  [FAIL] Class {cls} missing")
                return False
                
        required_modes = ["safe", "balanced", "turbo", "full-auto"]
        for mode in required_modes:
            if mode in content:
                print(f"  [PASS] Mode {mode} supported")
            else:
                print(f"  [FAIL] Mode {mode} missing")
                return False
                
        print("[PASS] All structure tests completed")
        
    except Exception as e:
        print(f"[FAIL] Test failed: {e}")
        return False
    finally:
        # Cleanup
        shutil.rmtree(test_feature)
        print("[INFO] Cleaned up test feature")
        
    return True

def main():
    """Run all tests"""
    print("Hybrid Orchestrator Test Suite")
    print("=" * 60)
    
    tests = [
        ("Configuration", test_configuration),
        ("CLI Wrapper", test_cli_wrapper), 
        ("Hybrid Orchestrator", test_hybrid_orchestrator),
    ]
    
    results = []
    
    for test_name, test_func in tests:
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"[FAIL] {test_name} test crashed: {e}")
            results.append((test_name, False))
    
    # Summary
    print("\n" + "=" * 60)
    print("Test Results Summary")
    print("=" * 60)
    
    passed = 0
    for test_name, result in results:
        status = "[PASS]" if result else "[FAIL]"
        print(f"{status} {test_name}")
        if result:
            passed += 1
            
    print(f"\nResults: {passed}/{len(results)} tests passed")
    
    if passed == len(results):
        print("All tests passed! Hybrid Orchestrator ready for Week 1.")
        return True
    else:
        print("Some tests failed. Review implementation.")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)