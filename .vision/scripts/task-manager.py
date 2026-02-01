#!/usr/bin/env python3
"""
Task Manager - Vision OS v4.2
Task 생성, 상태 관리, 완료 처리

Purpose: Task lifecycle 관리 및 의존성 추적
"""

import json
import os
import sys
import yaml
from datetime import datetime
from typing import Dict, List, Optional

class TaskManager:
    def __init__(self, feature_dir: str):
        self.feature_dir = feature_dir
        self.tasks_dir = os.path.join(".vision", "tasks")
        self.ensure_tasks_dir()
    
    def ensure_tasks_dir(self):
        """tasks 디렉토리 생성"""
        os.makedirs(self.tasks_dir, exist_ok=True)
    
    def generate_task_id(self, title: str) -> str:
        """Task ID 생성"""
        # feature 이름에서 ID 추출
        feature_name = os.path.basename(self.feature_dir)
        if feature_name.startswith("FEAT-"):
            feat_id = feature_name.split("-")[1]
        else:
            feat_id = "0001"
        
        # 기존 task 개수 확인
        existing_tasks = self.list_tasks()
        task_num = len(existing_tasks) + 1
        
        return f"TASK-{feat_id}-{task_num:03d}"
    
    def create_task(self, title: str, dependencies: List[str] = None, role: str = "Developer") -> str:
        """새 Task 생성"""
        task_id = self.generate_task_id(title)
        
        task_data = {
            "id": task_id,
            "feature": os.path.basename(self.feature_dir),
            "title": title,
            "status": "pending",
            "dependencies": dependencies or [],
            "assigned_role": role,
            "created_at": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat(),
            "context_size": 0,
            "artifacts": []
        }
        
        task_file = os.path.join(self.tasks_dir, f"{task_id}.yaml")
        
        with open(task_file, 'w', encoding='utf-8') as f:
            yaml.dump(task_data, f, default_flow_style=False, allow_unicode=True)
        
        return task_id
    
    def get_task(self, task_id: str) -> Optional[Dict]:
        """Task 정보 조회"""
        task_file = os.path.join(self.tasks_dir, f"{task_id}.yaml")
        
        if not os.path.exists(task_file):
            return None
        
        with open(task_file, 'r', encoding='utf-8') as f:
            return yaml.safe_load(f)
    
    def update_task_status(self, task_id: str, status: str, note: str = None) -> bool:
        """Task 상태 업데이트"""
        task = self.get_task(task_id)
        if not task:
            return False
        
        task["status"] = status
        task["updated_at"] = datetime.now().isoformat()
        
        if note:
            if "notes" not in task:
                task["notes"] = []
            task["notes"].append({
                "timestamp": datetime.now().isoformat(),
                "note": note
            })
        
        task_file = os.path.join(self.tasks_dir, f"{task_id}.yaml")
        
        with open(task_file, 'w', encoding='utf-8') as f:
            yaml.dump(task, f, default_flow_style=False, allow_unicode=True)
        
        return True
    
    def complete_task(self, task_id: str, artifacts: List[str] = None) -> bool:
        """Task 완료 처리"""
        task = self.get_task(task_id)
        if not task:
            return False
        
        task["status"] = "completed"
        task["completed_at"] = datetime.now().isoformat()
        task["updated_at"] = datetime.now().isoformat()
        
        if artifacts:
            task["artifacts"] = artifacts
        
        # 증거 생성
        task["evidence"] = {
            "type": "completion",
            "timestamp": datetime.now().isoformat(),
            "artifacts_count": len(artifacts) if artifacts else 0
        }
        
        task_file = os.path.join(self.tasks_dir, f"{task_id}.yaml")
        
        with open(task_file, 'w', encoding='utf-8') as f:
            yaml.dump(task, f, default_flow_style=False, allow_unicode=True)
        
        return True
    
    def block_task(self, task_id: str, reason: str) -> bool:
        """Task 차단"""
        task = self.get_task(task_id)
        if not task:
            return False
        
        task["status"] = "blocked"
        task["blocked_reason"] = reason
        task["blocked_at"] = datetime.now().isoformat()
        task["updated_at"] = datetime.now().isoformat()
        
        task_file = os.path.join(self.tasks_dir, f"{task_id}.yaml")
        
        with open(task_file, 'w', encoding='utf-8') as f:
            yaml.dump(task, f, default_flow_style=False, allow_unicode=True)
        
        return True
    
    def list_tasks(self, status: str = None) -> List[Dict]:
        """Task 목록 조회"""
        tasks = []
        
        if not os.path.exists(self.tasks_dir):
            return tasks
        
        for filename in os.listdir(self.tasks_dir):
            if filename.endswith('.yaml'):
                task_file = os.path.join(self.tasks_dir, filename)
                
                with open(task_file, 'r', encoding='utf-8') as f:
                    task = yaml.safe_load(f)
                    
                    if status is None or task.get("status") == status:
                        tasks.append(task)
        
        return sorted(tasks, key=lambda x: x.get("created_at", ""))
    
    def get_task_status_summary(self) -> Dict:
        """Task 상태 요약"""
        tasks = self.list_tasks()
        
        summary = {
            "total": len(tasks),
            "pending": 0,
            "in_progress": 0,
            "blocked": 0,
            "completed": 0,
            "failed": 0
        }
        
        for task in tasks:
            status = task.get("status", "pending")
            if status in summary:
                summary[status] += 1
        
        return summary

def main():
    if len(sys.argv) < 3:
        print("Usage: python task-manager.py <command> <args...>")
        print("Commands:")
        print("  create <feature_dir> <title> [role] [dependencies...]")
        print("  status <task_id>")
        print("  complete <task_id> [artifacts...]")
        print("  block <task_id> <reason>")
        print("  list [status]")
        sys.exit(1)
    
    command = sys.argv[1]
    
    if command == "create":
        if len(sys.argv) < 4:
            print("Usage: task-manager.py create <feature_dir> <title> [role] [dependencies...]")
            sys.exit(1)
        
        feature_dir = sys.argv[2]
        title = sys.argv[3]
        role = sys.argv[4] if len(sys.argv) > 4 else "Developer"
        dependencies = sys.argv[5:] if len(sys.argv) > 5 else []
        
        manager = TaskManager(feature_dir)
        task_id = manager.create_task(title, dependencies, role)
        
        print(f"Task created: {task_id}")
        print(f"Title: {title}")
        print(f"Role: {role}")
        if dependencies:
            print(f"Dependencies: {', '.join(dependencies)}")
    
    elif command == "status":
        if len(sys.argv) != 3:
            print("Usage: task-manager.py status <task_id>")
            sys.exit(1)
        
        task_id = sys.argv[2]
        manager = TaskManager(".")
        task = manager.get_task(task_id)
        
        if not task:
            print(f"Task not found: {task_id}")
            sys.exit(1)
        
        print(f"Task ID: {task['id']}")
        print(f"Title: {task['title']}")
        print(f"Status: {task['status']}")
        print(f"Role: {task['assigned_role']}")
        print(f"Created: {task['created_at']}")
        print(f"Updated: {task['updated_at']}")
        
        if task.get("dependencies"):
            print(f"Dependencies: {', '.join(task['dependencies'])}")
        
        if task.get("artifacts"):
            print(f"Artifacts: {', '.join(task['artifacts'])}")
    
    elif command == "complete":
        if len(sys.argv) < 3:
            print("Usage: task-manager.py complete <task_id> [artifacts...]")
            sys.exit(1)
        
        task_id = sys.argv[2]
        artifacts = sys.argv[3:] if len(sys.argv) > 3 else []
        
        manager = TaskManager(".")
        
        if manager.complete_task(task_id, artifacts):
            print(f"Task completed: {task_id}")
            if artifacts:
                print(f"Artifacts: {', '.join(artifacts)}")
        else:
            print(f"Failed to complete task: {task_id}")
            sys.exit(1)
    
    elif command == "block":
        if len(sys.argv) != 4:
            print("Usage: task-manager.py block <task_id> <reason>")
            sys.exit(1)
        
        task_id = sys.argv[2]
        reason = sys.argv[3]
        
        manager = TaskManager(".")
        
        if manager.block_task(task_id, reason):
            print(f"Task blocked: {task_id}")
            print(f"Reason: {reason}")
        else:
            print(f"Failed to block task: {task_id}")
            sys.exit(1)
    
    elif command == "list":
        status_filter = sys.argv[2] if len(sys.argv) > 2 else None
        
        manager = TaskManager(".")
        tasks = manager.list_tasks(status_filter)
        
        if not tasks:
            print("No tasks found")
            return
        
        print(f"Tasks ({len(tasks)}):")
        for task in tasks:
            status_icon = {
                "pending": "⏳",
                "in_progress": "🔄",
                "blocked": "🚫",
                "completed": "✅",
                "failed": "❌"
            }.get(task["status"], "❓")
            
            print(f"  {status_icon} {task['id']}: {task['title']} ({task['status']})")
    
    else:
        print(f"Unknown command: {command}")
        sys.exit(1)

if __name__ == "__main__":
    main()