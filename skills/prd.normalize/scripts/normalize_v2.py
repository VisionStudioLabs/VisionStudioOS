#!/usr/bin/env python3
"""
PRD Normalize Script v2.0
Improved section detection with numbered headers support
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
        
    def normalize(self):
        if not self.prd_file.exists():
            return self._error_result("PRD file not found")
            
        content = self.prd_file.read_text(encoding='utf-8')
        sections = self._parse_sections(content)
        score = self._calculate_score(sections)
        health = "GREEN" if score >= 80 else "YELLOW" if score >= 60 else "RED"
        warnings = self._generate_warnings(sections, content)
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "health": health,
            "score": score,
            "sections_found": len([s for s in sections.values() if s != "MISSING"]),
            "sections_total": len(sections),
            "warnings": warnings
        }
        
        self.report_file.write_text(json.dumps(report, indent=2), encoding='utf-8')
        return report
    
    def _parse_sections(self, content):
        """Parse all markdown headers"""
        sections = {}
        required = ["title", "purpose", "goals", "requirements", "success"]
        
        # Find all headers (supports: ## Title, ## 1. Title, ## 1) Title)
        header_pattern = r'^#{1,3}\s*(?:\d+[\.)]\s*)?(.+?)(?:\s*\[REQUIRED\]|\s*\[OPTIONAL\])?$'
        
        found_headers = set()
        for line in content.splitlines():
            match = re.match(header_pattern, line, re.IGNORECASE)
            if match:
                header_text = match.group(1).strip().lower()
                # Add full header
                key = re.sub(r'[^\w\s]', '', header_text).replace(' ', '_')
                found_headers.add(key)
                # Add individual words for flexible matching
                for word in header_text.split():
                    if len(word) > 3:
                        found_headers.add(word)
        
        # Check required sections
        for req in required:
            matched = any(req in h for h in found_headers)
            sections[req] = "PASS" if matched else "MISSING"
        
        return sections
    
    def _calculate_score(self, sections):
        """Score: 20 points per required section"""
        return sum(20 for s in sections.values() if s == "PASS")
    
    def _generate_warnings(self, sections, content):
        warnings = []
        for key, status in sections.items():
            if status == "MISSING":
                warnings.append(f"Missing: {key.replace('_', ' ').title()}")
        
        if len(content) < 300:
            warnings.append("PRD too short (< 300 chars)")
        
        return warnings
    
    def _error_result(self, message):
        return {"timestamp": datetime.now().isoformat(), "health": "ERROR", "score": 0, "error": message}

def main():
    feature_dir = sys.argv[1] if len(sys.argv) > 1 else '.'
    
    if not os.path.exists(feature_dir):
        print(f"Error: Directory not found: {feature_dir}")
        sys.exit(1)
    
    normalizer = PRDNormalizer(feature_dir)
    result = normalizer.normalize()
    
    print(f"Health: {result.get('health')} | Score: {result.get('score')}")
    if result.get('warnings'):
        print(f"Warnings: {len(result['warnings'])}")
    
    return 0 if result.get('health') != 'ERROR' else 1

if __name__ == "__main__":
    sys.exit(main())
