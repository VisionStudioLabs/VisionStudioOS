#!/usr/bin/env python3
import sys, tempfile, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from scripts.run import _detect_platform, _load_deploy_config

def test_detect_platform_docker():
    with tempfile.TemporaryDirectory() as d:
        p = Path(d)
        (p / "code" / "deployment").mkdir(parents=True)
        (p / "code" / "deployment" / "docker-compose.yml").write_text("services:", encoding="utf-8")
        platform = _detect_platform(p)
    assert platform == "docker-compose", f"Expected docker-compose, got {platform}"
    print("[OK] detect docker-compose")

def test_load_deploy_config_defaults():
    with tempfile.TemporaryDirectory() as d:
        cfg = _load_deploy_config(Path(d))
    assert "platform" in cfg
    assert "health_url" in cfg
    print("[OK] load_deploy_config defaults")

if __name__ == "__main__":
    test_detect_platform_docker()
    test_load_deploy_config_defaults()
    print("All tests passed.")
