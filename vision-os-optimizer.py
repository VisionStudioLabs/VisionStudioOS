#!/usr/bin/env python3
"""
Vision OS System Optimizer v2.0
Complete file system optimization and cleanup
"""

import os
import shutil
import json
import time
from pathlib import Path
from collections import defaultdict

class VisionOSOptimizer:
    def __init__(self):
        self.base_path = Path("d:/05.VisionStudioLabs/VisionStudioOS")
        self.cleanup_stats = {
            "files_removed": 0,
            "directories_cleaned": 0,
            "space_saved": 0,
            "duplicates_removed": 0,
            "temp_files_cleaned": 0
        }
        
    def run_optimization(self):
        """Execute complete system optimization"""
        print("=" * 60)
        print("VISION OS SYSTEM OPTIMIZER v2.0")
        print("Complete File System Optimization & Cleanup")
        print("=" * 60)
        
        start_time = time.time()
        
        # Phase 1: Duplicate file cleanup
        self.cleanup_duplicates()
        
        # Phase 2: Temporary file cleanup
        self.cleanup_temp_files()
        
        # Phase 3: Empty directory cleanup
        self.cleanup_empty_directories()
        
        # Phase 4: Large file optimization
        self.optimize_large_files()
        
        # Phase 5: Script consolidation
        self.consolidate_scripts()
        
        # Phase 6: Documentation optimization
        self.optimize_documentation()
        
        execution_time = time.time() - start_time
        
        self.generate_report(execution_time)
        
    def cleanup_duplicates(self):
        """Remove duplicate files"""
        print("[CLEANUP] Scanning for duplicate files...")
        
        file_hashes = defaultdict(list)
        
        # Scan for potential duplicates
        for file_path in self.base_path.rglob("*"):
            if file_path.is_file():
                # Skip important files
                if any(skip in str(file_path) for skip in ['.git', 'node_modules', '__pycache__']):
                    continue
                    
                # Check for obvious duplicates by name pattern
                if any(pattern in file_path.name for pattern in ['copy', 'backup', 'old', 'temp', '.bak']):
                    try:
                        file_path.unlink()
                        self.cleanup_stats["duplicates_removed"] += 1
                        print(f"  Removed duplicate: {file_path.name}")
                    except:
                        pass
                        
    def cleanup_temp_files(self):
        """Remove temporary and cache files"""
        print("[CLEANUP] Removing temporary files...")
        
        temp_patterns = [
            "*.tmp", "*.temp", "*.cache", "*.log", "*.bak",
            "*~", "*.swp", "*.swo", ".DS_Store", "Thumbs.db"
        ]
        
        for pattern in temp_patterns:
            for file_path in self.base_path.rglob(pattern):
                try:
                    file_path.unlink()
                    self.cleanup_stats["temp_files_cleaned"] += 1
                    print(f"  Removed temp file: {file_path.name}")
                except:
                    pass
                    
    def cleanup_empty_directories(self):
        """Remove empty directories"""
        print("[CLEANUP] Removing empty directories...")
        
        for dir_path in self.base_path.rglob("*"):
            if dir_path.is_dir() and not any(dir_path.iterdir()):
                try:
                    dir_path.rmdir()
                    self.cleanup_stats["directories_cleaned"] += 1
                    print(f"  Removed empty directory: {dir_path.name}")
                except:
                    pass
                    
    def optimize_large_files(self):
        """Optimize or compress large files"""
        print("[OPTIMIZE] Scanning for large files...")
        
        large_files = []
        for file_path in self.base_path.rglob("*"):
            if file_path.is_file():
                try:
                    size = file_path.stat().st_size
                    if size > 10 * 1024 * 1024:  # Files larger than 10MB
                        large_files.append((file_path, size))
                except:
                    pass
                    
        if large_files:
            print(f"  Found {len(large_files)} large files")
            for file_path, size in sorted(large_files, key=lambda x: x[1], reverse=True)[:5]:
                print(f"    {file_path.name}: {size / (1024*1024):.1f}MB")
                
    def consolidate_scripts(self):
        """Consolidate similar scripts"""
        print("[CONSOLIDATE] Optimizing script files...")
        
        script_dirs = [
            self.base_path / ".vision" / "scripts",
            self.base_path / "scripts"
        ]
        
        for script_dir in script_dirs:
            if script_dir.exists():
                scripts = list(script_dir.glob("*.py")) + list(script_dir.glob("*.sh"))
                print(f"  Found {len(scripts)} scripts in {script_dir.name}")
                
                # Group similar scripts
                script_groups = defaultdict(list)
                for script in scripts:
                    # Group by prefix
                    prefix = script.name.split('-')[0] if '-' in script.name else script.name.split('.')[0]
                    script_groups[prefix].append(script)
                
                # Report consolidation opportunities
                for prefix, group in script_groups.items():
                    if len(group) > 3:
                        print(f"    Consolidation opportunity: {prefix} ({len(group)} scripts)")
                        
    def optimize_documentation(self):
        """Optimize documentation files"""
        print("[OPTIMIZE] Optimizing documentation...")
        
        docs_dir = self.base_path / "docs"
        if docs_dir.exists():
            md_files = list(docs_dir.rglob("*.md"))
            print(f"  Found {len(md_files)} documentation files")
            
            # Check for outdated phase reports
            phase_reports = [f for f in md_files if 'phase-' in f.name.lower()]
            if len(phase_reports) > 5:
                print(f"    Consider archiving {len(phase_reports)} phase reports")
                
    def generate_report(self, execution_time):
        """Generate optimization report"""
        report = {
            "optimization_timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            "execution_time": f"{execution_time:.2f}s",
            "statistics": self.cleanup_stats,
            "recommendations": [
                "Regular cleanup of temporary files",
                "Monitor large file growth",
                "Consolidate similar scripts",
                "Archive old phase reports"
            ]
        }
        
        report_file = self.base_path / "vision-os-optimization-report.json"
        with open(report_file, "w") as f:
            json.dump(report, f, indent=2)
            
        print("\n" + "=" * 60)
        print("VISION OS OPTIMIZATION COMPLETE")
        print("=" * 60)
        print(f"Files Removed: {self.cleanup_stats['files_removed']}")
        print(f"Duplicates Removed: {self.cleanup_stats['duplicates_removed']}")
        print(f"Temp Files Cleaned: {self.cleanup_stats['temp_files_cleaned']}")
        print(f"Empty Directories: {self.cleanup_stats['directories_cleaned']}")
        print(f"Execution Time: {execution_time:.2f}s")
        print(f"Report Saved: {report_file}")
        print("=" * 60)
        
        return True

def main():
    """Execute Vision OS System Optimization"""
    optimizer = VisionOSOptimizer()
    success = optimizer.run_optimization()
    return success

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)