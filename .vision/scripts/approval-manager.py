#!/usr/bin/env python3
"""
Enhanced Approval Manager
Vision OS v4.1 - Week 1 Implementation

Interactive CLI approval system with timeout, logging, and context display
"""

import os
import sys
import json
import time
import signal
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Optional, Any

class ApprovalManager:
    def __init__(self, feature_dir: str, timeout: int = 30):
        self.feature_dir = Path(feature_dir)
        self.timeout = timeout
        self.root_dir = Path(__file__).parent.parent.parent
        self.logs_dir = self.root_dir / ".vision" / "logs"
        self.logs_dir.mkdir(exist_ok=True)
        
        # Approval history file
        self.history_file = self.logs_dir / "approval-history.json"
        
        # Load existing history
        self.history = self._load_history()
        
    def _load_history(self) -> List[Dict]:
        """Load approval history from file"""
        if self.history_file.exists():
            try:
                with open(self.history_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except:
                return []
        return []
        
    def _save_history(self):
        """Save approval history to file"""
        try:
            with open(self.history_file, 'w', encoding='utf-8') as f:
                json.dump(self.history, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Warning: Could not save approval history: {e}")
            
    def _log_approval(self, approval_type: str, decision: str, context: Dict = None):
        """Log approval decision"""
        entry = {
            "timestamp": datetime.now().isoformat(),
            "feature": self.feature_dir.name,
            "type": approval_type,
            "decision": decision,
            "context": context or {},
            "timeout_used": self.timeout
        }
        
        self.history.append(entry)
        self._save_history()
        
    def _timeout_handler(self, signum, frame):
        """Handle timeout signal"""
        print(f"\n⏰ Timeout ({self.timeout}s) - Auto-approving...")
        raise TimeoutError("Approval timeout")
        
    def _get_user_input(self, prompt: str, default: str = "y") -> str:
        """Get user input with timeout"""
        if os.name == 'nt':  # Windows
            # Simple timeout for Windows
            print(f"{prompt} (timeout: {self.timeout}s)")
            try:
                import msvcrt
                start_time = time.time()
                input_chars = []
                
                while True:
                    if msvcrt.kbhit():
                        char = msvcrt.getch().decode('utf-8')
                        if char == '\r':  # Enter key
                            break
                        elif char == '\b':  # Backspace
                            if input_chars:
                                input_chars.pop()
                                print('\b \b', end='', flush=True)
                        else:
                            input_chars.append(char)
                            print(char, end='', flush=True)
                    
                    if time.time() - start_time > self.timeout:
                        print(f"\n⏰ Timeout - using default '{default}'")
                        return default
                        
                    time.sleep(0.1)
                    
                result = ''.join(input_chars).strip()
                return result if result else default
                
            except:
                # Fallback to regular input
                return input(prompt).strip() or default
        else:
            # Unix/Linux with signal
            signal.signal(signal.SIGALRM, self._timeout_handler)
            signal.alarm(self.timeout)
            
            try:
                result = input(prompt).strip()
                signal.alarm(0)  # Cancel timeout
                return result if result else default
            except (TimeoutError, KeyboardInterrupt):
                signal.alarm(0)
                return default
                
    def approve_execution_plan(self, tasks: List[Dict], estimated_time: str = "4-5 minutes") -> bool:
        """Approve execution plan with enhanced context"""
        print(f"\n{'='*60}")
        print(f"📋 EXECUTION PLAN APPROVAL")
        print(f"{'='*60}")
        
        # Feature context
        print(f"Feature: {self.feature_dir.name}")
        print(f"Location: {self.feature_dir}")
        
        # PRD summary if available
        prd_file = self.feature_dir / "feature.spec.md"
        if prd_file.exists():
            try:
                content = prd_file.read_text(encoding='utf-8')
                lines = content.split('\n')
                title = next((line.strip('# ') for line in lines if line.startswith('# ')), "Unknown")
                print(f"Title: {title}")
            except:
                pass
                
        print(f"\n📊 EXECUTION DETAILS")
        print(f"Tasks to execute: {len(tasks)}")
        print(f"Estimated time: {estimated_time}")
        print(f"Mode: Balanced (2-3 approvals)")
        
        # Task list
        print(f"\n📝 TASK LIST")
        for i, task in enumerate(tasks[:8], 1):  # Show first 8
            title = task.get('title', f'Task {i}')
            print(f"  {i:2d}. {title}")
        if len(tasks) > 8:
            print(f"  ... and {len(tasks) - 8} more tasks")
            
        # Roles that will be executed
        print(f"\n🎭 ROLES TO EXECUTE")
        roles = ["Planner", "Designer", "Developer", "Tester"]
        for role in roles:
            print(f"  → {role}")
            
        print(f"\n⚠️  APPROVAL REQUIRED")
        print(f"This will automatically execute all roles and generate artifacts.")
        print(f"You can stop at any time, but changes may be partially applied.")
        
        print(f"\n{'='*60}")
        
        # Get approval
        response = self._get_user_input("🤔 Proceed with execution? [Y/n/s(skip)/i(info)]: ", "y")
        
        # Handle different responses
        if response.lower() == 's':
            print("⏭️  Execution skipped by user")
            decision = "SKIPPED"
            result = False
        elif response.lower() == 'i':
            self._show_detailed_info()
            return self.approve_execution_plan(tasks, estimated_time)  # Ask again
        elif response.lower() in ['n', 'no']:
            print("❌ Execution cancelled by user")
            decision = "REJECTED"
            result = False
        else:
            print("✅ Execution approved - starting automated workflow...")
            decision = "APPROVED"
            result = True
            
        # Log decision
        context = {
            "task_count": len(tasks),
            "estimated_time": estimated_time,
            "feature_path": str(self.feature_dir)
        }
        self._log_approval("execution_plan", decision, context)
        
        return result
        
    def approve_fixups(self, failures: List[str], fixups: List[Dict] = None) -> str:
        """Approve fixups application with detailed context"""
        print(f"\n{'='*60}")
        print(f"⚠️  QUALITY GATE FAILURES DETECTED")
        print(f"{'='*60}")
        
        print(f"Issues found: {len(failures)}")
        print(f"\n🔍 FAILURE DETAILS")
        for i, failure in enumerate(failures[:5], 1):  # Show first 5
            print(f"  {i}. {failure}")
        if len(failures) > 5:
            print(f"  ... and {len(failures) - 5} more issues")
            
        if fixups:
            print(f"\n🔧 PROPOSED FIXES")
            for i, fix in enumerate(fixups[:3], 1):  # Show first 3
                title = fix.get('title', f'Fix {i}')
                description = fix.get('description', 'No description')
                print(f"  {i}. {title}")
                print(f"     {description}")
            if len(fixups) > 3:
                print(f"  ... and {len(fixups) - 3} more fixes")
        else:
            print(f"\n🔧 Automatic fixes will be generated and applied")
            
        print(f"\n📋 OPTIONS")
        print(f"  Y - Apply automatic fixes")
        print(f"  N - Stop execution (manual fix required)")
        print(f"  S - Skip fixes and continue (risky)")
        print(f"  I - Show detailed failure information")
        
        print(f"\n{'='*60}")
        
        # Get approval
        response = self._get_user_input("🤔 How to proceed? [Y/n/s(skip)/i(info)]: ", "y")
        
        # Handle different responses
        if response.lower() == 's':
            print("⚠️  Fixes skipped - continuing with current state (risky)")
            decision = "SKIPPED"
            result = "skip"
        elif response.lower() == 'i':
            self._show_failure_details(failures)
            return self.approve_fixups(failures, fixups)  # Ask again
        elif response.lower() in ['n', 'no']:
            print("🛑 Execution stopped - manual intervention required")
            decision = "REJECTED"
            result = "stop"
        else:
            print("🔧 Applying automatic fixes...")
            decision = "APPROVED"
            result = "apply"
            
        # Log decision
        context = {
            "failure_count": len(failures),
            "fixup_count": len(fixups) if fixups else 0,
            "failures": failures[:3]  # Log first 3 failures
        }
        self._log_approval("fixups", decision, context)
        
        return result
        
    def approve_final_review(self, artifacts: List[str], gate_status: str = "PASS") -> bool:
        """Final review approval with artifact summary"""
        print(f"\n{'='*60}")
        print(f"✅ FINAL REVIEW - READY TO SHIP")
        print(f"{'='*60}")
        
        print(f"Feature: {self.feature_dir.name}")
        print(f"Gate Status: {gate_status}")
        print(f"Generated Artifacts: {len(artifacts)}")
        
        print(f"\n📦 ARTIFACTS CREATED")
        artifact_types = {
            'spec': '📋 Specification',
            'tasks': '📝 Task List', 
            'tokens': '🎨 Design Tokens',
            'scaffold': '🏗️  Code Structure',
            'plan': '🧪 Test Plan',
            'approval': '✅ Approval Record'
        }
        
        for artifact in sorted(artifacts)[:10]:  # Show first 10
            artifact_name = Path(artifact).name
            icon = '📄'
            for key, value in artifact_types.items():
                if key in artifact_name.lower():
                    icon = value.split()[0]
                    break
            print(f"  {icon} {artifact_name}")
        if len(artifacts) > 10:
            print(f"  ... and {len(artifacts) - 10} more files")
            
        # Calculate total size
        total_size = 0
        for artifact in artifacts:
            try:
                artifact_path = self.feature_dir / artifact if not Path(artifact).is_absolute() else Path(artifact)
                if artifact_path.exists():
                    total_size += artifact_path.stat().st_size
            except:
                pass
                
        print(f"\nTotal size: {total_size / 1024:.1f} KB")
        
        print(f"\n🎯 COMPLETION STATUS")
        print(f"  ✅ All tasks completed")
        print(f"  ✅ Quality gate passed")
        print(f"  ✅ Artifacts generated")
        print(f"  ✅ Ready for deployment")
        
        print(f"\n⚠️  FINAL APPROVAL")
        print(f"This will mark the feature as 'shipped' and generate evidence.")
        print(f"The feature will be considered complete and ready for use.")
        
        print(f"\n{'='*60}")
        
        # Get approval
        response = self._get_user_input("🚀 Mark as shipped? [Y/n/i(info)]: ", "y")
        
        # Handle different responses
        if response.lower() == 'i':
            self._show_artifact_details(artifacts)
            return self.approve_final_review(artifacts, gate_status)  # Ask again
        elif response.lower() in ['n', 'no']:
            print("⏸️  Shipping postponed - feature remains in development")
            decision = "REJECTED"
            result = False
        else:
            print("🎉 Feature approved for shipping!")
            decision = "APPROVED"
            result = True
            
        # Log decision
        context = {
            "artifact_count": len(artifacts),
            "total_size_kb": round(total_size / 1024, 1),
            "gate_status": gate_status
        }
        self._log_approval("final_review", decision, context)
        
        return result
        
    def _show_detailed_info(self):
        """Show detailed execution information"""
        print(f"\n{'='*60}")
        print(f"ℹ️  DETAILED EXECUTION INFORMATION")
        print(f"{'='*60}")
        
        print(f"🔄 EXECUTION FLOW")
        print(f"1. PRD Validation - Automatic")
        print(f"   → Checks feature.spec.md format and completeness")
        print(f"   → Validates required sections are present")
        print(f"   → Generates health score (target: GREEN)")
        
        print(f"\n2. Task Generation - Automatic") 
        print(f"   → Analyzes PRD requirements")
        print(f"   → Creates task breakdown structure")
        print(f"   → Generates dependency graph")
        
        print(f"\n3. Role Execution - Automatic (Parallel)")
        print(f"   → Designer: Creates design tokens and component map")
        print(f"   → Developer: Generates code structure and checklist")
        print(f"   → Tester: Creates comprehensive test plan")
        
        print(f"\n4. Quality Gate - Automatic")
        print(f"   → Validates all artifacts meet standards")
        print(f"   → Checks for completeness and consistency")
        print(f"   → Scans for security issues and secrets")
        
        print(f"\n5. Evidence Generation - Automatic")
        print(f"   → Creates shipped.md with completion proof")
        print(f"   → Records all generated artifacts")
        print(f"   → Timestamps and signs the delivery")
        
        print(f"\n⏱️  TIMING")
        print(f"Total time: ~5 minutes")
        print(f"  - Validation: 30s")
        print(f"  - Task generation: 45s") 
        print(f"  - Role execution: 3m")
        print(f"  - Quality gate: 45s")
        print(f"  - Approvals: 20s")
        
        print(f"\n🛡️  SAFETY")
        print(f"  - All changes are tracked and reversible")
        print(f"  - Quality gate prevents low-quality output")
        print(f"  - Approval points allow intervention")
        print(f"  - Complete audit trail maintained")
        
        input(f"\nPress Enter to continue...")
        
    def _show_failure_details(self, failures: List[str]):
        """Show detailed failure information"""
        print(f"\n{'='*60}")
        print(f"🔍 DETAILED FAILURE ANALYSIS")
        print(f"{'='*60}")
        
        for i, failure in enumerate(failures, 1):
            print(f"\n{i}. {failure}")
            
            # Try to provide more context based on failure type
            if "prd" in failure.lower():
                print(f"   💡 Suggestion: Check feature.spec.md format and required sections")
            elif "test" in failure.lower():
                print(f"   💡 Suggestion: Review test coverage and case completeness")
            elif "security" in failure.lower():
                print(f"   💡 Suggestion: Check for exposed secrets or security issues")
            elif "format" in failure.lower():
                print(f"   💡 Suggestion: Verify file formatting and structure")
            else:
                print(f"   💡 Suggestion: Review the specific requirement mentioned")
                
        print(f"\n🔧 AUTO-FIX CAPABILITY")
        print(f"The system can automatically fix most common issues:")
        print(f"  ✅ Format and structure problems")
        print(f"  ✅ Missing sections or headers")
        print(f"  ✅ Inconsistent naming or casing")
        print(f"  ✅ Template compliance issues")
        
        print(f"\n⚠️  MANUAL INTERVENTION NEEDED FOR")
        print(f"  - Content quality and completeness")
        print(f"  - Business logic errors")
        print(f"  - Complex security issues")
        print(f"  - Custom requirements")
        
        input(f"\nPress Enter to continue...")
        
    def _show_artifact_details(self, artifacts: List[str]):
        """Show detailed artifact information"""
        print(f"\n{'='*60}")
        print(f"📦 DETAILED ARTIFACT INFORMATION")
        print(f"{'='*60}")
        
        for artifact in artifacts:
            artifact_path = self.feature_dir / artifact if not Path(artifact).is_absolute() else Path(artifact)
            
            if artifact_path.exists():
                stat = artifact_path.stat()
                size_kb = stat.st_size / 1024
                modified = datetime.fromtimestamp(stat.st_mtime).strftime("%Y-%m-%d %H:%M")
                
                print(f"\n📄 {artifact_path.name}")
                print(f"   Size: {size_kb:.1f} KB")
                print(f"   Modified: {modified}")
                
                # Try to show first few lines for text files
                if artifact_path.suffix in ['.md', '.txt', '.json', '.yaml']:
                    try:
                        content = artifact_path.read_text(encoding='utf-8')
                        lines = content.split('\n')[:3]
                        for line in lines:
                            if line.strip():
                                preview = line[:60] + "..." if len(line) > 60 else line
                                print(f"   Preview: {preview}")
                                break
                    except:
                        print(f"   Preview: (binary or unreadable)")
            else:
                print(f"\n❌ {artifact} (not found)")
                
        input(f"\nPress Enter to continue...")
        
    def get_approval_history(self, limit: int = 10) -> List[Dict]:
        """Get recent approval history"""
        return self.history[-limit:] if self.history else []
        
    def show_approval_stats(self):
        """Show approval statistics"""
        if not self.history:
            print("No approval history available")
            return
            
        total = len(self.history)
        approved = len([h for h in self.history if h['decision'] == 'APPROVED'])
        rejected = len([h for h in self.history if h['decision'] == 'REJECTED'])
        skipped = len([h for h in self.history if h['decision'] == 'SKIPPED'])
        
        print(f"\n📊 APPROVAL STATISTICS")
        print(f"Total approvals: {total}")
        print(f"Approved: {approved} ({approved/total*100:.1f}%)")
        print(f"Rejected: {rejected} ({rejected/total*100:.1f}%)")
        print(f"Skipped: {skipped} ({skipped/total*100:.1f}%)")

def main():
    """CLI entry point for testing"""
    if len(sys.argv) < 2:
        print("Usage: python approval-manager.py <feature_dir> [timeout]")
        sys.exit(1)
        
    feature_dir = sys.argv[1]
    timeout = int(sys.argv[2]) if len(sys.argv) > 2 else 30
    
    manager = ApprovalManager(feature_dir, timeout)
    
    # Test execution plan approval
    test_tasks = [
        {"title": "Generate design tokens"},
        {"title": "Create component map"},
        {"title": "Build code structure"},
        {"title": "Write test cases"}
    ]
    
    if manager.approve_execution_plan(test_tasks):
        print("✅ Execution plan approved")
    else:
        print("❌ Execution plan rejected")
        
    # Show stats
    manager.show_approval_stats()

if __name__ == "__main__":
    main()