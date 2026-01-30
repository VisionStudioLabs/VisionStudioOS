#!/usr/bin/env python3
"""
Performance Dashboard - System health monitoring
"""

import json
import sys
from pathlib import Path
from datetime import datetime, timedelta
from collections import defaultdict

class Dashboard:
    def __init__(self):
        self.runs_dir = Path(".vision/runs")
        self.features_dir = Path("features")
    
    def generate(self):
        """Generate dashboard report"""
        metrics = {
            "gate_pass_rate": self._gate_pass_rate(),
            "avg_execution_time": self._avg_execution_time(),
            "prd_health_distribution": self._prd_health_distribution(),
            "top_failures": self._top_failures(),
            "trend_7days": self._trend_7days()
        }
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "metrics": metrics,
            "summary": self._generate_summary(metrics)
        }
        
        # Save report
        Path("dashboard.report.json").write_text(json.dumps(report, indent=2))
        
        # Print dashboard
        self._print_dashboard(metrics)
        
        return report
    
    def _gate_pass_rate(self):
        """Calculate gate pass rate"""
        total = 0
        passed = 0
        
        for feature_dir in self.features_dir.glob("FEAT-*"):
            report_file = feature_dir / "feature.prd.report.json"
            if report_file.exists():
                total += 1
                try:
                    data = json.loads(report_file.read_text())
                    if data.get("health") == "GREEN":
                        passed += 1
                except:
                    pass
        
        return (passed / total * 100) if total > 0 else 0
    
    def _avg_execution_time(self):
        """Calculate average execution time"""
        times = []
        
        if self.runs_dir.exists():
            for run_dir in self.runs_dir.iterdir():
                if run_dir.is_dir():
                    for artifact in run_dir.glob("*.json"):
                        try:
                            data = json.loads(artifact.read_text())
                            if "started_at" in data and "ended_at" in data:
                                start = datetime.fromisoformat(data["started_at"])
                                end = datetime.fromisoformat(data["ended_at"])
                                times.append((end - start).total_seconds())
                        except:
                            pass
        
        return sum(times) / len(times) if times else 0
    
    def _prd_health_distribution(self):
        """Get PRD health distribution"""
        distribution = {"GREEN": 0, "YELLOW": 0, "RED": 0}
        
        for feature_dir in self.features_dir.glob("FEAT-*"):
            report_file = feature_dir / "feature.prd.report.json"
            if report_file.exists():
                try:
                    data = json.loads(report_file.read_text())
                    health = data.get("health", "RED")
                    distribution[health] = distribution.get(health, 0) + 1
                except:
                    pass
        
        return distribution
    
    def _top_failures(self):
        """Get top failure reasons"""
        failures = defaultdict(int)
        
        for feature_dir in self.features_dir.glob("FEAT-*"):
            report_file = feature_dir / "feature.prd.report.json"
            if report_file.exists():
                try:
                    data = json.loads(report_file.read_text())
                    for warning in data.get("warnings", []):
                        failures[warning] += 1
                except:
                    pass
        
        return sorted(failures.items(), key=lambda x: x[1], reverse=True)[:5]
    
    def _trend_7days(self):
        """Calculate 7-day trend"""
        # Simplified: just count runs per day
        trend = defaultdict(int)
        cutoff = datetime.now() - timedelta(days=7)
        
        if self.runs_dir.exists():
            for run_dir in self.runs_dir.iterdir():
                if run_dir.is_dir():
                    try:
                        run_date = datetime.strptime(run_dir.name[:8], "%Y%m%d")
                        if run_date >= cutoff:
                            day = run_date.strftime("%Y-%m-%d")
                            trend[day] += 1
                    except:
                        pass
        
        return dict(sorted(trend.items()))
    
    def _generate_summary(self, metrics):
        """Generate summary text"""
        return {
            "status": "HEALTHY" if metrics["gate_pass_rate"] > 80 else "NEEDS_ATTENTION",
            "gate_pass_rate": f"{metrics['gate_pass_rate']:.1f}%",
            "avg_execution": f"{metrics['avg_execution_time']:.2f}s"
        }
    
    def _print_dashboard(self, metrics):
        """Print ASCII dashboard"""
        print("\n" + "="*50)
        print("  VISION OS DASHBOARD")
        print("="*50 + "\n")
        
        print(f"Gate Pass Rate:     {metrics['gate_pass_rate']:.1f}%")
        print(f"Avg Execution Time: {metrics['avg_execution_time']:.2f}s")
        
        print("\nPRD Health Distribution:")
        dist = metrics['prd_health_distribution']
        total = sum(dist.values())
        if total > 0:
            for health, count in dist.items():
                pct = count / total * 100
                bar = "#" * int(pct / 5)
                print(f"  {health:6s} {count:3d} ({pct:5.1f}%) {bar}")
        
        print("\nTop Failures:")
        for i, (reason, count) in enumerate(metrics['top_failures'][:5], 1):
            print(f"  {i}. {reason} ({count}x)")
        
        print("\n7-Day Trend:")
        for day, count in list(metrics['trend_7days'].items())[-7:]:
            bar = "#" * count
            print(f"  {day} {bar} ({count})")
        
        print("\n" + "="*50 + "\n")

def main():
    dashboard = Dashboard()
    dashboard.generate()

if __name__ == "__main__":
    main()
