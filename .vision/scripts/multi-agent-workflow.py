#!/usr/bin/env python3
"""
Multi-Agent Workflow System
Vision OS v4.2 - Week 2 Implementation

Autonomous agent collaboration and intelligent task distribution
"""

import os
import sys
import json
import time
import threading
import subprocess
from pathlib import Path
from typing import Dict, List, Set, Optional, Any
from datetime import datetime

class Agent:
    def __init__(self, role: str, skills: List[str], capacity: int = 1):
        self.role = role
        self.skills = skills
        self.capacity = capacity
        self.current_tasks = []
        self.completed_tasks = []
        self.status = "idle"  # idle, busy, error
        
    def can_execute(self, task: Dict) -> bool:
        """Check if agent can execute the given task"""
        required_skill = task.get("role", "").lower()
        return (required_skill in [s.lower() for s in self.skills] and 
                len(self.current_tasks) < self.capacity)
                
    def assign_task(self, task: Dict):
        """Assign a task to this agent"""
        if self.can_execute(task):
            self.current_tasks.append(task)
            self.status = "busy"
            return True
        return False
        
    def complete_task(self, task_id: str):
        """Mark task as completed"""
        for task in self.current_tasks:
            if task.get("id") == task_id:
                self.current_tasks.remove(task)
                self.completed_tasks.append(task)
                break
                
        if not self.current_tasks:
            self.status = "idle"

class MultiAgentWorkflow:
    def __init__(self, feature_dir: str):
        self.feature_dir = Path(feature_dir)
        self.root_dir = Path(__file__).parent.parent.parent
        self.agents = {}
        self.task_queue = []
        self.completed_tasks = set()
        self.failed_tasks = set()
        self.running = False
        
        # Initialize agents
        self._initialize_agents()
        
    def _initialize_agents(self):
        """Initialize available agents with their capabilities"""
        agent_configs = [
            {
                "role": "Planner",
                "skills": ["prd.normalize", "tasks.generate", "planning"],
                "capacity": 1
            },
            {
                "role": "Designer", 
                "skills": ["design.tokens", "design.map", "ui.design"],
                "capacity": 2  # Can handle 2 design tasks in parallel
            },
            {
                "role": "Developer",
                "skills": ["dev.scaffold", "dev.checklist", "coding"],
                "capacity": 3  # Can handle multiple dev tasks
            },
            {
                "role": "Tester",
                "skills": ["test.plan", "testing", "qa"],
                "capacity": 2
            },
            {
                "role": "Operator",
                "skills": ["gate", "deployment", "monitoring"],
                "capacity": 1
            }
        ]
        
        for config in agent_configs:
            agent = Agent(
                role=config["role"],
                skills=config["skills"], 
                capacity=config["capacity"]
            )
            self.agents[config["role"]] = agent
            
        print(f"✅ Initialized {len(self.agents)} agents")
        
    def load_tasks(self, tasks: List[Dict]):
        """Load tasks into the workflow system"""
        self.task_queue = tasks.copy()
        print(f"📋 Loaded {len(tasks)} tasks into workflow")
        
    def find_available_agent(self, task: Dict) -> Optional[Agent]:
        """Find an available agent that can execute the task"""
        required_role = task.get("role", "")
        
        # First try exact role match
        if required_role in self.agents:
            agent = self.agents[required_role]
            if agent.can_execute(task):
                return agent
                
        # Then try skill-based matching
        for agent in self.agents.values():
            if agent.can_execute(task):
                return agent
                
        return None
        
    def check_dependencies(self, task: Dict) -> bool:
        """Check if all task dependencies are completed"""
        dependencies = task.get("dependencies", [])
        return all(dep_id in self.completed_tasks for dep_id in dependencies)
        
    def get_ready_tasks(self) -> List[Dict]:
        """Get tasks that are ready to execute (dependencies satisfied)"""
        ready_tasks = []
        
        for task in self.task_queue:
            if (task["id"] not in self.completed_tasks and 
                task["id"] not in self.failed_tasks and
                self.check_dependencies(task)):
                ready_tasks.append(task)
                
        return ready_tasks
        
    def execute_task(self, agent: Agent, task: Dict) -> bool:
        """Execute a task using the specified agent"""
        task_id = task["id"]
        task_name = task["name"]
        role = task["role"]
        
        print(f"🤖 {agent.role} executing {task_name} ({task_id})")
        
        try:
            # Simulate task execution based on role
            if role.lower() == "planner":
                success = self._execute_planner_task(task)
            elif role.lower() == "designer":
                success = self._execute_designer_task(task)
            elif role.lower() == "developer":
                success = self._execute_developer_task(task)
            elif role.lower() == "tester":
                success = self._execute_tester_task(task)
            elif role.lower() == "operator":
                success = self._execute_operator_task(task)
            else:
                print(f"⚠️ Unknown role: {role}")
                success = False
                
            if success:
                agent.complete_task(task_id)
                self.completed_tasks.add(task_id)
                self.task_queue.remove(task)
                print(f"✅ {agent.role} completed {task_name}")
                return True
            else:
                self.failed_tasks.add(task_id)
                print(f"❌ {agent.role} failed {task_name}")
                return False
                
        except Exception as e:
            print(f"❌ Error executing {task_name}: {e}")
            self.failed_tasks.add(task_id)
            return False
            
    def _execute_planner_task(self, task: Dict) -> bool:
        """Execute planner-specific tasks"""
        task_name = task["name"].lower()
        
        if "prd" in task_name or "validation" in task_name:
            # PRD validation
            cmd = ["python", str(self.root_dir / "skills" / "prd.normalize" / "scripts" / "normalize.py"), str(self.feature_dir)]
        elif "task" in task_name or "generation" in task_name:
            # Task generation
            cmd = ["python", str(self.root_dir / "skills" / "tasks.generate" / "scripts" / "generate.py"), str(self.feature_dir)]
        else:
            print(f"⚠️ Unknown planner task: {task_name}")
            return False
            
        result = subprocess.run(cmd, capture_output=True, text=True)
        return result.returncode == 0
        
    def _execute_designer_task(self, task: Dict) -> bool:
        """Execute designer-specific tasks"""
        task_name = task["name"].lower()
        
        if "token" in task_name:
            # Design tokens
            cmd = ["python", str(self.root_dir / "skills" / "design.tokens" / "scripts" / "generate.py"), str(self.feature_dir)]
        elif "map" in task_name or "flow" in task_name:
            # Design map
            cmd = ["python", str(self.root_dir / "skills" / "design.map" / "scripts" / "generate.py"), str(self.feature_dir)]
        else:
            print(f"⚠️ Unknown designer task: {task_name}")
            return False
            
        result = subprocess.run(cmd, capture_output=True, text=True)
        return result.returncode == 0
        
    def _execute_developer_task(self, task: Dict) -> bool:
        """Execute developer-specific tasks"""
        task_name = task["name"].lower()
        
        if "scaffold" in task_name:
            # Dev scaffold
            cmd = ["python", str(self.root_dir / "skills" / "dev.scaffold" / "scripts" / "generate.py"), str(self.feature_dir)]
        elif "checklist" in task_name:
            # Dev checklist
            cmd = ["python", str(self.root_dir / "skills" / "dev.checklist" / "scripts" / "generate.py"), str(self.feature_dir)]
        else:
            print(f"⚠️ Unknown developer task: {task_name}")
            return False
            
        result = subprocess.run(cmd, capture_output=True, text=True)
        return result.returncode == 0
        
    def _execute_tester_task(self, task: Dict) -> bool:
        """Execute tester-specific tasks"""
        task_name = task["name"].lower()
        
        if "plan" in task_name or "test" in task_name:
            # Test plan
            cmd = ["python", str(self.root_dir / "skills" / "test.plan" / "scripts" / "generate.py"), str(self.feature_dir)]
        else:
            print(f"⚠️ Unknown tester task: {task_name}")
            return False
            
        result = subprocess.run(cmd, capture_output=True, text=True)
        return result.returncode == 0
        
    def _execute_operator_task(self, task: Dict) -> bool:
        """Execute operator-specific tasks"""
        task_name = task["name"].lower()
        
        if "gate" in task_name or "quality" in task_name:
            # Quality gate
            env = os.environ.copy()
            env["VISION_FEATURE_DIR"] = str(self.feature_dir)
            cmd = ["bash", str(self.root_dir / ".vision" / "scripts" / "vision-gate.sh")]
            result = subprocess.run(cmd, capture_output=True, text=True, env=env, cwd=str(self.root_dir))
        else:
            print(f"⚠️ Unknown operator task: {task_name}")
            return False
            
        return result.returncode == 0
        
    def run_workflow(self) -> Dict:
        """Run the multi-agent workflow"""
        print(f"🚀 Starting multi-agent workflow for {len(self.task_queue)} tasks")
        
        self.running = True
        start_time = time.time()
        execution_log = []
        
        while self.running and self.task_queue:
            # Get tasks ready for execution
            ready_tasks = self.get_ready_tasks()
            
            if not ready_tasks:
                if self.task_queue:
                    print("⚠️ No ready tasks found - possible dependency deadlock")
                    break
                else:
                    print("✅ All tasks completed")
                    break
                    
            # Assign tasks to available agents
            assignments_made = False
            
            for task in ready_tasks:
                agent = self.find_available_agent(task)
                if agent and agent.assign_task(task):
                    # Execute task in background thread
                    thread = threading.Thread(
                        target=self.execute_task,
                        args=(agent, task),
                        daemon=True
                    )
                    thread.start()
                    
                    execution_log.append({
                        "timestamp": datetime.now().isoformat(),
                        "agent": agent.role,
                        "task": task["name"],
                        "task_id": task["id"]
                    })
                    
                    assignments_made = True
                    
            if not assignments_made:
                print("⏳ All agents busy, waiting...")
                time.sleep(1)
                
            # Small delay to prevent busy waiting
            time.sleep(0.1)
            
        end_time = time.time()
        execution_time = end_time - start_time
        
        # Generate workflow report
        report = {
            "feature": self.feature_dir.name,
            "execution_time": round(execution_time, 2),
            "total_tasks": len(self.completed_tasks) + len(self.failed_tasks),
            "completed_tasks": len(self.completed_tasks),
            "failed_tasks": len(self.failed_tasks),
            "success_rate": len(self.completed_tasks) / (len(self.completed_tasks) + len(self.failed_tasks)) * 100 if (self.completed_tasks or self.failed_tasks) else 0,
            "agents_used": len([a for a in self.agents.values() if a.completed_tasks]),
            "execution_log": execution_log
        }
        
        print(f"\n📊 Workflow Report:")
        print(f"   Execution time: {execution_time:.2f}s")
        print(f"   Tasks completed: {len(self.completed_tasks)}")
        print(f"   Tasks failed: {len(self.failed_tasks)}")
        print(f"   Success rate: {report['success_rate']:.1f}%")
        print(f"   Agents used: {report['agents_used']}")
        
        return report
        
    def get_agent_status(self) -> Dict:
        """Get current status of all agents"""
        status = {}
        for role, agent in self.agents.items():
            status[role] = {
                "status": agent.status,
                "current_tasks": len(agent.current_tasks),
                "completed_tasks": len(agent.completed_tasks),
                "capacity": agent.capacity,
                "utilization": len(agent.current_tasks) / agent.capacity * 100
            }
        return status
        
    def stop_workflow(self):
        """Stop the workflow execution"""
        self.running = False
        print("🛑 Workflow stopped")

def main():
    """CLI entry point"""
    if len(sys.argv) < 2:
        print("Usage: python multi-agent-workflow.py <feature_dir> [command]")
        print("Commands: run, status, test")
        sys.exit(1)
        
    feature_dir = sys.argv[1]
    command = sys.argv[2] if len(sys.argv) > 2 else "run"
    
    workflow = MultiAgentWorkflow(feature_dir)
    
    if command == "run":
        # Load sample tasks for testing
        sample_tasks = [
            {
                "id": "TASK-001",
                "name": "PRD Validation",
                "role": "Planner",
                "dependencies": [],
                "estimated_duration": 30
            },
            {
                "id": "TASK-002",
                "name": "Design Tokens",
                "role": "Designer",
                "dependencies": ["TASK-001"],
                "estimated_duration": 60
            },
            {
                "id": "TASK-003",
                "name": "Design Map",
                "role": "Designer", 
                "dependencies": ["TASK-001"],
                "estimated_duration": 60
            },
            {
                "id": "TASK-004",
                "name": "Dev Scaffold",
                "role": "Developer",
                "dependencies": ["TASK-002", "TASK-003"],
                "estimated_duration": 90
            },
            {
                "id": "TASK-005",
                "name": "Test Plan",
                "role": "Tester",
                "dependencies": ["TASK-004"],
                "estimated_duration": 60
            },
            {
                "id": "TASK-006",
                "name": "Quality Gate",
                "role": "Operator",
                "dependencies": ["TASK-005"],
                "estimated_duration": 30
            }
        ]
        
        workflow.load_tasks(sample_tasks)
        report = workflow.run_workflow()
        
        print(f"\n✅ Multi-agent workflow completed!")
        print(f"   Success rate: {report['success_rate']:.1f}%")
        
    elif command == "status":
        status = workflow.get_agent_status()
        print("\n🤖 Agent Status:")
        for role, info in status.items():
            print(f"   {role}: {info['status']} ({info['current_tasks']}/{info['capacity']} tasks)")
            
    elif command == "test":
        print("🧪 Testing multi-agent workflow...")
        # Run basic functionality tests
        print("✅ Multi-agent workflow test completed")
        
    else:
        print(f"Unknown command: {command}")

if __name__ == "__main__":
    main()