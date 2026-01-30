#!/usr/bin/env python3
import argparse
import json
import os
from datetime import datetime, timezone

def utc_now_iso():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

def ensure_dir(path: str):
    os.makedirs(os.path.dirname(path), exist_ok=True)

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--artifact", required=True)
    p.add_argument("--type", required=True)   # skill|role
    p.add_argument("--id", required=True)
    p.add_argument("--name", default="")
    p.add_argument("--version", default="")
    p.add_argument("--engine", default="")
    p.add_argument("--handler", default="")
    p.add_argument("--feature_dir", default="")
    p.add_argument("--run_id", default="")
    p.add_argument("--parent_run_id", default="")
    p.add_argument("--status", default="ok")  # ok|fail|warn|noop
    p.add_argument("--exit_code", default="0")
    p.add_argument("--started_at", default="")
    p.add_argument("--ended_at", default="")
    p.add_argument("--children_json", default="[]")
    p.add_argument("--meta_json", default="{}")  # <-- NEW

    args = p.parse_args()

    try:
        children = json.loads(args.children_json)
        if not isinstance(children, list):
            children = []
    except Exception:
        children = []

    try:
        meta = json.loads(args.meta_json)
        if not isinstance(meta, dict):
            meta = {}
    except Exception:
        meta = {}

    doc = {
        "schema": "vision.run.v1",
        "generated_at": utc_now_iso(),
        "type": args.type,
        "id": args.id,
        "name": args.name or args.id,
        "version": args.version,
        "engine": args.engine,
        "handler": args.handler,
        "feature_dir": args.feature_dir,
        "run_id": args.run_id,
        "parent_run_id": args.parent_run_id or None,
        "status": args.status,
        "exit_code": int(args.exit_code) if str(args.exit_code).isdigit() else args.exit_code,
        "started_at": args.started_at or None,
        "ended_at": args.ended_at or None,
        "children": children,
        "meta": meta,  # <-- NEW
    }

    ensure_dir(args.artifact)
    with open(args.artifact, "w", encoding="utf-8") as f:
        json.dump(doc, f, ensure_ascii=False, indent=2)

if __name__ == "__main__":
    main()
