#!/usr/bin/env python3
import argparse
import json
import os
import getpass
import socket
from datetime import datetime, timezone

def utc_now_iso():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

def ensure_dir(path: str):
    os.makedirs(path, exist_ok=True)

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--out", required=True, help="output approval json path")
    p.add_argument("--kind", required=True, choices=["skill", "role"])
    p.add_argument("--id", required=True)
    p.add_argument("--risk", required=True)
    p.add_argument("--backend", required=True)
    p.add_argument("--allowed_backends", default="")
    p.add_argument("--note", required=True)
    p.add_argument("--feature_dir", default="")
    args = p.parse_args()

    ensure_dir(os.path.dirname(args.out))

    doc = {
        "schema": "vision.approval.v1",
        "approved_at": utc_now_iso(),
        "approved_by": getpass.getuser(),
        "host": socket.gethostname(),
        "kind": args.kind,
        "id": args.id,
        "risk": args.risk,
        "backend": args.backend,
        "allowed_backends": [x for x in args.allowed_backends.split(",") if x],
        "feature_dir": args.feature_dir or None,
        "note": args.note,
    }

    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(doc, f, ensure_ascii=False, indent=2)

    print(args.out)

if __name__ == "__main__":
    main()
