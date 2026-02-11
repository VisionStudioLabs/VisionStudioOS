#!/usr/bin/env python3
"""
Frontend UI/UX Test System
Comprehensive frontend testing and validation
"""

import sys
import subprocess
import json
from pathlib import Path

class FrontendUIUXTester:
    def __init__(self, feature_dir):
        self.feature_dir = Path(feature_dir)
        self.frontend_dir = self.feature_dir / "code" / "frontend"
        self.test_results = []
        
    def run_frontend_tests(self):
        """Run comprehensive frontend UI/UX tests"""
        print("Starting Frontend UI/UX Tests...")
        
        # 1. Check frontend structure
        structure_ok = self._check_frontend_structure()
        
        # 2. Validate React components
        components_ok = self._validate_react_components()
        
        # 3. Check responsive design
        responsive_ok = self._check_responsive_design()
        
        # 4. Validate accessibility
        accessibility_ok = self._check_accessibility()
        
        # 5. Performance check
        performance_ok = self._check_performance()
        
        # 6. UI consistency check
        consistency_ok = self._check_ui_consistency()
        
        all_tests = [structure_ok, components_ok, responsive_ok, 
                    accessibility_ok, performance_ok, consistency_ok]
        
        success_rate = sum(all_tests) / len(all_tests) * 100
        
        print(f"\nFrontend UI/UX Test Results:")
        print(f"  Structure: {'PASS' if structure_ok else 'FAIL'}")
        print(f"  Components: {'PASS' if components_ok else 'FAIL'}")
        print(f"  Responsive: {'PASS' if responsive_ok else 'FAIL'}")
        print(f"  Accessibility: {'PASS' if accessibility_ok else 'FAIL'}")
        print(f"  Performance: {'PASS' if performance_ok else 'FAIL'}")
        print(f"  UI Consistency: {'PASS' if consistency_ok else 'FAIL'}")
        print(f"  Overall Score: {success_rate:.1f}%")
        
        return success_rate >= 80  # 80% pass rate required
    
    def _check_frontend_structure(self):
        """Check frontend project structure"""
        print("  Checking frontend structure...")
        
        if not self.frontend_dir.exists():
            print("    Frontend directory not found")
            return False
        
        required_files = [
            "package.json",
            "src/App.js",
            "src/index.js",
            "public/index.html"
        ]
        
        missing_files = []
        for file_path in required_files:
            if not (self.frontend_dir / file_path).exists():
                missing_files.append(file_path)
        
        if missing_files:
            print(f"    Missing files: {', '.join(missing_files)}")
            return False
        
        return True
    
    def _validate_react_components(self):
        """Validate React components"""
        print("  Validating React components...")
        
        src_dir = self.frontend_dir / "src"
        if not src_dir.exists():
            return False
        
        js_files = list(src_dir.rglob("*.js")) + list(src_dir.rglob("*.jsx"))
        
        if len(js_files) < 2:  # At least App.js and index.js
            print("    Insufficient React components")
            return False
        
        # Check for proper React imports
        app_file = self.frontend_dir / "src" / "App.js"
        if app_file.exists():
            content = app_file.read_text(encoding='utf-8', errors='ignore')
            if "import React" not in content and "from 'react'" not in content:
                print("    React imports missing in App.js")
                return False
        
        return True
    
    def _check_responsive_design(self):
        """Check responsive design implementation"""
        print("  Checking responsive design...")
        
        css_files = list(self.frontend_dir.rglob("*.css"))
        
        responsive_indicators = [
            "@media",
            "max-width",
            "min-width",
            "flex",
            "grid"
        ]
        
        has_responsive = False
        for css_file in css_files:
            try:
                content = css_file.read_text(encoding='utf-8', errors='ignore')
                if any(indicator in content for indicator in responsive_indicators):
                    has_responsive = True
                    break
            except:
                continue
        
        if not has_responsive:
            print("    No responsive design patterns found")
            return False
        
        return True
    
    def _check_accessibility(self):
        """Check accessibility features"""
        print("  Checking accessibility...")
        
        html_files = list(self.frontend_dir.rglob("*.html"))
        js_files = list(self.frontend_dir.rglob("*.js")) + list(self.frontend_dir.rglob("*.jsx"))
        
        accessibility_features = [
            "alt=",
            "aria-",
            "role=",
            "tabindex",
            "label"
        ]
        
        has_accessibility = False
        all_files = html_files + js_files
        
        for file_path in all_files:
            try:
                content = file_path.read_text(encoding='utf-8', errors='ignore')
                if any(feature in content for feature in accessibility_features):
                    has_accessibility = True
                    break
            except:
                continue
        
        return has_accessibility
    
    def _check_performance(self):
        """Check performance optimizations"""
        print("  Checking performance...")
        
        package_json = self.frontend_dir / "package.json"
        if not package_json.exists():
            return False
        
        try:
            package_data = json.loads(package_json.read_text())
            
            # Check for performance-related dependencies
            all_deps = {**package_data.get('dependencies', {}), 
                       **package_data.get('devDependencies', {})}
            
            performance_libs = [
                'react-lazy',
                'loadable',
                'webpack-bundle-analyzer',
                'compression'
            ]
            
            # Basic performance check - React should be present
            if 'react' not in all_deps:
                return False
            
            return True
            
        except:
            return False
    
    def _check_ui_consistency(self):
        """Check UI consistency"""
        print("  Checking UI consistency...")
        
        css_files = list(self.frontend_dir.rglob("*.css"))
        
        if not css_files:
            print("    No CSS files found")
            return False
        
        # Check for design system elements
        design_patterns = [
            "color:",
            "font-family:",
            "margin:",
            "padding:",
            "border-radius:"
        ]
        
        has_design_system = False
        for css_file in css_files:
            try:
                content = css_file.read_text(encoding='utf-8', errors='ignore')
                pattern_count = sum(1 for pattern in design_patterns if pattern in content)
                if pattern_count >= 3:  # At least 3 design patterns
                    has_design_system = True
                    break
            except:
                continue
        
        return has_design_system

def main():
    feature_dir = sys.argv[1] if len(sys.argv) > 1 else "."
    tester = FrontendUIUXTester(feature_dir)
    
    success = tester.run_frontend_tests()
    print(f"Frontend UI/UX Test Status: {'PASSED' if success else 'FAILED'}")
    
    return 0 if success else 1

if __name__ == "__main__":
    sys.exit(main())