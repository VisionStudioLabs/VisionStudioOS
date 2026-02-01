#!/usr/bin/env python3
"""
Task Dependency Resolver - Vision OS v4.2
의존성 자동 해결 및 실행 순서 최적화

Purpose: DAG 기반 task 의존성 해결 및 병렬 실행 최적화
"""

import json
import os
import sys
from typing import Dict, List, Set, Tuple
from collections import defaultdict, deque
import networkx as nx
from datetime import datetime

class TaskDependencyResolver:
    def __init__(self, feature_dir: str):
        self.feature_dir = feature_dir
        self.tasks_file = os.path.join(feature_dir, "feature.tasks.md")
        self.dependencies_file = os.path.join(feature_dir, "feature.dependencies.json")
        self.graph = nx.DiGraph()
        
    def load_dependencies(self) -> Dict:
        """의존성 파일 로드"""
        if not os.path.exists(self.dependencies_file):
            return {}
        
        with open(self.dependencies_file, 'r', encoding='utf-8') as f:
            return json.load(f)
    
    def build_dependency_graph(self) -> bool:
        """의존성 그래프 구축"""
        deps = self.load_dependencies()
        
        # 노드 추가
        for task_id in deps.get('tasks', {}):
            self.graph.add_node(task_id)
        
        # 엣지 추가 (의존성)
        for task_id, task_info in deps.get('tasks', {}).items():
            for dep in task_info.get('depends_on', []):
                self.graph.add_edge(dep, task_id)  # dep -> task_id
        
        return True
    
    def detect_cycles(self) -> List[List[str]]:
        """순환 의존성 감지"""
        try:
            cycles = list(nx.simple_cycles(self.graph))
            return cycles
        except:
            return []
    
    def get_executable_tasks(self, completed_tasks: Set[str] = None) -> List[str]:
        """현재 실행 가능한 task 목록 반환"""
        if completed_tasks is None:
            completed_tasks = set()
        
        executable = []
        
        for node in self.graph.nodes():
            if node in completed_tasks:
                continue
                
            # 모든 의존성이 완료되었는지 확인
            dependencies = list(self.graph.predecessors(node))
            if all(dep in completed_tasks for dep in dependencies):
                executable.append(node)
        
        return executable
    
    def get_parallel_groups(self, completed_tasks: Set[str] = None) -> List[List[str]]:
        """병렬 실행 가능한 task 그룹 반환"""
        if completed_tasks is None:
            completed_tasks = set()
        
        groups = []
        remaining_tasks = set(self.graph.nodes()) - completed_tasks
        
        while remaining_tasks:
            # 현재 실행 가능한 task들
            executable = []
            for task in remaining_tasks:
                deps = list(self.graph.predecessors(task))
                if all(dep in completed_tasks for dep in deps):
                    executable.append(task)
            
            if not executable:
                break  # 더 이상 실행할 수 없음
            
            groups.append(executable)
            completed_tasks.update(executable)
            remaining_tasks -= set(executable)
        
        return groups
    
    def generate_execution_plan(self) -> Dict:
        """전체 실행 계획 생성"""
        if not self.build_dependency_graph():
            return {"error": "Failed to build dependency graph"}
        
        # 순환 의존성 검사
        cycles = self.detect_cycles()
        if cycles:
            return {
                "error": "Circular dependencies detected",
                "cycles": cycles
            }
        
        # 병렬 그룹 생성
        parallel_groups = self.get_parallel_groups()
        
        # 실행 계획 생성
        plan = {
            "total_tasks": len(self.graph.nodes()),
            "parallel_groups": len(parallel_groups),
            "estimated_time": len(parallel_groups) * 60,  # 그룹당 1분 가정
            "execution_order": []
        }
        
        for i, group in enumerate(parallel_groups):
            plan["execution_order"].append({
                "group": i + 1,
                "tasks": group,
                "parallel": len(group) > 1,
                "estimated_duration": 60  # 초
            })
        
        return plan
    
    def optimize_execution_order(self) -> List[str]:
        """실행 순서 최적화 (토폴로지 정렬)"""
        try:
            return list(nx.topological_sort(self.graph))
        except nx.NetworkXError:
            return []
    
    def save_execution_plan(self, plan: Dict) -> str:
        """실행 계획 저장"""
        plan_file = os.path.join(self.feature_dir, "feature.execution.plan.json")
        
        with open(plan_file, 'w', encoding='utf-8') as f:
            json.dump(plan, f, indent=2, ensure_ascii=False)
        
        return plan_file

def main():
    if len(sys.argv) != 2:
        print("Usage: python task-dependency-resolver.py <feature_dir>")
        sys.exit(1)
    
    feature_dir = sys.argv[1]
    
    if not os.path.exists(feature_dir):
        print(f"Error: Feature directory not found: {feature_dir}")
        sys.exit(1)
    
    resolver = TaskDependencyResolver(feature_dir)
    
    # 실행 계획 생성
    plan = resolver.generate_execution_plan()
    
    if "error" in plan:
        print(f"Error: {plan['error']}")
        if "cycles" in plan:
            print("Circular dependencies:")
            for cycle in plan["cycles"]:
                print(f"  {' -> '.join(cycle + [cycle[0]])}")
        sys.exit(1)
    
    # 계획 저장
    plan_file = resolver.save_execution_plan(plan)
    
    # 결과 출력
    print("Task Dependency Resolution Complete")
    print(f"Total tasks: {plan['total_tasks']}")
    print(f"Parallel groups: {plan['parallel_groups']}")
    print(f"Estimated time: {plan['estimated_time']}s")
    print(f"Plan saved to: {plan_file}")
    
    # 실행 순서 출력
    print("\nExecution Order:")
    for group in plan["execution_order"]:
        if group["parallel"]:
            print(f"  Group {group['group']} (parallel): {', '.join(group['tasks'])}")
        else:
            print(f"  Group {group['group']}: {group['tasks'][0]}")

if __name__ == "__main__":
    main()