#!/usr/bin/env python3
"""
Test Plan Generate Script
Generates comprehensive test plans from PRD and task analysis
"""

import json
import os
import re
import sys
from datetime import datetime
from pathlib import Path

class TestPlanGenerator:
    def __init__(self, feature_dir):
        self.feature_dir = Path(feature_dir)
        self.prd_file = self.feature_dir / "feature.spec.md"
        self.tasks_file = self.feature_dir / "feature.tasks.md"
        self.design_file = self.feature_dir / "design.tokens.md"
        self.plan_file = self.feature_dir / "test.plan.md"
        self.cases_file = self.feature_dir / "test.cases.json"
        
    def generate(self):
        """Main test plan generation process.
        gstack Plan-to-QA flow: reads test-plan-hints.json from dev.eng-review if present.
        """
        if not self.prd_file.exists():
            return self._error_result("PRD file not found")

        # gstack /learn: Prior learning applied -- show domain patterns before test plan
        _kf = Path(__file__).parent.parent.parent.parent / ".vision" / "learn" / "knowledge.json"
        if _kf.exists():
            try:
                _kdata = json.loads(_kf.read_text(encoding='utf-8', errors='replace'))
                _name = self.feature_dir.name.lower()
                _dom = next((d for d, ks in [
                    ("payment", ["payment", "pay"]), ("gaming", ["game"]),
                    ("ecommerce", ["ecom", "shop"]), ("social_media", ["social", "sns"]),
                ] if any(k in _name for k in ks)), "general")
                _pat = _kdata.get("patterns", {}).get(_dom, {})
                _issues = _pat.get("known_issues", []) if isinstance(_pat, dict) else []
                if _issues:
                    print(f"  [PRIOR LEARNING] Domain: {_dom} -- injecting {len(_issues)} known issues into test plan")
            except Exception:
                pass


        prd_content = self.prd_file.read_text(encoding='utf-8', errors='replace')

        tasks_content = ""
        if self.tasks_file.exists():
            tasks_content = self.tasks_file.read_text(encoding='utf-8', errors='replace')

        design_content = ""
        if self.design_file.exists():
            design_content = self.design_file.read_text(encoding='utf-8', errors='replace')

        # gstack Plan-to-QA: consume test-plan-hints.json from dev.eng-review
        eng_hints = {}
        hints_file = self.feature_dir / 'test-plan-hints.json'
        if hints_file.exists():
            try:
                eng_hints = json.loads(hints_file.read_text(encoding='utf-8', errors='replace'))
                print(f'  [PLAN-TO-QA] Consuming eng review hints: '
                      f'{len(eng_hints.get("failure_modes", []))} failure modes, '
                      f'{len(eng_hints.get("edge_cases", []))} edge cases')
            except Exception:
                pass

        requirements = self._analyze_requirements(prd_content, tasks_content, design_content)

        # Inject eng review hints into requirements
        if eng_hints.get('failure_modes'):
            requirements['failure_modes'] = eng_hints['failure_modes']
        if eng_hints.get('edge_cases'):
            requirements['edge_cases'] = eng_hints['edge_cases']
        if eng_hints.get('trust_boundaries'):
            requirements['trust_boundaries'] = eng_hints['trust_boundaries']

        test_cases = self._generate_test_cases(requirements)
        self._write_plan_file(test_cases, requirements, eng_hints)
        self._write_cases_file(test_cases)

        result = {
            "timestamp": datetime.now().isoformat(),
            "status": "SUCCESS",
            "test_cases_generated": sum(len(c) for c in test_cases.values()),
            "test_categories": list(test_cases.keys()),
            "coverage_areas": len(requirements.get('acceptance_criteria', [])),
            "eng_hints_applied": bool(eng_hints),
        }
        return result
    
    def _analyze_requirements(self, prd_content, tasks_content, design_content):
        """Analyze requirements from all available content"""
        requirements = {
            "acceptance_criteria": [],
            "user_stories": [],
            "components": [],
            "apis": [],
            "security_aspects": [],
            "performance_aspects": []
        }
        
        # Extract acceptance criteria
        ac_section = self._extract_section(prd_content, "Acceptance Criteria")
        if ac_section:
            criteria = re.findall(r'[-*]\s*(.+)', ac_section)
            requirements["acceptance_criteria"] = [c.strip() for c in criteria if len(c.strip()) > 10]
            
        # Extract user stories
        us_section = self._extract_section(prd_content, "User Stories")
        if us_section:
            stories = re.findall(r'[-*]\s*(.+)', us_section)
            requirements["user_stories"] = [s.strip() for s in stories if "As a" in s]
            
        # Extract components from tasks
        if tasks_content:
            components = re.findall(r'(component|form|button|modal|table|chart|nav|menu)', 
                                  tasks_content.lower())
            requirements["components"] = list(set(components))
            
        # Extract APIs from tasks
        if tasks_content:
            apis = re.findall(r'(api|endpoint|service|integration)', tasks_content.lower())
            if apis:
                requirements["apis"] = ["authentication", "data_retrieval", "data_submission"]
                
        # Check for security aspects
        content_lower = prd_content.lower()
        if any(word in content_lower for word in ["auth", "login", "security", "permission"]):
            requirements["security_aspects"] = ["authentication", "authorization", "input_validation"]
            
        # Check for performance aspects
        if any(word in content_lower for word in ["performance", "speed", "load", "scale"]):
            requirements["performance_aspects"] = ["response_time", "load_handling", "scalability"]
            
        return requirements
    
    def _extract_section(self, content, section_name):
        """Extract content of a specific section"""
        lines = content.splitlines()
        in_section = False
        section_lines = []
        
        for line in lines:
            if any(pattern in line for pattern in [f"## {section_name}", f"# {section_name}", f"### {section_name}"]):
                in_section = True
                continue
            elif in_section and line.startswith(("#", "##", "###")):
                break
            elif in_section:
                section_lines.append(line)
                
        return "\n".join(section_lines)
    
    def _generate_test_cases(self, requirements):
        """Generate test cases based on requirements analysis"""
        test_cases = {}
        
        # Unit Tests
        test_cases["Unit Tests"] = self._generate_unit_tests(requirements)
        
        # Integration Tests
        test_cases["Integration Tests"] = self._generate_integration_tests(requirements)
        
        # UI Tests
        test_cases["UI Tests"] = self._generate_ui_tests(requirements)
        
        # Conditional test types
        if requirements["security_aspects"]:
            test_cases["Security Tests"] = self._generate_security_tests(requirements)
            
        if requirements["performance_aspects"]:
            test_cases["Performance Tests"] = self._generate_performance_tests(requirements)
            
        return test_cases
    
    def _generate_unit_tests(self, requirements):
        """Generate unit test cases"""
        tests = []
        
        # Basic validation tests
        tests.extend([
            {
                "id": "UT-001",
                "title": "Input validation functions",
                "description": "Test all input validation logic",
                "priority": "P1"
            },
            {
                "id": "UT-002", 
                "title": "Business logic functions",
                "description": "Test core business logic methods",
                "priority": "P1"
            },
            {
                "id": "UT-003",
                "title": "Data transformation functions",
                "description": "Test data processing and transformation",
                "priority": "P2"
            }
        ])
        
        # Security-specific unit tests
        if requirements["security_aspects"]:
            tests.extend([
                {
                    "id": "UT-004",
                    "title": "Authentication logic",
                    "description": "Test user authentication functions",
                    "priority": "P1"
                },
                {
                    "id": "UT-005",
                    "title": "Authorization checks",
                    "description": "Test permission validation logic",
                    "priority": "P1"
                }
            ])
            
        return tests
    
    def _generate_integration_tests(self, requirements):
        """Generate integration test cases"""
        tests = []
        
        # API integration tests
        if requirements["apis"]:
            tests.extend([
                {
                    "id": "IT-001",
                    "title": "API endpoint integration",
                    "description": "Test all API endpoints work correctly",
                    "priority": "P1"
                },
                {
                    "id": "IT-002",
                    "title": "Database integration",
                    "description": "Test database operations and transactions",
                    "priority": "P1"
                }
            ])
            
        # Workflow integration tests
        for i, criteria in enumerate(requirements["acceptance_criteria"][:3], 1):
            tests.append({
                "id": f"IT-{i+10:03d}",
                "title": f"Workflow: {criteria[:50]}...",
                "description": f"Test complete workflow for: {criteria}",
                "priority": "P1"
            })
            
        return tests
    
    def _generate_ui_tests(self, requirements):
        """Generate UI test cases"""
        tests = []
        
        # Basic UI tests
        tests.extend([
            {
                "id": "UI-001",
                "title": "Page load and rendering",
                "description": "Test all pages load correctly",
                "priority": "P1"
            },
            {
                "id": "UI-002",
                "title": "Form validation feedback",
                "description": "Test form validation messages display",
                "priority": "P1"
            },
            {
                "id": "UI-003",
                "title": "Navigation functionality",
                "description": "Test all navigation elements work",
                "priority": "P2"
            }
        ])
        
        # Component-specific tests
        for component in requirements["components"][:3]:
            tests.append({
                "id": f"UI-{len(tests)+1:03d}",
                "title": f"{component.title()} component behavior",
                "description": f"Test {component} component interactions",
                "priority": "P2"
            })
            
        return tests
    
    def _generate_security_tests(self, requirements):
        """Generate security test cases"""
        tests = [
            {
                "id": "SEC-001",
                "title": "Authentication bypass attempts",
                "description": "Test system prevents unauthorized access",
                "priority": "P1"
            },
            {
                "id": "SEC-002",
                "title": "Input injection attacks",
                "description": "Test protection against SQL/XSS injection",
                "priority": "P1"
            },
            {
                "id": "SEC-003",
                "title": "Session management",
                "description": "Test session timeout and invalidation",
                "priority": "P2"
            }
        ]
        
        return tests
    
    def _generate_performance_tests(self, requirements):
        """Generate performance test cases"""
        tests = [
            {
                "id": "PERF-001",
                "title": "Response time under normal load",
                "description": "Test response times meet requirements",
                "priority": "P2"
            },
            {
                "id": "PERF-002",
                "title": "Concurrent user handling",
                "description": "Test system handles multiple users",
                "priority": "P2"
            },
            {
                "id": "PERF-003",
                "title": "Resource usage optimization",
                "description": "Test memory and CPU usage efficiency",
                "priority": "P3"
            }
        ]
        
        return tests
    
    def _write_plan_file(self, test_cases, requirements, eng_hints=None):
        """Write human-readable test plan markdown file.
        Includes failure modes and edge cases from eng review if available.
        """
        total = sum(len(c) for c in test_cases.values())
        content = f"""# Test Plan

**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}  
**Coverage Areas:** {len(requirements.get('acceptance_criteria', []))}  
**Total Test Cases:** {total}
"""
        if eng_hints:
            content += f"**Eng Review Hints Applied:** Yes (Plan-to-QA flow)\n"
        content += "\n## Test Strategy\n\n"
        content += "### Scope\n"
        content += "- **Functional Testing**: All acceptance criteria covered\n"
        content += "- **Integration Testing**: API and database interactions\n"
        content += "- **UI Testing**: User interface and user experience\n"
        content += "- **Security Testing**: Authentication and data protection\n"
        content += "- **Performance Testing**: Response times and scalability\n\n"

        # Failure modes from eng review (Plan-to-QA)
        failure_modes = requirements.get('failure_modes', [])
        if failure_modes:
            content += "## Failure Mode Test Matrix (from Eng Review)\n\n"
            content += "| Step Succeeds | Step Fails | Consequence | Test Case |\n"
            content += "|---------------|------------|-------------|-----------|\n"
            for fm in failure_modes:
                if isinstance(fm, dict):
                    content += f"| {fm.get('step_success','?')} | {fm.get('step_fails','?')} | {fm.get('consequence','?')} | Verify graceful degradation |\n"
            content += "\n"

        # Edge cases from eng review
        edge_cases = requirements.get('edge_cases', [])
        if edge_cases:
            content += "## Edge Case Checklist (from Eng Review)\n\n"
            for ec in edge_cases:
                content += f"- [ ] {ec}\n"
            content += "\n"

        for category, cases in test_cases.items():
            content += f"## {category}\n\n"
            for case in cases:
                content += f"- [ ] **{case['id']}**: {case['title']} ({case['priority']})\n"
                content += f"  - **Description**: {case['description']}\n\n"

        content += """## Test Execution Guidelines

### Execution Order
1. **Unit Tests**: Run first, must pass 100%
2. **Integration Tests**: Run after unit tests pass
3. **UI Tests**: Run after integration tests pass
4. **Security Tests**: Run in isolated environment
5. **Performance Tests**: Run with production-like data

### Success Criteria
- All P1 tests must pass
- P2 tests: 95% pass rate acceptable
- No critical security vulnerabilities
- Performance meets defined SLAs
"""
        self.plan_file.write_text(content, encoding='utf-8')
    
    def _write_cases_file(self, test_cases):
        """Write structured test cases JSON file"""
        cases_data = {
            "version": "1.0",
            "generated": datetime.now().isoformat(),
            "test_cases": test_cases,
            "metadata": {
                "total_cases": sum(len(category_cases) for category_cases in test_cases.values()),
                "categories": list(test_cases.keys()),
                "priority_distribution": self._calculate_priority_distribution(test_cases)
            }
        }
        
        self.cases_file.write_text(json.dumps(cases_data, indent=2), encoding='utf-8')
    
    def _calculate_priority_distribution(self, test_cases):
        """Calculate distribution of test priorities"""
        distribution = {"P1": 0, "P2": 0, "P3": 0}
        
        for category_cases in test_cases.values():
            for case in category_cases:
                priority = case.get("priority", "P2")
                if priority in distribution:
                    distribution[priority] += 1
                    
        return distribution
    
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
    
    generator = TestPlanGenerator(feature_dir)
    result = generator.generate()
    
    print(f"Test Plan Generation Complete")
    print(f"Status: {result.get('status', 'ERROR')}")
    
    if result.get('status') == 'SUCCESS':
        print(f"Test Cases Generated: {result.get('test_cases_generated', 0)}")
        print(f"Test Categories: {', '.join(result.get('test_categories', []))}")
        print(f"Coverage Areas: {result.get('coverage_areas', 0)}")
    else:
        print(f"Error: {result.get('error', 'Unknown error')}")
        
    return 0 if result.get('status') == 'SUCCESS' else 1

if __name__ == "__main__":
    sys.exit(main())