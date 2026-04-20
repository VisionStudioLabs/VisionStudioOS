#!/usr/bin/env python3
"""
Tasks Generate Script
Generates structured task lists from PRD analysis
"""

import json
import os
import re
import sys
from datetime import datetime
from pathlib import Path

class TaskGenerator:
    def __init__(self, feature_dir):
        self.feature_dir = Path(feature_dir)
        self.prd_report_file = self.feature_dir / "feature.prd.report.json"
        self.prd_file = self.feature_dir / "feature.spec.md"
        self.tasks_file = self.feature_dir / "feature.tasks.md"
        self.deps_file = self.feature_dir / "feature.dependencies.json"
        
    def generate(self):
        """Main task generation process"""
        if not self.prd_report_file.exists():
            return self._error_result("PRD report not found - run prd.normalize first")
            
        # Load PRD analysis
        try:
            prd_report_text = self.prd_report_file.read_text(encoding='utf-8-sig')
            prd_report = json.loads(prd_report_text)
        except json.JSONDecodeError:
            prd_report_text = self.prd_report_file.read_text(encoding='utf-8')
            prd_report = json.loads(prd_report_text)
        
        # Check health (handle both dict and string formats)
        health_level = None
        if isinstance(prd_report, dict):
            health_data = prd_report.get('health', {})
            if isinstance(health_data, dict):
                health_level = health_data.get('level')
            elif isinstance(health_data, str):
                health_level = health_data.lower()
        
        if health_level == 'red':
            score = prd_report.get('score', 0) if isinstance(prd_report, dict) else 0
            print(f"Warning: PRD health is RED (score: {score})")
            print("Continuing anyway to collect evidence...")
            
        # Load original PRD for context
        prd_content = ""
        if self.prd_file.exists():
            prd_content = self.prd_file.read_text(encoding='utf-8')
            
        # Generate tasks
        tasks = self._generate_tasks(prd_report, prd_content)
        
        # Generate dependencies
        dependencies = self._generate_dependencies(tasks)
        
        # Write outputs
        self._write_tasks_file(tasks)
        self._write_dependencies_file(dependencies)
        
        result = {
            "timestamp": datetime.now().isoformat(),
            "status": "SUCCESS",
            "tasks_generated": len(tasks),
            "task_types": list(set(task['type'] for task in tasks)),
            "dependencies_count": len(dependencies.get('edges', []))
        }
        
        return result
    
    def _generate_tasks(self, prd_report, prd_content):
        """Generate task list based on PRD analysis"""
        tasks = []
        task_counter = {"PLAN": 1, "DEV": 1, "TEST": 1, "DOC": 1}
        
        # Planning tasks (always generated)
        tasks.extend([
            {
                "id": f"PLAN-{task_counter['PLAN']:03d}",
                "type": "Planning",
                "title": "Review PRD and acceptance criteria",
                "priority": "P0",
                "estimate": "1h",
                "description": "Thoroughly review the PRD document and understand all acceptance criteria"
            }
        ])
        task_counter["PLAN"] += 1
        
        # Extract features from PRD content
        features = self._extract_features(prd_content)
        
        # Generate development tasks
        for feature in features:
            task_counter["DEV"] += 1
            tasks.append({
                "id": f"DEV-{task_counter['DEV']:03d}",
                "type": "Development", 
                "title": f"Implement {feature}",
                "priority": "P1",
                "estimate": "4h",
                "description": f"Develop and integrate {feature} functionality"
            })
            
        # Generate testing tasks
        # normalize v4 uses 'section_scores' key; fall back to legacy 'sections' key
        sections = prd_report.get('section_scores', prd_report.get('sections', {}))
        if sections.get('test_plan') in ['PASS', 'BRIEF'] or sections.get('success criteria', 0) > 0:
            tasks.extend([
                {
                    "id": f"TEST-{task_counter['TEST']:03d}",
                    "type": "Testing",
                    "title": "Write unit tests",
                    "priority": "P1", 
                    "estimate": "3h",
                    "description": "Create comprehensive unit test suite"
                },
                {
                    "id": f"TEST-{task_counter['TEST']+1:03d}",
                    "type": "Testing",
                    "title": "Integration testing",
                    "priority": "P2",
                    "estimate": "2h", 
                    "description": "Test feature integration and workflows"
                }
            ])
            task_counter["TEST"] += 2
            
        # Documentation tasks
        tasks.append({
            "id": f"DOC-{task_counter['DOC']:03d}",
            "type": "Documentation",
            "title": "Update documentation",
            "priority": "P2",
            "estimate": "1h",
            "description": "Update relevant documentation and README"
        })
        
        return tasks
    
    def _extract_features(self, prd_content):
        """Extract key features from PRD content"""
        features = []
        
        # Look for Requirements section (FR-1, FR-2, etc.)
        req_matches = re.findall(r'(?:FR-\d+|####?\s+FR-\d+)[:\s]+([^\n]+)', prd_content)
        features.extend([f.strip() for f in req_matches if len(f.strip()) > 10])
        
        # Look for User Stories
        us_matches = re.findall(r'\*\*I want to\*\*\s+([^\n]+)', prd_content)
        features.extend([f.strip() for f in us_matches if len(f.strip()) > 10])
        
        # Look for bullet points in any section
        lines = prd_content.splitlines()
        for line in lines:
            if line.strip().startswith(('-', '*', '•')) and len(line.strip()) > 20:
                feature = line.strip().lstrip('-*• ').strip()
                if not any(skip in feature.lower() for skip in ['example', 'note', 'todo', 'tbd']):
                    features.append(feature)
        
        # Remove duplicates and limit
        features = list(dict.fromkeys(features))[:5]
        
        # Default features if none found
        if not features:
            features = ["core functionality", "user interface", "data processing"]
            
        return features
    
    def _generate_dependencies(self, tasks):
        """Generate task dependency graph"""
        dependencies = {
            "nodes": [{"id": task["id"], "type": task["type"]} for task in tasks],
            "edges": []
        }
        
        # Simple dependency rules
        plan_tasks = [t["id"] for t in tasks if t["type"] == "Planning"]
        dev_tasks = [t["id"] for t in tasks if t["type"] == "Development"]
        test_tasks = [t["id"] for t in tasks if t["type"] == "Testing"]
        doc_tasks = [t["id"] for t in tasks if t["type"] == "Documentation"]
        
        # Planning -> Development
        for plan_id in plan_tasks:
            for dev_id in dev_tasks:
                dependencies["edges"].append({"from": plan_id, "to": dev_id})
                
        # Development -> Testing
        for dev_id in dev_tasks:
            for test_id in test_tasks:
                dependencies["edges"].append({"from": dev_id, "to": test_id})
                
        # Testing -> Documentation
        for test_id in test_tasks:
            for doc_id in doc_tasks:
                dependencies["edges"].append({"from": test_id, "to": doc_id})
                
        return dependencies
    
    def _write_tasks_file(self, tasks):
        """Write structured tasks markdown file"""
        content = f"""# Feature Tasks

**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}  
**Total Tasks:** {len(tasks)}

"""
        
        # Group by type
        task_types = {}
        for task in tasks:
            task_type = task["type"]
            if task_type not in task_types:
                task_types[task_type] = []
            task_types[task_type].append(task)
            
        # Write each type section
        for task_type, type_tasks in task_types.items():
            content += f"## {task_type} Tasks\n\n"
            
            for task in type_tasks:
                content += f"- [ ] **{task['id']}**: {task['title']}\n"
                content += f"  - Priority: {task['priority']}\n"
                content += f"  - Estimate: {task['estimate']}\n"
                content += f"  - Description: {task['description']}\n\n"
                
        content += """## Instructions

1. Complete tasks in dependency order (see feature.dependencies.json)
2. Mark completed tasks with `- [x]`
3. Update estimates based on actual time spent
4. Add notes and blockers as needed

## Status Tracking

- **Not Started**: `- [ ]`
- **In Progress**: `- [~]` 
- **Completed**: `- [x]`
- **Blocked**: `- [!]`

"""
        
        self.tasks_file.write_text(content, encoding='utf-8')
    
    def _write_dependencies_file(self, dependencies):
        """Write dependencies JSON file"""
        self.deps_file.write_text(json.dumps(dependencies, indent=2), encoding='utf-8')
    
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
    
    generator = TaskGenerator(feature_dir)
    result = generator.generate()
    
    print(f"Task Generation Complete")
    print(f"Status: {result.get('status', 'ERROR')}")
    
    if result.get('status') == 'SUCCESS':
        print(f"Tasks Generated: {result.get('tasks_generated', 0)}")
        print(f"Task Types: {', '.join(result.get('task_types', []))}")
    else:
        print(f"Error: {result.get('error', 'Unknown error')}")
        
    return 0 if result.get('status') == 'SUCCESS' else 1

if __name__ == "__main__":
    sys.exit(main())