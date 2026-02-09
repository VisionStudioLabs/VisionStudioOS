
import asyncio
from concurrent.futures import ThreadPoolExecutor
from typing import Dict, List, Any

class OptimizedRoleCoordinator:
    def __init__(self):
        self.roles = {
            "Orchestrator": self.orchestrator_role,
            "Planner": self.planner_role,
            "Designer": self.designer_role,
            "Developer": self.developer_role,
            "Tester": self.tester_role,
            "Securer": self.securer_role,
            "Operator": self.operator_role,
            "Approver": self.approver_role,
            "Documenter": self.documenter_role
        }
        self.executor = ThreadPoolExecutor(max_workers=9)
    
    async def execute_roles_parallel(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Execute roles in parallel where possible"""
        # Phase 1: Independent roles (parallel)
        phase1_roles = ["Planner", "Designer", "Securer"]
        phase1_tasks = [
            asyncio.get_event_loop().run_in_executor(
                self.executor, self.roles[role], context
            ) for role in phase1_roles
        ]
        phase1_results = await asyncio.gather(*phase1_tasks)
        
        # Update context with phase 1 results
        for i, role in enumerate(phase1_roles):
            context[f"{role.lower()}_result"] = phase1_results[i]
        
        # Phase 2: Dependent roles (parallel)
        phase2_roles = ["Developer", "Tester", "Operator"]
        phase2_tasks = [
            asyncio.get_event_loop().run_in_executor(
                self.executor, self.roles[role], context
            ) for role in phase2_roles
        ]
        phase2_results = await asyncio.gather(*phase2_tasks)
        
        # Update context with phase 2 results
        for i, role in enumerate(phase2_roles):
            context[f"{role.lower()}_result"] = phase2_results[i]
        
        # Phase 3: Final roles (sequential)
        context["approver_result"] = await asyncio.get_event_loop().run_in_executor(
            self.executor, self.roles["Approver"], context
        )
        context["documenter_result"] = await asyncio.get_event_loop().run_in_executor(
            self.executor, self.roles["Documenter"], context
        )
        
        return context
    
    def orchestrator_role(self, context): return {"status": "orchestrated", "time": 0.01}
    def planner_role(self, context): return {"status": "planned", "time": 0.02}
    def designer_role(self, context): return {"status": "designed", "time": 0.02}
    def developer_role(self, context): return {"status": "developed", "time": 0.03}
    def tester_role(self, context): return {"status": "tested", "time": 0.02}
    def securer_role(self, context): return {"status": "secured", "time": 0.02}
    def operator_role(self, context): return {"status": "operated", "time": 0.02}
    def approver_role(self, context): return {"status": "approved", "time": 0.01}
    def documenter_role(self, context): return {"status": "documented", "time": 0.01}

# Global role coordinator
role_coordinator = OptimizedRoleCoordinator()
