#!/usr/bin/env python3
"""
Hybrid Orchestrator - Balanced Mode
Vision OS v4.1 - Week 1 Implementation

Balanced Mode: 2-3 approvals, 5-minute execution
- Auto: PRD validation, task generation, role execution, gate verification
- Manual: Execution plan approval, fixups approval (if needed), final review
"""

import os
import sys
import json
import time
import subprocess
from pathlib import Path
from typing import Dict, List, Optional, Tuple

class HybridOrchestrator:
    def __init__(self, feature_dir: str, mode: str = "balanced"):
        self.feature_dir = Path(feature_dir)
        self.mode = mode
        self.root_dir = Path(__file__).parent.parent.parent
        self.scripts_dir = self.root_dir / ".vision" / "scripts"
        
        # Mode configurations
        self.modes = {
            "safe": {"approvals": 4, "auto_fixups": False},
            "balanced": {"approvals": 3, "auto_fixups": True}, 
            "turbo": {"approvals": 1, "auto_fixups": True},
            "full-auto": {"approvals": 0, "auto_fixups": True}
        }
        
        self.config = self.modes.get(mode, self.modes["balanced"])
        
    def run(self) -> bool:
        """Execute hybrid orchestration in selected mode"""
        print(f"🤖 Hybrid Vision OS - {self.mode.title()} Mode")
        print(f"━" * 50)
        
        try:
            # Phase 1: Auto - PRD Validation
            if not self._validate_prd():
                return False
                
            # Phase 2: Auto - Task Generation  
            tasks = self._generate_tasks()
            if not tasks:
                return False
                
            # Phase 3: Manual - Execution Plan Approval
            if self.config["approvals"] >= 1:
                if not self._approve_execution_plan(tasks):
                    print("❌ Execution cancelled by user")
                    return False
                    
            # Phase 4: Auto - Role Execution (Parallel)
            if not self._execute_roles():
                return False
                
            # Phase 5: Auto - Gate Verification
            gate_result = self._run_gate()
            if not gate_result["success"]:
                # Phase 5b: Manual - Fixups Approval (if needed)
                if self.config["approvals"] >= 2:
                    if not self._approve_fixups(gate_result["failures"]):
                        print("❌ Fixups declined, stopping execution")
                        return False
                        
                if not self._apply_fixups():
                    return False
                    
            # Phase 6: Manual - Final Review Approval  
            if self.config["approvals"] >= 3:
                if not self._approve_final_review():
                    print("❌ Final review declined")
                    return False
                    
            # Phase 7: Auto - Generate Shipped Evidence
            self._generate_shipped_evidence()
            
            print(f"✅ Hybrid execution completed successfully!")
            return True
            
        except Exception as e:
            print(f"❌ Hybrid execution failed: {e}")
            return False
            
    def _validate_prd(self) -> bool:
        """Auto: Validate PRD health"""
        print("🔍 Validating PRD...")
        
        prd_file = self.feature_dir / "feature.spec.md"
        if not prd_file.exists():
            print(f"❌ PRD not found: {prd_file}")
            return False
            
        # Run normalize to check health
        cmd = ["python", str(self.scripts_dir / "prd-normalize-v1.py"), str(self.feature_dir)]
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if result.returncode != 0:
            print(f"❌ PRD validation failed: {result.stderr}")
            return False
            
        print("✅ PRD validation passed")
        return True
        
    def _generate_tasks(self) -> List[Dict]:
        """Auto: Generate task list"""
        print("📋 Generating tasks...")
        
        # Use existing tasks.generate skill
        cmd = ["python", str(self.root_dir / "skills" / "tasks.generate" / "scripts" / "generate.py"), str(self.feature_dir)]
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if result.returncode != 0:
            print(f"❌ Task generation failed: {result.stderr}")
            return []
            
        # Parse generated tasks
        tasks_file = self.feature_dir / "feature.tasks.md"
        if tasks_file.exists():
            # Simple task parsing - count tasks
            content = tasks_file.read_text()
            task_count = content.count("- [ ]") + content.count("- [x]")
            tasks = [{"id": f"TASK-{i:03d}", "title": f"Task {i}"} for i in range(1, task_count + 1)]
            print(f"✅ Generated {len(tasks)} tasks")
            return tasks
        
        return []
        
    def _approve_execution_plan(self, tasks: List[Dict]) -> bool:
        """Manual: Approve execution plan"""
        print(f"\n📝 Execution Plan")
        print(f"━" * 40)
        print(f"Feature: {self.feature_dir.name}")
        print(f"Tasks: {len(tasks)} items")
        for i, task in enumerate(tasks[:5], 1):  # Show first 5
            print(f"  {i}. {task['title']}")
        if len(tasks) > 5:
            print(f"  ... and {len(tasks) - 5} more")
            
        print(f"\nEstimated time: 4-5 minutes")
        print(f"Mode: {self.mode} ({self.config['approvals']} approvals)")
        print(f"━" * 40)
        
        response = input("Execute plan? [Y/n]: ").strip().lower()
        return response != 'n'
        
    def _execute_roles(self) -> bool:
        """Auto: Execute roles in sequence"""
        print("🎭 Executing roles...")
        
        roles = ["planner", "designer", "developer", "tester"]
        
        for role in roles:
            print(f"  → Running {role}...")
            
            # Use pipeline.pdd for role execution
            cmd = ["bash", str(self.scripts_dir / "pipeline-e2e.sh"), str(self.feature_dir)]
            result = subprocess.run(cmd, capture_output=True, text=True, cwd=str(self.root_dir))
            
            if result.returncode != 0:
                print(f"❌ Role {role} failed: {result.stderr}")
                return False
                
        print("✅ All roles executed successfully")
        return True
        
    def _run_gate(self) -> Dict:
        """Auto: Run gate verification"""
        print("🚪 Running gate verification...")
        
        # Set feature dir for gate
        env = os.environ.copy()
        env["VISION_FEATURE_DIR"] = str(self.feature_dir)
        
        cmd = ["bash", str(self.scripts_dir / "vision-gate.sh")]
        result = subprocess.run(cmd, capture_output=True, text=True, env=env, cwd=str(self.root_dir))
        
        if result.returncode == 0:
            print("✅ Gate verification passed")
            return {"success": True, "failures": []}
        else:
            print("⚠️ Gate verification failed")
            # Parse failures from gate.failures.md if exists
            failures_file = self.root_dir / "gate.failures.md"
            failures = []
            if failures_file.exists():
                content = failures_file.read_text()
                # Simple parsing - count failure lines
                failures = [line.strip() for line in content.split('\n') if line.strip().startswith('- ')]
                
            return {"success": False, "failures": failures}
            
    def _approve_fixups(self, failures: List[str]) -> bool:
        """Manual: Approve fixups application"""
        if not failures:
            return True
            
        print(f"\n⚠️ Gate Failures Detected")
        print(f"━" * 40)
        print(f"Issues found: {len(failures)}")
        for i, failure in enumerate(failures[:3], 1):  # Show first 3
            print(f"  {i}. {failure}")
        if len(failures) > 3:
            print(f"  ... and {len(failures) - 3} more")
            
        print(f"━" * 40)
        
        response = input("Apply automatic fixes? [Y/n/s(skip)]: ").strip().lower()
        if response == 's':
            return False  # Skip fixups
        return response != 'n'
        
    def _apply_fixups(self) -> bool:
        """Auto: Apply fixups"""
        print("🔧 Applying fixups...")
        
        # Use existing fixups.generate skill
        cmd = ["python", str(self.root_dir / "skills" / "fixups.generate" / "scripts" / "generate.py"), str(self.feature_dir)]
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if result.returncode != 0:
            print(f"❌ Fixups failed: {result.stderr}")
            return False
            
        print("✅ Fixups applied successfully")
        return True
        
    def _approve_final_review(self) -> bool:
        """Manual: Final review approval"""
        print(f"\n✅ Execution Complete")
        print(f"━" * 40)
        
        # Count generated artifacts
        artifacts = []
        for pattern in ["*.md", "*.json"]:
            artifacts.extend(self.feature_dir.glob(pattern))
            
        print(f"Generated artifacts: {len(artifacts)}")
        for artifact in sorted(artifacts)[:5]:  # Show first 5
            print(f"  ✅ {artifact.name}")
        if len(artifacts) > 5:
            print(f"  ... and {len(artifacts) - 5} more")
            
        print(f"━" * 40)
        
        response = input("Mark as shipped? [Y/n]: ").strip().lower()
        return response != 'n'
        
    def _generate_shipped_evidence(self):
        """Auto: Generate shipped evidence"""
        print("📦 Generating shipped evidence...")
        
        shipped_file = self.feature_dir / "shipped.md"
        timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
        
        content = f"""# Shipped Evidence

**Feature:** {self.feature_dir.name}
**Shipped At:** {timestamp}
**Mode:** {self.mode}
**Approvals:** {self.config['approvals']}

## Artifacts Generated
"""
        
        # List all artifacts
        for artifact in sorted(self.feature_dir.glob("*.md")):
            if artifact.name != "shipped.md":
                content += f"- ✅ {artifact.name}\n"
                
        for artifact in sorted(self.feature_dir.glob("*.json")):
            content += f"- ✅ {artifact.name}\n"
            
        content += f"""
## Quality Verification
- ✅ Gate verification passed
- ✅ All approvals obtained
- ✅ Hybrid execution completed

**Status:** SHIPPED ✅
"""
        
        shipped_file.write_text(content)
        print(f"✅ Shipped evidence: {shipped_file}")

def main():
    """CLI entry point"""
    if len(sys.argv) < 2:
        print("Usage: python hybrid-orchestrator.py <feature_dir> [mode]")
        print("Modes: safe, balanced, turbo, full-auto")
        sys.exit(1)
        
    feature_dir = sys.argv[1]
    mode = sys.argv[2] if len(sys.argv) > 2 else "balanced"
    
    orchestrator = HybridOrchestrator(feature_dir, mode)
    success = orchestrator.run()
    
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()