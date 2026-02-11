#!/usr/bin/env python3
"""
Mandatory Performance Test
Zero Tolerance: Must Meet Performance Requirements
"""

import sys
import time
from pathlib import Path

class MandatoryPerformanceTest:
    def __init__(self, feature_dir):
        self.feature_dir = Path(feature_dir)
        self.performance_issues = []
        
    def run_performance_tests(self):
        """Run comprehensive performance tests"""
        print("Starting Mandatory Performance Tests...")
        
        # 1. Code Performance Analysis
        code_perf = self._analyze_code_performance()
        
        # 2. Build Performance Test
        build_perf = self._test_build_performance()
        
        # 3. Memory Usage Test
        memory_ok = self._test_memory_usage()
        
        all_tests = [code_perf, build_perf, memory_ok]
        
        if all(all_tests):
            print("All performance tests passed")
            return True
        else:
            print("Performance tests failed:")
            for issue in self.performance_issues:
                print(f"  - {issue}")
            return False
    
    def _analyze_code_performance(self):
        """Analyze code for performance issues"""
        print("  Analyzing code performance...")
        
        backend_dir = self.feature_dir / "code" / "backend"
        if not backend_dir.exists():
            return True
        
        # Check for performance anti-patterns
        python_files = list(backend_dir.glob("*.py"))
        for py_file in python_files:
            content = py_file.read_text()
            
            # Check for inefficient patterns
            if "for" in content and "in range(len(" in content:
                self.performance_issues.append(f"Inefficient loop in {py_file.name}")
                return False
            
            # Check for synchronous operations in async functions
            if "async def" in content and "time.sleep(" in content:
                self.performance_issues.append(f"Blocking operation in async function in {py_file.name}")
                return False
        
        return True
    
    def _test_build_performance(self):
        """Test build performance"""
        print("  Testing build performance...")
        
        dockerfile = self.feature_dir / "code" / "backend" / "Dockerfile"
        if not dockerfile.exists():
            return True
        
        # Check Dockerfile for performance optimizations
        content = dockerfile.read_text()
        
        # Check for layer optimization
        if content.count("RUN") > 5:
            self.performance_issues.append("Too many Docker layers - consolidate RUN commands")
            return False
        
        return True
    
    def _test_memory_usage(self):
        """Test memory usage patterns"""
        print("  Checking memory usage patterns...")
        
        backend_dir = self.feature_dir / "code" / "backend"
        if not backend_dir.exists():
            return True
        
        requirements_file = backend_dir / "requirements.txt"
        if requirements_file.exists():
            content = requirements_file.read_text()
            
            # Check for memory-heavy dependencies
            heavy_deps = ["tensorflow", "torch", "pandas"]
            found_heavy = [dep for dep in heavy_deps if dep in content]
            
            if len(found_heavy) > 2:
                print(f"  Multiple heavy dependencies detected: {found_heavy}")
        
        return True

def main():
    feature_dir = sys.argv[1] if len(sys.argv) > 1 else "."
    tester = MandatoryPerformanceTest(feature_dir)
    
    success = tester.run_performance_tests()
    print(f"Performance Test Status: {'PASSED' if success else 'FAILED'}")
    
    return 0 if success else 1

if __name__ == "__main__":
    sys.exit(main())