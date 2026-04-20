#!/usr/bin/env python3
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from scripts.run import _extract_snapshot, _extract_endpoints
from pathlib import Path
import tempfile, json

def test_extract_snapshot():
    html = "<html><head><title>Test</title></head><body><h1>Hello</h1><a href='/about'>About</a></body></html>"
    snap = _extract_snapshot(html, "/")
    assert snap["title"] == "Test"
    assert "Hello" in snap["headings"]
    assert any(l["href"] == "/about" for l in snap["links"])
    print("[OK] _extract_snapshot")

def test_extract_endpoints_empty():
    with tempfile.TemporaryDirectory() as d:
        eps = _extract_endpoints(Path(d))
    assert "/" in eps
    assert "/health" in eps
    print("[OK] _extract_endpoints empty dir")

if __name__ == "__main__":
    test_extract_snapshot()
    test_extract_endpoints_empty()
    print("All tests passed.")
