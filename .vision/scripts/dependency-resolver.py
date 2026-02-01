#!/usr/bin/env python3
"""
Task Dependency Resolver
Vision OS v4.2 - Week 2 Implementation

Automatic dependency resolution and parallel execution optimization
"""

import os
import sys
import json
import networkx as nx
from pathlib import Path
from typing import Dict, List, Set, Tuple, Optional

class TaskDependencyResolver:
    def __init__(self, feature_dir: str):
        self.feature_dir = Path(feature_dir)
        self.root_dir = Path(__file__).parent.parent.parent
        self.graphs_dir = self.root_dir / ".vision" / "graphs"
        self.graphs_dir.mkdir(exist_ok=True)
        
        # Dependency graph
        self.graph = nx.DiGraph()
        self.tasks = {}
        
    def parse_dependencies(self, dependencies_file: str = None) -> Dict:
        """Parse feature.dependencies.json and build DAG"""
        if not dependencies_file:
            dependencies_file = self.feature_dir / "feature.dependencies.json"
            
        if not Path(dependencies_file).exists():
            print(f"No dependencies file found: {dependencies_file}")
            return self._generate_default_dependencies()
            
        try:
            with open(dependencies_file, 'r', encoding='utf-8') as f:
                deps_data = json.load(f)
                
            # Build graph from dependencies
            self._build_graph(deps_data)
            
            print(f"✅ Parsed {len(self.tasks)} tasks with dependencies")
            return deps_data
            
        except Exception as e:
            print(f"❌ Failed to parse dependencies: {e}")
            return self._generate_default_dependencies()
            
    def _generate_default_dependencies(self) -> Dict:
        """Generate default task dependencies based on VisionOS workflow"""
        default_deps = {
            "tasks": [
                {
                    "id": "TASK-001",
                    "name": "PRD Validation",
                    "role": "Planner",
                    "dependencies": [],
                    "estimated_duration": 30
                },
                {
                    "id": "TASK-002", 
                    "name": "Task Generation",
                    "role": "Planner",
                    "dependencies": ["TASK-001"],
                    "estimated_duration": 45
                },
                {
                    "id": "TASK-003",
                    "name": "Design Tokens",
                    "role": "Designer", 
                    "dependencies": ["TASK-002"],
                    "estimated_duration": 60
                },
                {
                    "id": "TASK-004",
                    "name": "Design Map",
                    "role": "Designer",
                    "dependencies": ["TASK-002"],
                    "estimated_duration": 60
                },
                {
                    "id": "TASK-005",
                    "name": "Dev Scaffold",
                    "role": "Developer",
                    "dependencies": ["TASK-003", "TASK-004"],
                    "estimated_duration": 90
                },
                {
                    "id": "TASK-006",
                    "name": "Test Plan",
                    "role": "Tester",
                    "dependencies": ["TASK-005"],
                    "estimated_duration": 60
                },
                {
                    "id": "TASK-007",
                    "name": "Quality Gate",
                    "role": "Operator",
                    "dependencies": ["TASK-006"],
                    "estimated_duration": 30
                }
            ]
        }
        
        self._build_graph(default_deps)
        return default_deps
        
    def _build_graph(self, deps_data: Dict):
        """Build NetworkX graph from dependencies data"""
        self.graph.clear()
        self.tasks = {}
        
        # Add nodes
        for task in deps_data.get("tasks", []):
            task_id = task["id"]
            self.tasks[task_id] = task
            self.graph.add_node(task_id, **task)
            
        # Add edges (dependencies)
        for task in deps_data.get("tasks", []):
            task_id = task["id"]
            for dep_id in task.get("dependencies", []):
                if dep_id in self.tasks:
                    self.graph.add_edge(dep_id, task_id)  # dep -> task
                    
    def detect_cycles(self) -> List[List[str]]:
        """Detect circular dependencies"""
        try:
            cycles = list(nx.simple_cycles(self.graph))
            if cycles:
                print(f"⚠️ Detected {len(cycles)} circular dependencies:")
                for i, cycle in enumerate(cycles, 1):
                    print(f"  {i}. {' -> '.join(cycle)} -> {cycle[0]}")
            return cycles
        except Exception as e:
            print(f"❌ Error detecting cycles: {e}")
            return []
            
    def find_parallel_tasks(self) -> List[List[str]]:
        """Find tasks that can be executed in parallel"""
        if not nx.is_directed_acyclic_graph(self.graph):
            print("❌ Cannot parallelize: graph contains cycles")
            return []
            
        # Get topological levels
        levels = []
        remaining_nodes = set(self.graph.nodes())
        
        while remaining_nodes:
            # Find nodes with no dependencies in remaining set
            ready_nodes = []
            for node in remaining_nodes:
                deps = set(self.graph.predecessors(node))
                if not deps.intersection(remaining_nodes):
                    ready_nodes.append(node)
                    
            if not ready_nodes:
                print("❌ Cannot find ready nodes - possible cycle")
                break
                
            levels.append(ready_nodes)
            remaining_nodes -= set(ready_nodes)
            
        print(f"✅ Found {len(levels)} parallel execution levels:")
        for i, level in enumerate(levels, 1):
            task_names = [self.tasks[tid]["name"] for tid in level]
            print(f"  Level {i}: {', '.join(task_names)} ({len(level)} tasks)")
            
        return levels
        
    def optimize_execution_order(self) -> Dict:
        """Optimize execution order for minimum total time"""
        if not nx.is_directed_acyclic_graph(self.graph):
            return {"error": "Cannot optimize: graph contains cycles"}
            
        parallel_levels = self.find_parallel_tasks()
        
        # Calculate timing for each level
        level_timings = []
        total_time = 0
        
        for i, level in enumerate(parallel_levels):
            # Max duration in this level (parallel execution)
            level_duration = max(
                self.tasks[task_id].get("estimated_duration", 60) 
                for task_id in level
            )
            level_timings.append({
                "level": i + 1,
                "tasks": level,
                "duration": level_duration,
                "parallel_count": len(level)
            })
            total_time += level_duration
            
        # Calculate sequential time for comparison
        sequential_time = sum(
            task.get("estimated_duration", 60) 
            for task in self.tasks.values()
        )
        
        time_saved = sequential_time - total_time
        improvement_pct = (time_saved / sequential_time * 100) if sequential_time > 0 else 0
        
        optimization_result = {
            "parallel_levels": level_timings,
            "total_parallel_time": total_time,
            "total_sequential_time": sequential_time,
            "time_saved": time_saved,
            "improvement_percentage": round(improvement_pct, 1),
            "parallelizable_tasks": sum(len(level) for level in parallel_levels),
            "total_tasks": len(self.tasks)
        }
        
        print(f"🚀 Optimization Results:")
        print(f"  Sequential time: {sequential_time}s")
        print(f"  Parallel time: {total_time}s") 
        print(f"  Time saved: {time_saved}s ({improvement_pct:.1f}% faster)")
        
        return optimization_result
        
    def generate_execution_plan(self) -> Dict:
        """Generate complete execution plan with dependencies"""
        cycles = self.detect_cycles()
        if cycles:
            return {
                "error": "Cannot generate plan: circular dependencies detected",
                "cycles": cycles
            }
            
        optimization = self.optimize_execution_order()
        parallel_levels = self.find_parallel_tasks()
        
        execution_plan = {
            "feature": self.feature_dir.name,
            "total_tasks": len(self.tasks),
            "execution_levels": len(parallel_levels),
            "estimated_time": optimization.get("total_parallel_time", 0),
            "improvement": f"{optimization.get('improvement_percentage', 0):.1f}%",
            "levels": []
        }
        
        for i, level in enumerate(parallel_levels):
            level_tasks = []
            for task_id in level:
                task = self.tasks[task_id]
                level_tasks.append({
                    "id": task_id,
                    "name": task["name"],
                    "role": task["role"],
                    "duration": task.get("estimated_duration", 60),
                    "dependencies": task.get("dependencies", [])
                })
                
            execution_plan["levels"].append({
                "level": i + 1,
                "parallel": len(level) > 1,
                "tasks": level_tasks,
                "max_duration": max(t["duration"] for t in level_tasks)
            })
            
        return execution_plan
        
    def save_execution_plan(self, plan: Dict) -> str:
        """Save execution plan to file"""
        plan_file = self.graphs_dir / f"{self.feature_dir.name}-execution-plan.json"
        
        try:
            with open(plan_file, 'w', encoding='utf-8') as f:
                json.dump(plan, f, indent=2, ensure_ascii=False)
                
            print(f"💾 Execution plan saved: {plan_file}")
            return str(plan_file)
            
        except Exception as e:
            print(f"❌ Failed to save execution plan: {e}")
            return ""
            
    def visualize_dependencies(self) -> str:
        """Generate visual dependency graph"""
        try:
            import matplotlib.pyplot as plt
            
            # Create layout
            pos = nx.spring_layout(self.graph, k=2, iterations=50)
            
            # Create figure
            plt.figure(figsize=(12, 8))
            
            # Draw nodes
            nx.draw_networkx_nodes(self.graph, pos, 
                                 node_color='lightblue', 
                                 node_size=2000,
                                 alpha=0.7)
            
            # Draw edges
            nx.draw_networkx_edges(self.graph, pos,
                                 edge_color='gray',
                                 arrows=True,
                                 arrowsize=20,
                                 alpha=0.6)
            
            # Draw labels
            labels = {node: f"{node}\n{self.tasks[node]['name']}" 
                     for node in self.graph.nodes()}
            nx.draw_networkx_labels(self.graph, pos, labels, font_size=8)
            
            plt.title(f"Task Dependencies - {self.feature_dir.name}")
            plt.axis('off')
            
            # Save graph
            graph_file = self.graphs_dir / f"{self.feature_dir.name}-dependencies.png"
            plt.savefig(graph_file, dpi=300, bbox_inches='tight')
            plt.close()
            
            print(f"📊 Dependency graph saved: {graph_file}")
            return str(graph_file)
            
        except ImportError:
            print("⚠️ matplotlib not available - skipping visualization")
            return ""
        except Exception as e:
            print(f"❌ Failed to create visualization: {e}")
            return ""
            
    def get_ready_tasks(self, completed_tasks: Set[str]) -> List[str]:
        """Get tasks that are ready to execute given completed tasks"""
        ready_tasks = []
        
        for task_id in self.tasks:
            if task_id in completed_tasks:
                continue
                
            # Check if all dependencies are completed
            dependencies = set(self.graph.predecessors(task_id))
            if dependencies.issubset(completed_tasks):
                ready_tasks.append(task_id)
                
        return ready_tasks

def main():
    """CLI entry point"""
    if len(sys.argv) < 2:
        print("Usage: python dependency-resolver.py <feature_dir> [command]")
        print("Commands: parse, optimize, plan, visualize")
        sys.exit(1)
        
    feature_dir = sys.argv[1]
    command = sys.argv[2] if len(sys.argv) > 2 else "plan"
    
    resolver = TaskDependencyResolver(feature_dir)
    
    if command == "parse":
        deps = resolver.parse_dependencies()
        print(f"Parsed {len(deps.get('tasks', []))} tasks")
        
    elif command == "optimize":
        resolver.parse_dependencies()
        optimization = resolver.optimize_execution_order()
        print(f"Optimization: {optimization.get('improvement_percentage', 0):.1f}% faster")
        
    elif command == "plan":
        resolver.parse_dependencies()
        plan = resolver.generate_execution_plan()
        
        if "error" in plan:
            print(f"❌ {plan['error']}")
        else:
            resolver.save_execution_plan(plan)
            print(f"✅ Execution plan generated for {plan['total_tasks']} tasks")
            print(f"   Levels: {plan['execution_levels']}")
            print(f"   Time: {plan['estimated_time']}s")
            print(f"   Improvement: {plan['improvement']}")
            
    elif command == "visualize":
        resolver.parse_dependencies()
        graph_file = resolver.visualize_dependencies()
        if graph_file:
            print(f"✅ Visualization created: {graph_file}")
            
    else:
        print(f"Unknown command: {command}")

if __name__ == "__main__":
    main()