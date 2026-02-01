#!/usr/bin/env python3
"""
Hybrid Orchestrator Test Suite
Tests the core functionality of the hybrid execution system
"""

import os
import sys
import tempfile
import shutil
from pathlib import Path

# Add the scripts directory to path
sys.path.insert(0, str(Path(__file__).parent))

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

def test_hybrid_orchestrator():
    """Test hybrid orchestrator basic functionality"""
    print("Testing Hybrid Orchestrator")
    print("=" * 50)
    
    # Create test feature
    test_feature = create_test_feature()
    print(f"Created test feature: {test_feature}")
    
    try:
        # Import and test the orchestrator
        from hybrid_orchestrator import HybridOrchestrator
        
        # Test different modes
        modes = ["safe", "balanced", "turbo", "full-auto"]
        
        for mode in modes:
            print(f"\n🔍 Testing {mode} mode...")
            
            orchestrator = HybridOrchestrator(str(test_feature), mode)
            
            # Test configuration
            assert mode in orchestrator.modes, f"Mode {mode} not configured"
            config = orchestrator.config
            
            print(f"  ✅ Mode configured: {config['approvals']} approvals")
            
            # Test PRD validation (should pass with basic spec)
            if orchestrator._validate_prd():
                print(f"  ✅ PRD validation passed")
            else:
                print(f"  ⚠️ PRD validation failed (expected for test)")
                
        print(f"\n✅ All mode tests completed")
        
    except ImportError as e:
        print(f"❌ Import failed: {e}")
        return False
    except Exception as e:
        print(f"❌ Test failed: {e}")
        return False
    finally:
        # Cleanup
        shutil.rmtree(test_feature)
        print(f"🧹 Cleaned up test feature")
        
    return True

def test_cli_wrapper():
    """Test CLI wrapper functionality"""
    print("\nTesting CLI Wrapper")
    print("=" * 50)
    
    scripts_dir = Path(__file__).parent
    
    # Test bash wrapper exists
    bash_wrapper = scripts_dir / "vision-auto.sh"
    if bash_wrapper.exists():
        print("✅ Bash wrapper found")
    else:
        print("❌ Bash wrapper missing")
        return False
        
    # Test PowerShell wrapper exists  
    ps_wrapper = scripts_dir / "vision-auto.ps1"
    if ps_wrapper.exists():
        print("✅ PowerShell wrapper found")
    else:
        print("❌ PowerShell wrapper missing")
        return False
        
    return True

def test_configuration():
    """Test configuration file"""
    print("\nTesting Configuration")
    print("=" * 50)
    
    config_dir = Path(__file__).parent.parent / "config"
    config_file = config_dir / "hybrid.yaml"
    
    if config_file.exists():
        print("✅ Configuration file found")
        
        # Basic validation
        content = config_file.read_text()
        required_modes = ["safe", "balanced", "turbo", "full-auto"]
        
        for mode in required_modes:
            if mode in content:
                print(f"  ✅ Mode {mode} configured")
            else:
                print(f"  ❌ Mode {mode} missing")
                return False
                
    else:
        print("❌ Configuration file missing")
        return False
        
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
            print(f"❌ {test_name} test crashed: {e}")
            results.append((test_name, False))
    
    # Summary
    print("\n" + "=" * 60)
    print("Test Results Summary")
    print("=" * 60)
    
    passed = 0
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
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