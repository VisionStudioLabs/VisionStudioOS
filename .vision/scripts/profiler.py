#!/usr/bin/env python3
"""
Performance Profiler - Detect skill bottlenecks
"""

import json
import sys
from pathlib import Path
from datetime import datetime

class PerformanceProfiler:
    def __init__(self, feature_dir):
        self.feature_dir = Path(feature_dir)
        self.runs_dir = Path(".vision/runs")
    
    def analyze(self):
        """Analyze skill execution times"""
        runs = self._collect_runs()
        
        if not runs:
            print("No runs found")
            return {}
        
        stats = self._calculate_stats(runs)
        report = self._generate_report(stats)
        
        # Save report
        report_path = self.feature_dir / "profile.report.json"
        report_path.write_text(json.dumps(report, indent=2))
        
        # Print summary
        self._print_summary(stats)
        
        return report
    
    def _collect_runs(self):
        """Collect execution data from runs"""
        runs = []
        
        if not self.runs_dir.exists():
            return runs
        
        for run_dir in sorted(self.runs_dir.iterdir(), reverse=True)[:10]:
            if not run_dir.is_dir():
                continue
            
            for artifact in run_dir.glob("*.json"):
                try:
                    data = json.loads(artifact.read_text())
                    if "started_at" in data and "ended_at" in data:
                        skill = data.get("id", "unknown")
                        start = datetime.fromisoformat(data["started_at"])
                        end = datetime.fromisoformat(data["ended_at"])
                        duration = (end - start).total_seconds()
                        
                        runs.append({
                            "skill": skill,
                            "duration": duration,
                            "status": data.get("status", "unknown")
                        })
                except:
                    continue
        
        return runs
    
    def _calculate_stats(self, runs):
        """Calculate statistics per skill"""
        stats = {}
        
        for run in runs:
            skill = run["skill"]
            if skill not in stats:
                stats[skill] = {"durations": [], "count": 0, "failures": 0}
            
            stats[skill]["durations"].append(run["duration"])
            stats[skill]["count"] += 1
            if run["status"] != "success":
                stats[skill]["failures"] += 1
        
        # Calculate averages
        for skill, data in stats.items():
            durations = data["durations"]
            data["avg"] = sum(durations) / len(durations)
            data["min"] = min(durations)
            data["max"] = max(durations)
            data["total"] = sum(durations)
        
        return stats
    
    def _generate_report(self, stats):
        """Generate profiling report"""
        sorted_skills = sorted(stats.items(), key=lambda x: x[1]["total"], reverse=True)
        
        return {
            "timestamp": datetime.now().isoformat(),
            "skills_analyzed": len(stats),
            "total_executions": sum(s["count"] for s in stats.values()),
            "skills": {k: v for k, v in sorted_skills},
            "bottlenecks": [k for k, v in sorted_skills[:3]],
            "recommendations": self._generate_recommendations(sorted_skills)
        }
    
    def _generate_recommendations(self, sorted_skills):
        """Generate optimization recommendations"""
        recommendations = []
        
        for skill, data in sorted_skills[:3]:
            if data["avg"] > 5:
                recommendations.append(f"Optimize {skill}: avg {data['avg']:.2f}s (target: <5s)")
            if data["failures"] > 0:
                recommendations.append(f"Fix {skill}: {data['failures']} failures")
        
        return recommendations
    
    def _print_summary(self, stats):
        """Print ASCII flame graph"""
        sorted_skills = sorted(stats.items(), key=lambda x: x[1]["total"], reverse=True)
        
        print("\n=== Performance Profile ===\n")
        
        max_total = max(s[1]["total"] for s in sorted_skills) if sorted_skills else 1
        
        for skill, data in sorted_skills[:10]:
            bar_length = int((data["total"] / max_total) * 40)
            bar = "#" * bar_length
            
            print(f"{skill:30s} {data['avg']:5.2f}s {bar}")
        
        print(f"\nTotal time: {sum(s[1]['total'] for s in sorted_skills):.2f}s")
        print(f"Bottlenecks: {', '.join([s[0] for s in sorted_skills[:3]])}")

def main():
    feature_dir = sys.argv[1] if len(sys.argv) > 1 else "."
    
    profiler = PerformanceProfiler(feature_dir)
    profiler.analyze()

if __name__ == "__main__":
    main()
