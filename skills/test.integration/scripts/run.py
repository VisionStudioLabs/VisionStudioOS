#!/usr/bin/env python3
"""Integration Test Execution Skill"""
import sys
import subprocess
from pathlib import Path

def main():
    feature_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd()

    # Gap VI: code/deployment/ 우선 탐색, fallback으로 feature_dir 루트
    compose_candidates = [
        feature_dir / 'code' / 'deployment' / 'docker-compose.yml',
        feature_dir / 'deploy' / 'docker-compose.yml',
        feature_dir / 'docker-compose.yml',
    ]
    compose_file = next((p for p in compose_candidates if p.exists()), None)

    if compose_file is None:
        print(f"No docker-compose.yml found (searched: code/deployment/, deploy/, root)")
        return 0

    compose_dir = str(compose_file.parent)

    # Start services
    subprocess.run(["docker-compose", "up", "-d"], cwd=compose_dir, check=False)

    # Wait and test
    import time
    time.sleep(3)

    # Run integration tests if exist
    test_file = feature_dir / f"test_{feature_dir.name.split('-')[-1]}.py"
    if test_file.exists():
        result = subprocess.run(
            [sys.executable, str(test_file)],
            cwd=str(feature_dir),
            capture_output=True,
            text=True
        )
        print(result.stdout)

    # Cleanup
    subprocess.run(["docker-compose", "down"], cwd=compose_dir, check=False)

    return 0

if __name__ == "__main__":
    sys.exit(main())
