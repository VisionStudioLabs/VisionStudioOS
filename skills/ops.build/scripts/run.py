#!/usr/bin/env python3
"""Docker Build Execution Skill"""
import sys
import subprocess
from pathlib import Path

def main():
    feature_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd()
    dockerfile = feature_dir / "Dockerfile"
    
    if not dockerfile.exists():
        print("No Dockerfile found")
        return 0
    
    image_name = f"visionos-{feature_dir.name}:latest"
    
    print(f"Building Docker image: {image_name}")
    result = subprocess.run(
        ["docker", "build", "-t", image_name, "."],
        cwd=feature_dir,
        capture_output=True,
        text=True
    )
    
    if result.returncode == 0:
        print(f"Build successful: {image_name}")
    else:
        print(f"Build failed:\n{result.stderr}")
    
    return result.returncode

if __name__ == "__main__":
    sys.exit(main())
