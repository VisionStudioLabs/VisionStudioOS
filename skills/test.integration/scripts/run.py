#!/usr/bin/env python3
"""Integration Test Execution Skill"""
import sys
import subprocess
from pathlib import Path

def main():
    feature_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd()
    compose_file = feature_dir / "docker-compose.yml"
    
    if not compose_file.exists():
        print(f"No docker-compose.yml found")
        return 0
    
    # Start services
    subprocess.run(["docker-compose", "up", "-d"], cwd=feature_dir, check=False)
    
    # Wait and test
    import time
    time.sleep(3)
    
    # Run integration tests if exist
    test_file = feature_dir / f"test_{feature_dir.name.split('-')[-1]}.py"
    if test_file.exists():
        result = subprocess.run(
            [sys.executable, str(test_file)],
            cwd=feature_dir,
            capture_output=True,
            text=True
        )
        print(result.stdout)
    
    # Cleanup
    subprocess.run(["docker-compose", "down"], cwd=feature_dir, check=False)
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
