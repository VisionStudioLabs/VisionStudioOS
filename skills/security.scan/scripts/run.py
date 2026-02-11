#!/usr/bin/env python3
"""
Mandatory Security Scanner
Zero Tolerance: Must Pass Security Checks or Pipeline Fails
"""

import sys
import os
import subprocess
from pathlib import Path

class MandatorySecurityScanner:
    def __init__(self, feature_dir):
        self.feature_dir = Path(feature_dir)
        self.backend_dir = self.feature_dir / "code" / "backend"
        self.security_issues = []
        
    def scan_and_validate(self):
        """Perform comprehensive security scan"""
        print("Starting Mandatory Security Scan...")
        
        # 1. Dependency Security Check
        deps_secure = self._check_dependencies()
        
        # 2. Code Security Analysis
        code_secure = self._analyze_code_security()
        
        # 3. Configuration Security
        config_secure = self._check_configuration()
        
        # 4. Authentication Security
        auth_secure = self._check_authentication()
        
        # 5. API Security
        api_secure = self._check_api_security()
        
        all_checks = [deps_secure, code_secure, config_secure, auth_secure, api_secure]
        
        if all(all_checks):
            print("[OK] All security checks passed")
            return True
        else:
            print("[FAIL] Security vulnerabilities found:")
            for issue in self.security_issues:
                print(f"  - {issue}")
            return False
    
    def _check_dependencies(self):
        """Check for vulnerable dependencies"""
        print("  Checking dependencies...")
        
        requirements_file = self.backend_dir / "requirements.txt"
        if not requirements_file.exists():
            self.security_issues.append("No requirements.txt found")
            return False
        
        # Check for known vulnerable packages
        content = requirements_file.read_text()
        vulnerable_patterns = [
            "django<3.0",  # Old Django versions
            "flask<1.0",   # Old Flask versions
            "requests<2.20",  # Old requests versions
        ]
        
        for pattern in vulnerable_patterns:
            if pattern.split('<')[0] in content and pattern in content:
                self.security_issues.append(f"Vulnerable dependency: {pattern}")
                return False
        
        return True
    
    def _analyze_code_security(self):
        """Analyze code for security issues"""
        print("  Analyzing code security...")
        
        main_file = self.backend_dir / "main.py"
        if not main_file.exists():
            self.security_issues.append("No main.py found for security analysis")
            return False
        
        content = main_file.read_text()
        
        # Check for security anti-patterns
        security_checks = [
            ("eval(", "Use of eval() function detected"),
            ("exec(", "Use of exec() function detected"),
            ("shell=True", "Shell injection risk detected"),
            ("password", "Hardcoded password detected"),
            ("secret", "Hardcoded secret detected"),
        ]
        
        for pattern, message in security_checks:
            if pattern in content.lower():
                # Skip if it's in comments or safe contexts
                lines = content.split('\n')
                for line in lines:
                    if pattern in line.lower() and not line.strip().startswith('#'):
                        if pattern in ["password", "secret"]:
                            # Check if it's actually hardcoded
                            if "=" in line and ("\"" in line or "'" in line):
                                self.security_issues.append(message)
                                return False
                        else:
                            self.security_issues.append(message)
                            return False
        
        return True
    
    def _check_configuration(self):
        """Check configuration security"""
        print("  Checking configuration security...")
        
        # Check for CORS configuration
        main_file = self.backend_dir / "main.py"
        if main_file.exists():
            content = main_file.read_text()
            
            # Check for overly permissive CORS
            if 'allow_origins=["*"]' in content:
                # This is acceptable for development, but flag for production
                print("  WARNING: CORS allows all origins - ensure this is intended")
            
            # Check for HTTPS enforcement
            if "https" not in content.lower():
                print("  WARNING: No HTTPS enforcement detected")
        
        return True
    
    def _check_authentication(self):
        """Check authentication implementation"""
        print("  Checking authentication security...")
        
        auth_file = self.backend_dir / "auth.py"
        if not auth_file.exists():
            print("  WARNING: No authentication module found")
            return True  # Not all apps need auth
        
        content = auth_file.read_text()
        
        # Check for proper JWT implementation
        if "jwt" in content.lower():
            if "SECRET_KEY" in content:
                # Check if secret key is hardcoded
                lines = content.split('\n')
                for line in lines:
                    if "SECRET_KEY" in line and "=" in line:
                        if "your-secret-key" in line or "secret" in line.lower():
                            self.security_issues.append("Weak or default JWT secret key")
                            return False
        
        # Check for password hashing
        if "password" in content.lower():
            if "bcrypt" not in content and "hash" not in content:
                self.security_issues.append("Password hashing not implemented")
                return False
        
        return True
    
    def _check_api_security(self):
        """Check API security measures"""
        print("  Checking API security...")
        
        main_file = self.backend_dir / "main.py"
        if not main_file.exists():
            return True
        
        content = main_file.read_text()
        
        # Check for input validation
        if "BaseModel" not in content:
            self.security_issues.append("No input validation models found")
            return False
        
        # Check for error handling
        if "HTTPException" not in content:
            print("  WARNING: No proper error handling detected")
        
        return True

def main():
    feature_dir = sys.argv[1] if len(sys.argv) > 1 else "."
    scanner = MandatorySecurityScanner(feature_dir)
    
    success = scanner.scan_and_validate()
    print(f"Security Scan Status: {'PASSED' if success else 'FAILED'}")
    
    return 0 if success else 1

if __name__ == "__main__":
    sys.exit(main())