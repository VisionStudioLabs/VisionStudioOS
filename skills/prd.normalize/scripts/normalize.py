#!/usr/bin/env python3
"""
PRD Normalize Script
Normalizes PRD documents and validates quality
"""

import json
import os
import re
import sys
from datetime import datetime
from pathlib import Path

class PRDNormalizer:
    def __init__(self, feature_dir):
        self.feature_dir = Path(feature_dir)
        self.prd_file = self.feature_dir / "feature.spec.md"
        self.report_file = self.feature_dir / "feature.prd.report.json"
        self.fixups_file = self.feature_dir / "feature.fixups.md"
        
    def normalize(self):
        """Main normalization process"""
        if not self.prd_file.exists():
            return self._error_result("PRD file not found")
            
        content = self.prd_file.read_text(encoding='utf-8')
        
        # Analyze sections
        sections = self._analyze_sections(content)
        
        # Calculate quality score
        score = self._calculate_score(sections)
        
        # Determine health status
        health = self._determine_health(score)
        
        # Generate warnings
        warnings = self._generate_warnings(sections, content)
        
        # Create report
        report = {
            "timestamp": datetime.now().isoformat(),
            "health": health,
            "score": score,
            "sections": sections,
            "warnings": warnings,
            "file_info": {
                "path": str(self.prd_file),
                "size": len(content),
                "lines": len(content.splitlines())
            }
        }
        
        # Write report
        self.report_file.write_text(json.dumps(report, indent=2), encoding='utf-8')
        
        # Generate fixups if needed
        if health in ["RED", "YELLOW"]:
            self._generate_fixups(warnings, sections)
            
        return report
    
    def _analyze_sections(self, content):
        """Analyze PRD sections"""
        sections = {}
        
        # Required sections
        required = [
            "Problem", "Solution", "Acceptance Criteria",
            "User Stories", "Test Plan", "Dependencies"
        ]
        
        for section in required:
            if self._has_section(content, section):
                quality = self._assess_section_quality(content, section)
                sections[section.lower().replace(" ", "_")] = quality
            else:
                sections[section.lower().replace(" ", "_")] = "MISSING"
                
        return sections
    
    def _has_section(self, content, section):
        """Check if section exists"""
        # Normalize section name for flexible matching
        section_lower = section.lower()
        content_lower = content.lower()
        
        patterns = [
            f"## {section}",
            f"# {section}",
            f"**{section}:**",
            f"### {section}",
            f"## {section.lower()}",
            f"## {section.title()}"
        ]
        
        # Also check for partial matches
        if section_lower in ["problem", "solution", "user stories", "acceptance criteria", "test plan", "dependencies"]:
            if section_lower == "problem" and ("## problem" in content_lower or "## 2. user & problem" in content_lower):
                return True
            elif section_lower == "solution" and "## 3. solution" in content_lower:
                return True
            elif section_lower == "user stories" and "## user stories" in content_lower:
                return True
            elif section_lower == "acceptance criteria" and "## acceptance criteria" in content_lower:
                return True
            elif section_lower == "test plan" and ("## test plan" in content_lower or "## 11. test plan" in content_lower):
                return True
            elif section_lower == "dependencies" and ("## dependencies" in content_lower or "## 12. dependencies" in content_lower):
                return True
        
        for pattern in patterns:
            if pattern in content:
                return True
        return False
    
    def _assess_section_quality(self, content, section):
        """Assess quality of a section"""
        # Find section content
        section_content = self._extract_section_content(content, section)
        
        if not section_content or len(section_content.strip()) < 10:
            return "EMPTY"
        elif len(section_content.strip()) < 50:
            return "BRIEF"
        else:
            return "PASS"
    
    def _extract_section_content(self, content, section):
        """Extract content of a specific section"""
        lines = content.splitlines()
        in_section = False
        section_lines = []
        section_lower = section.lower()
        
        for i, line in enumerate(lines):
            line_lower = line.lower()
            
            # Check if this is the start of our section
            is_section_start = False
            if section_lower == "problem" and "## 2. user & problem" in line_lower:
                is_section_start = True
            elif section_lower == "solution" and "## 3. solution" in line_lower:
                is_section_start = True
            elif section_lower == "user stories" and "## user stories" in line_lower:
                is_section_start = True
            elif section_lower == "acceptance criteria" and "## acceptance criteria" in line_lower:
                is_section_start = True
            elif section_lower == "test plan" and ("## test plan" in line_lower or "## 11. test plan" in line_lower):
                is_section_start = True
            elif section_lower == "dependencies" and ("## dependencies" in line_lower or "## 12. dependencies" in line_lower):
                is_section_start = True
            elif any(pattern.lower() in line_lower for pattern in [f"## {section}", f"# {section}", f"### {section}"]):
                is_section_start = True
            
            if is_section_start:
                in_section = True
                continue
            elif in_section and line.startswith(("#", "##", "###")):
                break
            elif in_section:
                section_lines.append(line)
                
        return "\n".join(section_lines)
    
    def _calculate_score(self, sections):
        """Calculate overall quality score"""
        total_sections = len(sections)
        if total_sections == 0:
            return 0
            
        score = 0
        for status in sections.values():
            if status == "PASS":
                score += 20
            elif status == "BRIEF":
                score += 10
            elif status == "EMPTY":
                score += 5
            # MISSING = 0 points
                
        return min(100, score)
    
    def _determine_health(self, score):
        """Determine health status based on score"""
        if score >= 80:
            return "GREEN"
        elif score >= 60:
            return "YELLOW"
        else:
            return "RED"
    
    def _generate_warnings(self, sections, content):
        """Generate quality warnings"""
        warnings = []
        
        for section, status in sections.items():
            if status == "MISSING":
                warnings.append(f"Missing required section: {section.replace('_', ' ').title()}")
            elif status == "EMPTY":
                warnings.append(f"Empty section: {section.replace('_', ' ').title()}")
            elif status == "BRIEF":
                warnings.append(f"Brief section needs expansion: {section.replace('_', ' ').title()}")
        
        # Additional content checks
        if len(content) < 500:
            warnings.append("PRD is too short (< 500 characters)")
            
        if "TODO" in content or "TBD" in content:
            warnings.append("Contains placeholder text (TODO/TBD)")
            
        return warnings
    
    def _generate_fixups(self, warnings, sections):
        """Generate fixups file"""
        fixups_content = f"""# PRD Quality Fixups

**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}  
**Status:** Action Required

## Issues to Address

"""
        
        for i, warning in enumerate(warnings, 1):
            fixups_content += f"- [ ] **Issue {i}:** {warning}\n"
            
        fixups_content += """

## Instructions

1. Address each issue above by editing `feature.spec.md`
2. Mark completed items with `- [x]`
3. Re-run normalization: `python skills/prd.normalize/scripts/normalize.py`
4. Repeat until health = GREEN

## Quality Targets

- **GREEN (80+):** All required sections present and detailed
- **YELLOW (60-79):** Most sections present, some need expansion  
- **RED (<60):** Missing critical sections or too brief

"""
        
        self.fixups_file.write_text(fixups_content, encoding='utf-8')
    
    def _error_result(self, message):
        """Return error result"""
        return {
            "timestamp": datetime.now().isoformat(),
            "health": "ERROR",
            "score": 0,
            "error": message
        }

def main():
    """Main entry point"""
    if len(sys.argv) > 1:
        feature_dir = sys.argv[1]
    else:
        feature_dir = os.environ.get('VISION_FEATURE_DIR', '.')
    
    if not os.path.exists(feature_dir):
        print(f"Error: Feature directory not found: {feature_dir}")
        sys.exit(1)
    
    normalizer = PRDNormalizer(feature_dir)
    result = normalizer.normalize()
    
    print(f"PRD Normalization Complete")
    print(f"Health: {result.get('health', 'ERROR')}")
    print(f"Score: {result.get('score', 0)}")
    
    if result.get('warnings'):
        print(f"Warnings: {len(result['warnings'])}")
        
    return 0 if result.get('health') != 'ERROR' else 1

if __name__ == "__main__":
    sys.exit(main())