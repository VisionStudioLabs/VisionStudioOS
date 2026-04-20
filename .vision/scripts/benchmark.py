#!/usr/bin/env python3
"""
World-Class Benchmarking Engine — delegates to design-loop.py
The full implementation lives in design-loop.WorldClassBenchmarkEngine.
This module re-exports it for backward compatibility.
"""

from pathlib import Path
import sys
import importlib.util

# Add scripts dir to path so design-loop can be imported
_scripts_dir = Path(__file__).parent
if str(_scripts_dir) not in sys.path:
    sys.path.insert(0, str(_scripts_dir))

# design-loop uses hyphens — always import via importlib
_spec = importlib.util.spec_from_file_location(
    "design_loop", _scripts_dir / "design-loop.py"
)
_mod = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_mod)
WorldClassBenchmarkEngine = _mod.WorldClassBenchmarkEngine  # noqa: F401


def main():
    """Run benchmark report for a given service intent."""
    import json
    engine = WorldClassBenchmarkEngine()
    intents = [
        "healthcare platform",
        "financial trading dashboard",
        "ecommerce store",
        "saas collaboration tool",
        "real-time monitoring dashboard",
    ]
    print("=" * 60)
    print("World-Class Benchmarking Engine")
    print("=" * 60)
    for intent in intents:
        selected = engine.auto_select_benchmarks(intent)
        print(f"\n{intent}: {list(selected.keys())[:3]}")
    print("\nDone.")


if __name__ == "__main__":
    main()
