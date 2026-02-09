#!/usr/bin/env python3
"""
Vision OS System Optimizer
Automated file system cleanup and performance optimization
"""

import os
import shutil
import glob
import json
from pathlib import Path
from datetime import datetime, timedelta

class SystemOptimizer:
    def __init__(self, repo_root):
        self.repo_root = Path(repo_root)
        self.stats = {
            'files_removed': 0,
            'dirs_removed': 0,
            'space_saved': 0,
            'optimizations': []
        }
    
    def cleanup_temp_files(self):
        """Remove temporary and backup files"""
        patterns = [
            '**/*.bak',
            '**/*.tmp',
            '**/*.temp',
            '**/*.log',
            '**/.cache',
            '**/design-system-*.json',
            '**/design-tokens-*.css',
            '**/evolutionary-design-*.json'
        ]
        
        for pattern in patterns:
            for file_path in self.repo_root.glob(pattern):
                if file_path.is_file():
                    size = file_path.stat().st_size
                    file_path.unlink()
                    self.stats['files_removed'] += 1
                    self.stats['space_saved'] += size
                    self.stats['optimizations'].append(f"Removed temp file: {file_path.name}")
    
    def cleanup_duplicate_scripts(self):
        """Remove duplicate and redundant scripts"""
        scripts_dir = self.repo_root / '.vision' / 'scripts'
        duplicates = [
            'approval-check-simple.ps1',
            'approval-check-wrapper.sh',
            'test-hybrid-simple.py',
            'test-task-dependency-simple.py'
        ]
        
        for script in duplicates:
            script_path = scripts_dir / script
            if script_path.exists():
                size = script_path.stat().st_size
                script_path.unlink()
                self.stats['files_removed'] += 1
                self.stats['space_saved'] += size
                self.stats['optimizations'].append(f"Removed duplicate script: {script}")
    
    def cleanup_old_runs(self, days_to_keep=7):
        """Clean up old run directories"""
        runs_dir = self.repo_root / '.vision' / 'runs'
        if not runs_dir.exists():
            return
        
        cutoff_date = datetime.now() - timedelta(days=days_to_keep)
        
        for run_dir in runs_dir.iterdir():
            if run_dir.is_dir():
                try:
                    # Check if directory is older than cutoff
                    dir_time = datetime.fromtimestamp(run_dir.stat().st_mtime)
                    if dir_time < cutoff_date:
                        size = sum(f.stat().st_size for f in run_dir.rglob('*') if f.is_file())
                        shutil.rmtree(run_dir)
                        self.stats['dirs_removed'] += 1
                        self.stats['space_saved'] += size
                        self.stats['optimizations'].append(f"Removed old run: {run_dir.name}")
                except Exception as e:
                    print(f"Warning: Could not remove {run_dir}: {e}")
    
    def optimize_yaml_cache(self):
        """Optimize YAML cache files"""
        cache_files = list(self.repo_root.rglob('*.cache.yaml'))
        for cache_file in cache_files:
            if cache_file.stat().st_size > 1024 * 1024:  # > 1MB
                size = cache_file.stat().st_size
                cache_file.unlink()
                self.stats['files_removed'] += 1
                self.stats['space_saved'] += size
                self.stats['optimizations'].append(f"Removed large cache: {cache_file.name}")
    
    def generate_report(self):
        """Generate optimization report"""
        report = {
            'timestamp': datetime.now().isoformat(),
            'statistics': self.stats,
            'space_saved_mb': round(self.stats['space_saved'] / (1024 * 1024), 2),
            'summary': f"Removed {self.stats['files_removed']} files, {self.stats['dirs_removed']} directories"
        }
        
        report_path = self.repo_root / '.vision' / 'runs' / 'optimization-report.json'
        report_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(report_path, 'w') as f:
            json.dump(report, f, indent=2)
        
        return report
    
    def run_optimization(self):
        """Run complete system optimization"""
        print("Starting Vision OS System Optimization...")
        
        self.cleanup_temp_files()
        self.cleanup_duplicate_scripts()
        self.cleanup_old_runs()
        self.optimize_yaml_cache()
        
        report = self.generate_report()
        
        print("Optimization Complete!")
        print(f"   Files removed: {report['statistics']['files_removed']}")
        print(f"   Directories removed: {report['statistics']['dirs_removed']}")
        print(f"   Space saved: {report['space_saved_mb']} MB")
        print(f"   Report saved: .vision/runs/optimization-report.json")
        
        return report

if __name__ == "__main__":
    import sys
    repo_root = sys.argv[1] if len(sys.argv) > 1 else "."
    optimizer = SystemOptimizer(repo_root)
    optimizer.run_optimization()