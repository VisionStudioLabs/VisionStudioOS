#!/usr/bin/env python3
"""
Progress Monitor
Vision OS v4.1 - Week 1 Implementation

Real-time progress tracking with ETA calculation and error reporting
"""

import os
import sys
import json
import time
import threading
from pathlib import Path
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any

class ProgressMonitor:
    def __init__(self, feature_dir: str):
        self.feature_dir = Path(feature_dir)
        self.root_dir = Path(__file__).parent.parent.parent
        self.status_dir = self.root_dir / ".vision" / "status"
        self.status_dir.mkdir(exist_ok=True)
        
        # State file
        self.state_file = self.status_dir / f"{self.feature_dir.name}-execution-state.json"
        
        # Progress tracking
        self.start_time = None
        self.current_task = None
        self.tasks = []
        self.completed_tasks = []
        self.failed_tasks = []
        self.total_estimated_time = 300  # 5 minutes default
        
        # Monitoring thread
        self.monitoring = False
        self.monitor_thread = None
        
    def start_monitoring(self, tasks: List[Dict], estimated_time: int = 300):
        """Start progress monitoring"""
        self.tasks = tasks
        self.total_estimated_time = estimated_time
        self.start_time = datetime.now()
        self.monitoring = True
        
        # Initialize state
        self._save_state()
        
        # Start monitoring thread
        self.monitor_thread = threading.Thread(target=self._monitor_loop, daemon=True)
        self.monitor_thread.start()
        
        print(f"📊 Progress monitoring started for {len(tasks)} tasks")
        
    def stop_monitoring(self):
        """Stop progress monitoring"""
        self.monitoring = False
        if self.monitor_thread:
            self.monitor_thread.join(timeout=1)
        print(f"📊 Progress monitoring stopped")
        
    def update_task_status(self, task_id: str, status: str, details: str = ""):
        """Update task status"""
        timestamp = datetime.now()
        
        # Find and update task
        for task in self.tasks:
            if task.get('id') == task_id:
                task['status'] = status
                task['updated_at'] = timestamp.isoformat()
                task['details'] = details
                
                if status == 'completed':
                    task['completed_at'] = timestamp.isoformat()
                    if task not in self.completed_tasks:
                        self.completed_tasks.append(task)
                elif status == 'failed':
                    task['failed_at'] = timestamp.isoformat()
                    if task not in self.failed_tasks:
                        self.failed_tasks.append(task)
                elif status == 'in_progress':
                    task['started_at'] = timestamp.isoformat()
                    self.current_task = task
                    
                break
                
        self._save_state()
        
    def set_current_role(self, role: str, task_id: str = None):
        """Set currently executing role"""
        self.current_role = role
        if task_id:
            self.update_task_status(task_id, 'in_progress', f"Executing {role}")
            
    def add_error(self, error: str, task_id: str = None, severity: str = "error"):
        """Add error to monitoring"""
        error_entry = {
            "timestamp": datetime.now().isoformat(),
            "error": error,
            "task_id": task_id,
            "severity": severity
        }
        
        if not hasattr(self, 'errors'):
            self.errors = []
        self.errors.append(error_entry)
        
        self._save_state()
        
    def get_progress_summary(self) -> Dict:
        """Get current progress summary"""
        if not self.start_time:
            return {"status": "not_started"}
            
        now = datetime.now()
        elapsed = (now - self.start_time).total_seconds()
        
        completed = len(self.completed_tasks)
        failed = len(self.failed_tasks)
        total = len(self.tasks)
        remaining = total - completed - failed
        
        # Calculate progress percentage
        progress_pct = (completed / total * 100) if total > 0 else 0
        
        # Estimate remaining time
        if completed > 0:
            avg_time_per_task = elapsed / completed
            eta_seconds = avg_time_per_task * remaining
            eta = timedelta(seconds=int(eta_seconds))
        else:
            eta_seconds = self.total_estimated_time - elapsed
            eta = timedelta(seconds=max(0, int(eta_seconds)))
            
        return {
            "status": "in_progress" if remaining > 0 else "completed",
            "progress_pct": round(progress_pct, 1),
            "completed": completed,
            "failed": failed,
            "remaining": remaining,
            "total": total,
            "elapsed": str(timedelta(seconds=int(elapsed))),
            "eta": str(eta),
            "current_task": self.current_task.get('title') if self.current_task else None,
            "current_role": getattr(self, 'current_role', None)
        }
        
    def display_progress(self, clear_screen: bool = True):
        """Display current progress"""
        if clear_screen and os.name == 'nt':
            os.system('cls')
        elif clear_screen:
            os.system('clear')
            
        summary = self.get_progress_summary()
        
        print(f"{'='*70}")
        print(f"🤖 Vision OS - Hybrid Execution Progress")
        print(f"{'='*70}")
        
        print(f"Feature: {self.feature_dir.name}")
        print(f"Status: {summary['status'].title()}")
        print(f"Progress: {summary['progress_pct']:.1f}% complete")
        
        # Progress bar
        bar_width = 50
        filled = int(bar_width * summary['progress_pct'] / 100)
        bar = '█' * filled + '░' * (bar_width - filled)
        print(f"[{bar}] {summary['progress_pct']:.1f}%")
        
        print(f"\n📊 TASK STATUS")
        print(f"Completed: {summary['completed']}/{summary['total']}")
        print(f"Failed: {summary['failed']}")
        print(f"Remaining: {summary['remaining']}")
        
        print(f"\n⏱️  TIMING")
        print(f"Elapsed: {summary['elapsed']}")
        print(f"ETA: {summary['eta']}")
        
        if summary['current_role']:
            print(f"\n🎭 CURRENT ACTIVITY")
            print(f"Role: {summary['current_role']}")
            if summary['current_task']:
                print(f"Task: {summary['current_task']}")
                
        # Task list
        print(f"\n📝 TASK LIST")
        for i, task in enumerate(self.tasks, 1):
            status = task.get('status', 'pending')
            title = task.get('title', f'Task {i}')
            
            if status == 'completed':
                icon = '✅'
                duration = self._get_task_duration(task)
                status_text = f"({duration})" if duration else ""
            elif status == 'failed':
                icon = '❌'
                status_text = "(failed)"
            elif status == 'in_progress':
                icon = '🔄'
                status_text = "(running...)"
            else:
                icon = '⏳'
                status_text = "(waiting)"
                
            print(f"  {icon} {title} {status_text}")
            
        # Errors if any
        if hasattr(self, 'errors') and self.errors:
            recent_errors = self.errors[-3:]  # Show last 3 errors
            print(f"\n⚠️  RECENT ISSUES")
            for error in recent_errors:
                severity_icon = '🔴' if error['severity'] == 'error' else '🟡'
                print(f"  {severity_icon} {error['error']}")
                
        # Gate status if available
        gate_file = self.root_dir / "gate.report.json"
        if gate_file.exists():
            try:
                with open(gate_file, 'r') as f:
                    gate_data = json.load(f)
                    gate_status = gate_data.get('status', 'unknown')
                    print(f"\n🚪 GATE STATUS: {gate_status}")
            except:
                pass
                
        print(f"\n{'='*70}")
        
    def _get_task_duration(self, task: Dict) -> Optional[str]:
        """Get task duration string"""
        started = task.get('started_at')
        completed = task.get('completed_at')
        
        if started and completed:
            try:
                start_dt = datetime.fromisoformat(started)
                end_dt = datetime.fromisoformat(completed)
                duration = end_dt - start_dt
                
                total_seconds = int(duration.total_seconds())
                if total_seconds < 60:
                    return f"{total_seconds}s"
                else:
                    minutes = total_seconds // 60
                    seconds = total_seconds % 60
                    return f"{minutes}m {seconds}s"
            except:
                pass
                
        return None
        
    def _save_state(self):
        """Save current state to file"""
        state = {
            "feature": self.feature_dir.name,
            "start_time": self.start_time.isoformat() if self.start_time else None,
            "tasks": self.tasks,
            "completed_tasks": self.completed_tasks,
            "failed_tasks": self.failed_tasks,
            "current_task": self.current_task,
            "current_role": getattr(self, 'current_role', None),
            "errors": getattr(self, 'errors', []),
            "total_estimated_time": self.total_estimated_time,
            "last_updated": datetime.now().isoformat()
        }
        
        try:
            with open(self.state_file, 'w', encoding='utf-8') as f:
                json.dump(state, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Warning: Could not save progress state: {e}")
            
    def _load_state(self) -> bool:
        """Load state from file"""
        if not self.state_file.exists():
            return False
            
        try:
            with open(self.state_file, 'r', encoding='utf-8') as f:
                state = json.load(f)
                
            self.start_time = datetime.fromisoformat(state['start_time']) if state['start_time'] else None
            self.tasks = state.get('tasks', [])
            self.completed_tasks = state.get('completed_tasks', [])
            self.failed_tasks = state.get('failed_tasks', [])
            self.current_task = state.get('current_task')
            self.current_role = state.get('current_role')
            self.errors = state.get('errors', [])
            self.total_estimated_time = state.get('total_estimated_time', 300)
            
            return True
        except Exception as e:
            print(f"Warning: Could not load progress state: {e}")
            return False
            
    def _monitor_loop(self):
        """Background monitoring loop"""
        while self.monitoring:
            try:
                # Update display every 2 seconds
                time.sleep(2)
                
                # Check for completion
                if len(self.completed_tasks) + len(self.failed_tasks) >= len(self.tasks):
                    self.monitoring = False
                    break
                    
            except Exception as e:
                print(f"Monitor error: {e}")
                break
                
    def generate_report(self) -> str:
        """Generate final progress report"""
        summary = self.get_progress_summary()
        
        report = f"""# Execution Progress Report

**Feature:** {self.feature_dir.name}
**Date:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
**Status:** {summary['status'].title()}

## Summary
- **Progress:** {summary['progress_pct']:.1f}% complete
- **Tasks Completed:** {summary['completed']}/{summary['total']}
- **Tasks Failed:** {summary['failed']}
- **Total Time:** {summary['elapsed']}

## Task Details
"""
        
        for i, task in enumerate(self.tasks, 1):
            status = task.get('status', 'pending')
            title = task.get('title', f'Task {i}')
            duration = self._get_task_duration(task)
            
            status_emoji = {
                'completed': '✅',
                'failed': '❌', 
                'in_progress': '🔄',
                'pending': '⏳'
            }.get(status, '❓')
            
            report += f"{i}. {status_emoji} {title}"
            if duration:
                report += f" ({duration})"
            report += "\n"
            
        if hasattr(self, 'errors') and self.errors:
            report += f"\n## Issues Encountered\n"
            for error in self.errors:
                report += f"- {error['error']}\n"
                
        return report

def main():
    """CLI entry point for testing"""
    if len(sys.argv) < 2:
        print("Usage: python progress-monitor.py <feature_dir>")
        sys.exit(1)
        
    feature_dir = sys.argv[1]
    monitor = ProgressMonitor(feature_dir)
    
    # Test with sample tasks
    test_tasks = [
        {"id": "TASK-001", "title": "Validate PRD"},
        {"id": "TASK-002", "title": "Generate tasks"},
        {"id": "TASK-003", "title": "Execute Designer role"},
        {"id": "TASK-004", "title": "Execute Developer role"},
        {"id": "TASK-005", "title": "Execute Tester role"},
        {"id": "TASK-006", "title": "Run quality gate"}
    ]
    
    monitor.start_monitoring(test_tasks)
    
    try:
        # Simulate progress
        for i, task in enumerate(test_tasks):
            monitor.update_task_status(task['id'], 'in_progress')
            monitor.display_progress()
            time.sleep(2)
            
            monitor.update_task_status(task['id'], 'completed')
            monitor.display_progress()
            time.sleep(1)
            
        print("\n✅ All tasks completed!")
        
    except KeyboardInterrupt:
        print("\n⏸️  Monitoring interrupted")
    finally:
        monitor.stop_monitoring()
        
        # Generate report
        report = monitor.generate_report()
        print(f"\n📋 Final Report:\n{report}")

if __name__ == "__main__":
    main()