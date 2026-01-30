#!/usr/bin/env python3
"""
Snapshot Manager - Auto-snapshot and rollback system
"""

import json
import shutil
import sys
from datetime import datetime
from pathlib import Path

class SnapshotManager:
    def __init__(self, feature_dir):
        self.feature_dir = Path(feature_dir)
        self.snapshots_dir = Path(".vision/snapshots")
        self.snapshots_dir.mkdir(parents=True, exist_ok=True)
    
    def create_snapshot(self, run_id=None):
        """Create snapshot before pipeline execution"""
        if not run_id:
            run_id = datetime.now().strftime("%Y%m%d-%H%M%S")
        
        snapshot_dir = self.snapshots_dir / run_id
        snapshot_dir.mkdir(exist_ok=True)
        
        # Copy feature directory
        feature_snapshot = snapshot_dir / "feature"
        if self.feature_dir.exists():
            shutil.copytree(self.feature_dir, feature_snapshot, dirs_exist_ok=True)
        
        # Save metadata
        metadata = {
            "run_id": run_id,
            "timestamp": datetime.now().isoformat(),
            "feature_dir": str(self.feature_dir),
            "files_count": len(list(feature_snapshot.rglob("*"))) if feature_snapshot.exists() else 0
        }
        
        (snapshot_dir / "metadata.json").write_text(json.dumps(metadata, indent=2))
        
        print(f"Snapshot created: {run_id}")
        return run_id
    
    def rollback(self, run_id):
        """Rollback to snapshot"""
        snapshot_dir = self.snapshots_dir / run_id
        
        if not snapshot_dir.exists():
            print(f"Snapshot not found: {run_id}")
            return False
        
        feature_snapshot = snapshot_dir / "feature"
        
        if not feature_snapshot.exists():
            print(f"Feature snapshot not found in: {run_id}")
            return False
        
        # Backup current state
        backup_dir = self.feature_dir.parent / f"{self.feature_dir.name}.backup"
        if self.feature_dir.exists():
            if backup_dir.exists():
                shutil.rmtree(backup_dir)
            shutil.move(str(self.feature_dir), str(backup_dir))
        
        # Restore snapshot
        shutil.copytree(feature_snapshot, self.feature_dir)
        
        print(f"Rolled back to: {run_id}")
        print(f"Current state backed up to: {backup_dir}")
        return True
    
    def list_snapshots(self):
        """List all snapshots"""
        snapshots = []
        for snapshot_dir in sorted(self.snapshots_dir.iterdir(), reverse=True):
            if snapshot_dir.is_dir():
                metadata_file = snapshot_dir / "metadata.json"
                if metadata_file.exists():
                    metadata = json.loads(metadata_file.read_text())
                    snapshots.append(metadata)
        return snapshots
    
    def cleanup_old(self, keep_last=10):
        """Keep only last N snapshots"""
        snapshots = sorted(self.snapshots_dir.iterdir(), key=lambda x: x.name, reverse=True)
        
        for snapshot_dir in snapshots[keep_last:]:
            if snapshot_dir.is_dir():
                shutil.rmtree(snapshot_dir)
                print(f"Removed old snapshot: {snapshot_dir.name}")

def main():
    if len(sys.argv) < 2:
        print("Usage:")
        print("  python snapshot-manager.py create <feature-dir>")
        print("  python snapshot-manager.py rollback <feature-dir> <run-id>")
        print("  python snapshot-manager.py list <feature-dir>")
        sys.exit(1)
    
    command = sys.argv[1]
    
    if command == "create":
        feature_dir = sys.argv[2] if len(sys.argv) > 2 else "."
        manager = SnapshotManager(feature_dir)
        manager.create_snapshot()
    
    elif command == "rollback":
        if len(sys.argv) < 4:
            print("Usage: python snapshot-manager.py rollback <feature-dir> <run-id>")
            sys.exit(1)
        feature_dir = sys.argv[2]
        run_id = sys.argv[3]
        manager = SnapshotManager(feature_dir)
        manager.rollback(run_id)
    
    elif command == "list":
        feature_dir = sys.argv[2] if len(sys.argv) > 2 else "."
        manager = SnapshotManager(feature_dir)
        snapshots = manager.list_snapshots()
        
        if not snapshots:
            print("No snapshots found")
        else:
            print(f"\nAvailable snapshots ({len(snapshots)}):\n")
            for snap in snapshots:
                print(f"  {snap['run_id']} - {snap['timestamp']}")
    
    else:
        print(f"Unknown command: {command}")
        sys.exit(1)

if __name__ == "__main__":
    main()
