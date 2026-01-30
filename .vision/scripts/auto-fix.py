#!/usr/bin/env python3
"""
Auto-Fix - Automatically fix common gate errors
"""

import sys
from pathlib import Path

class AutoFix:
    def __init__(self, feature_dir):
        self.feature_dir = Path(feature_dir)
        self.spec_file = self.feature_dir / "feature.spec.md"
    
    def fix(self, error_code, dry_run=False):
        """Apply fix for error code"""
        fixes = {
            "E001": self._fix_missing_purpose,
            "E002": self._fix_missing_requirements,
            "E003": self._fix_missing_success_criteria,
            "E020": self._fix_missing_shipped
        }
        
        if error_code not in fixes:
            print(f"No auto-fix available for {error_code}")
            return False
        
        if dry_run:
            print(f"[DRY-RUN] Would apply fix for {error_code}")
            return True
        
        return fixes[error_code]()
    
    def _fix_missing_purpose(self):
        """Add Purpose section template"""
        template = "\n\n## Purpose\n\n**User:** [Who is this for?]\n**Pain:** [What problem does this solve?]\n**Why now:** [Why is this urgent?]\n"
        return self._append_to_spec(template)
    
    def _fix_missing_requirements(self):
        """Add Requirements section template"""
        template = "\n\n## Requirements\n\n### Functional\n1. [Requirement 1]\n2. [Requirement 2]\n\n### Non-Functional\n- Performance: [metric]\n- Security: [requirement]\n"
        return self._append_to_spec(template)
    
    def _fix_missing_success_criteria(self):
        """Add Success Criteria section template"""
        template = "\n\n## Success Criteria\n\n- [ ] [Measurable outcome 1]\n- [ ] [Measurable outcome 2]\n- [ ] [Measurable outcome 3]\n"
        return self._append_to_spec(template)
    
    def _fix_missing_shipped(self):
        """Create shipped.md template"""
        shipped_file = self.feature_dir / "shipped.md"
        template = f"""# Shipped

**Date:** [YYYY-MM-DD]
**Status:** COMPLETE

## Evidence
- [Evidence 1]
- [Evidence 2]

## Metrics
- [Metric 1]: [value]
- [Metric 2]: [value]
"""
        shipped_file.write_text(template)
        print(f"Created: {shipped_file}")
        return True
    
    def _append_to_spec(self, content):
        """Append content to spec file"""
        if not self.spec_file.exists():
            print(f"Error: {self.spec_file} not found")
            return False
        
        current = self.spec_file.read_text()
        self.spec_file.write_text(current + content)
        print(f"Updated: {self.spec_file}")
        return True

def main():
    if len(sys.argv) < 3:
        print("Usage: python auto-fix.py <feature-dir> <error-code> [--dry-run]")
        print("\nSupported codes: E001, E002, E003, E020")
        sys.exit(1)
    
    feature_dir = sys.argv[1]
    error_code = sys.argv[2]
    dry_run = "--dry-run" in sys.argv
    
    fixer = AutoFix(feature_dir)
    
    if fixer.fix(error_code, dry_run):
        print(f"[OK] Fixed {error_code}")
    else:
        print(f"[FAIL] Could not fix {error_code}")
        sys.exit(1)

if __name__ == "__main__":
    main()
