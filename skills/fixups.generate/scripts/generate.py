#!/usr/bin/env python3
"""
Fixups Generate Script
Generates actionable quality improvement suggestions for PRDs
"""

import json
import os
import sys
from datetime import datetime
from pathlib import Path

class FixupsGenerator:
    def __init__(self, feature_dir):
        self.feature_dir = Path(feature_dir)
        self.prd_report_file = self.feature_dir / "feature.prd.report.json"
        self.prd_file = self.feature_dir / "feature.spec.md"
        self.fixups_file = self.feature_dir / "feature.fixups.md"
        self.quality_file = self.feature_dir / "feature.quality.score.json"
        
    def generate(self):
        """Main fixup generation process"""
        if not self.prd_report_file.exists():
            return self._error_result("PRD report not found - run prd.normalize first")
            
        # Load PRD analysis
        try:
            prd_report = json.loads(self.prd_report_file.read_text(encoding='utf-8-sig'))
        except json.JSONDecodeError:
            prd_report = json.loads(self.prd_report_file.read_text(encoding='utf-8'))
            
        # Skip if already GREEN
        if prd_report.get('health') == 'GREEN':
            return self._success_result("PRD is already GREEN - no fixups needed", [])
            
        # Generate fixups based on issues
        # normalize v4 uses 'section_scores' (int 0-6); legacy uses 'sections' (str status)
        fixups = self._generate_fixups(prd_report)
        
        # Write fixups file
        self._write_fixups_file(fixups, prd_report)
        
        # Update quality tracking
        self._update_quality_tracking(prd_report)
        
        result = {
            "timestamp": datetime.now().isoformat(),
            "status": "SUCCESS",
            "fixups_generated": len(fixups),
            "categories": list(set(fixup['category'] for fixup in fixups)),
            "prd_health": prd_report.get('health', 'UNKNOWN')
        }
        
        return result
    
    def _generate_fixups(self, prd_report):
        """Generate fixup suggestions based on PRD analysis"""
        fixups = []
        # normalize v4: section_scores = {sec: int 0-6}; legacy: sections = {sec: str status}
        raw_sections = prd_report.get('section_scores', prd_report.get('sections', {}))
        warnings = prd_report.get('warnings', [])
        
        # Normalize to status strings for compatibility
        sections = {}
        for k, v in raw_sections.items():
            if isinstance(v, int):
                sections[k] = 'MISSING' if v == 0 else ('BRIEF' if v < 4 else 'PASS')
            else:
                sections[k] = v
        
        # Critical issues (must fix for GREEN)
        critical_fixups = []
        
        for section, status in sections.items():
            if status == "MISSING":
                critical_fixups.append({
                    "id": f"CRIT-{len(critical_fixups)+1:02d}",
                    "category": "Critical Issues",
                    "priority": "P0",
                    "title": f"Add {section.replace('_', ' ').title()} Section",
                    "description": f"The {section.replace('_', ' ')} section is required but missing",
                    "action": f"Add a comprehensive {section.replace('_', ' ')} section to the PRD",
                    "example": self._get_section_example(section)
                })
            elif status == "EMPTY":
                critical_fixups.append({
                    "id": f"CRIT-{len(critical_fixups)+1:02d}",
                    "category": "Critical Issues", 
                    "priority": "P0",
                    "title": f"Complete {section.replace('_', ' ').title()} Section",
                    "description": f"The {section.replace('_', ' ')} section exists but is empty",
                    "action": f"Add meaningful content to the {section.replace('_', ' ')} section",
                    "example": self._get_section_example(section)
                })
                
        fixups.extend(critical_fixups)
        
        # Improvement suggestions
        improvement_fixups = []
        
        for section, status in sections.items():
            if status == "BRIEF":
                improvement_fixups.append({
                    "id": f"IMP-{len(improvement_fixups)+1:02d}",
                    "category": "Improvement Suggestions",
                    "priority": "P1", 
                    "title": f"Expand {section.replace('_', ' ').title()} Section",
                    "description": f"The {section.replace('_', ' ')} section needs more detail",
                    "action": f"Add more comprehensive information to {section.replace('_', ' ')}",
                    "example": self._get_expansion_example(section)
                })
                
        fixups.extend(improvement_fixups)
        
        # Best practices
        best_practice_fixups = []
        
        # Check for common best practices
        if 'user_stories' not in sections or sections.get('user_stories') == 'MISSING':
            best_practice_fixups.append({
                "id": f"BP-{len(best_practice_fixups)+1:02d}",
                "category": "Best Practices",
                "priority": "P2",
                "title": "Add User Stories",
                "description": "User stories help clarify requirements from user perspective",
                "action": "Add user stories in 'As a [user], I want [goal] so that [benefit]' format",
                "example": "As a developer, I want clear acceptance criteria so that I know when the feature is complete"
            })
            
        if 'test_plan' not in sections or sections.get('test_plan') == 'MISSING':
            best_practice_fixups.append({
                "id": f"BP-{len(best_practice_fixups)+1:02d}",
                "category": "Best Practices",
                "priority": "P2", 
                "title": "Add Test Plan",
                "description": "Test plan ensures quality and completeness",
                "action": "Define unit, integration, and acceptance test strategies",
                "example": "Unit tests: Test core logic, Integration tests: Test workflows, E2E tests: Test user journeys"
            })
            
        fixups.extend(best_practice_fixups)
        
        return fixups
    
    def _get_section_example(self, section):
        """Get example content for a section"""
        examples = {
            "problem": "Users are unable to complete their tasks efficiently due to slow loading times and confusing navigation",
            "solution": "Implement performance optimizations and redesign the user interface with clear navigation patterns",
            "acceptance_criteria": "- Page load time < 2 seconds\n- User can complete core task in < 3 clicks\n- 95% user satisfaction score",
            "user_stories": "As a user, I want fast page loads so that I can complete my work efficiently",
            "test_plan": "Unit tests for core functions, Integration tests for user workflows, Performance tests for load times",
            "dependencies": "React 18, Node.js 16+, PostgreSQL database"
        }
        return examples.get(section, f"Add detailed {section.replace('_', ' ')} information here")
    
    def _get_expansion_example(self, section):
        """Get expansion example for brief sections"""
        return f"Consider adding more context, examples, and specific details to the {section.replace('_', ' ')} section"
    
    def _write_fixups_file(self, fixups, prd_report):
        """Write fixups markdown file"""
        content = f"""# PRD Quality Fixups

**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}  
**Current Health:** {prd_report.get('health', 'UNKNOWN')}  
**Current Score:** {prd_report.get('score', 0)}  
**Target:** GREEN (80+ score)

"""
        
        # Group by category
        categories = {}
        for fixup in fixups:
            category = fixup['category']
            if category not in categories:
                categories[category] = []
            categories[category].append(fixup)
            
        # Write each category
        for category, category_fixups in categories.items():
            content += f"## {category}\n\n"
            
            for fixup in category_fixups:
                content += f"- [ ] **{fixup['id']}**: {fixup['title']} ({fixup['priority']})\n"
                content += f"  - **Issue:** {fixup['description']}\n"
                content += f"  - **Action:** {fixup['action']}\n"
                content += f"  - **Example:** {fixup['example']}\n\n"
                
        content += """## Instructions

1. Address Critical Issues (P0) first - these are required for GREEN status
2. Mark completed items with `- [x]`
3. Re-run PRD normalization after each fix: `python skills/prd.normalize/scripts/normalize.py`
4. Continue until health = GREEN

## Quality Targets

- **GREEN (80+):** All critical issues resolved, most improvements implemented
- **YELLOW (60-79):** Critical issues resolved, some improvements needed
- **RED (<60):** Critical issues remain unresolved

"""
        
        self.fixups_file.write_text(content, encoding='utf-8')
    
    def _update_quality_tracking(self, prd_report):
        """Update quality score tracking"""
        # normalize v4: section_scores (int 0-6); legacy: sections (str status)
        raw_sections = prd_report.get('section_scores', prd_report.get('sections', {}))
        sections_normalized = {}
        for k, v in raw_sections.items():
            if isinstance(v, int):
                sections_normalized[k] = 'MISSING' if v == 0 else ('BRIEF' if v < 4 else 'PASS')
            else:
                sections_normalized[k] = v

        tracking = {
            "timestamp": datetime.now().isoformat(),
            "health": prd_report.get('health'),
            "score": prd_report.get('score', 0),
            "sections": sections_normalized,
            "warnings_count": len(prd_report.get('warnings', []))
        }
        
        # Load existing tracking if available
        history = []
        if self.quality_file.exists():
            try:
                existing = json.loads(self.quality_file.read_text(encoding='utf-8'))
                history = existing.get('history', [])
            except:
                pass
                
        history.append(tracking)
        
        # Keep last 10 entries
        if len(history) > 10:
            history = history[-10:]
            
        quality_data = {
            "current": tracking,
            "history": history,
            "trend": self._calculate_trend(history)
        }
        
        self.quality_file.write_text(json.dumps(quality_data, indent=2), encoding='utf-8')
    
    def _calculate_trend(self, history):
        """Calculate quality trend"""
        if len(history) < 2:
            return "insufficient_data"
            
        recent_scores = [entry['score'] for entry in history[-3:]]
        if len(recent_scores) >= 2:
            if recent_scores[-1] > recent_scores[-2]:
                return "improving"
            elif recent_scores[-1] < recent_scores[-2]:
                return "declining"
            else:
                return "stable"
        return "stable"
    
    def _success_result(self, message, fixups):
        """Return success result"""
        return {
            "timestamp": datetime.now().isoformat(),
            "status": "SUCCESS",
            "message": message,
            "fixups_generated": len(fixups)
        }
    
    def _error_result(self, message):
        """Return error result"""
        return {
            "timestamp": datetime.now().isoformat(),
            "status": "ERROR",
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
    
    generator = FixupsGenerator(feature_dir)
    result = generator.generate()
    
    print(f"Fixups Generation Complete")
    print(f"Status: {result.get('status', 'ERROR')}")
    
    if result.get('status') == 'SUCCESS':
        if result.get('fixups_generated', 0) > 0:
            print(f"Fixups Generated: {result.get('fixups_generated', 0)}")
            print(f"Categories: {', '.join(result.get('categories', []))}")
        else:
            print(f"Message: {result.get('message', 'No fixups needed')}")
    else:
        print(f"Error: {result.get('error', 'Unknown error')}")
        
    return 0 if result.get('status') == 'SUCCESS' else 1

if __name__ == "__main__":
    sys.exit(main())