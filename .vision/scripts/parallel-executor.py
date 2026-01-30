#!/usr/bin/env python3
"""
Parallel Executor - Run independent skills concurrently
"""

import json
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from datetime import datetime

class ParallelExecutor:
    def __init__(self, feature_dir):
        self.feature_dir = Path(feature_dir)
        self.max_workers = 4
        
        # Define skill dependencies
        self.dependencies = {
            "prd.normalize": [],
            "fixups.generate": ["prd.normalize"],
            "tasks.generate": ["prd.normalize"],
            "design.tokens": ["prd.normalize"],
            "design.map": ["design.tokens"],
            "dev.scaffold": ["design.tokens"],
            "dev.checklist": ["dev.scaffold"],
            "test.plan": ["prd.normalize"]
        }
    
    def execute(self, skills):
        """Execute skills in parallel where possible"""
        completed = set()
        results = {}
        
        while len(completed) < len(skills):
            # Find skills ready to run (dependencies met)
            ready = [
                skill for skill in skills
                if skill not in completed
                and all(dep in completed for dep in self.dependencies.get(skill, []))
            ]
            
            if not ready:
                break
            
            # Run ready skills in parallel
            batch_results = self._run_batch(ready)
            results.update(batch_results)
            completed.update(ready)
        
        return results
    
    def _run_batch(self, skills):
        """Run a batch of skills in parallel"""
        results = {}
        
        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            futures = {
                executor.submit(self._run_skill, skill): skill
                for skill in skills
            }
            
            for future in as_completed(futures):
                skill = futures[future]
                try:
                    result = future.result()
                    results[skill] = result
                    print(f"[OK] {skill}: {result['duration']:.2f}s")
                except Exception as e:
                    results[skill] = {"status": "error", "error": str(e)}
                    print(f"[FAIL] {skill}: {e}")
        
        return results
    
    def _run_skill(self, skill):
        """Run a single skill"""
        start = datetime.now()
        
        cmd = ["python", f"skills/{skill}/scripts/generate.py", str(self.feature_dir)]
        
        try:
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            end = datetime.now()
            
            return {
                "status": "success" if result.returncode == 0 else "failed",
                "duration": (end - start).total_seconds(),
                "output": result.stdout
            }
        except subprocess.TimeoutExpired:
            return {"status": "timeout", "duration": 30}
        except Exception as e:
            return {"status": "error", "error": str(e)}

def main():
    if len(sys.argv) < 2:
        print("Usage: python parallel-executor.py <feature-dir> [skills...]")
        sys.exit(1)
    
    feature_dir = sys.argv[1]
    skills = sys.argv[2:] if len(sys.argv) > 2 else [
        "prd.normalize", "tasks.generate", "design.tokens", "test.plan"
    ]
    
    print(f"Executing {len(skills)} skills in parallel...")
    print(f"Feature: {feature_dir}\n")
    
    executor = ParallelExecutor(feature_dir)
    start = datetime.now()
    
    results = executor.execute(skills)
    
    end = datetime.now()
    total_time = (end - start).total_seconds()
    
    print(f"\nTotal time: {total_time:.2f}s")
    print(f"Success: {sum(1 for r in results.values() if r.get('status') == 'success')}/{len(skills)}")

if __name__ == "__main__":
    main()
