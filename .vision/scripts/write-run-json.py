cat > .vision/scripts/write-run-json.py << 'EOF'
#!/usr/bin/env python3
import argparse, json, os
from datetime import datetime, timezone

def utc_now_iso():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--out", required=True)
    p.add_argument("--run_id", required=True)
    p.add_argument("--type", required=True)         # skill | role
    p.add_argument("--id", required=True)           # skill.prd.normalize | role.planner ...
    p.add_argument("--feature_dir", required=True)  # features/...
    p.add_argument("--started_at", required=True)
    p.add_argument("--ended_at", required=True)
    p.add_argument("--duration_ms", required=True)
    p.add_argument("--status", required=True)       # ok | fail
    p.add_argument("--exit_code", required=True)
    p.add_argument("--engine", default="")
    p.add_argument("--handler", default="")
    p.add_argument("--extra_json", default="{}")

    args = p.parse_args()

    try:
        extra = json.loads(args.extra_json) if args.extra_json else {}
    except Exception:
        extra = {"_extra_parse_error": True, "raw": args.extra_json}

    doc = {
        "schema": "vision.run/1.0",
        "generated_at": utc_now_iso(),
        "run_id": args.run_id,
        "type": args.type,
        "id": args.id,
        "feature_dir": args.feature_dir,
        "started_at": args.started_at,
        "ended_at": args.ended_at,
        "duration_ms": int(args.duration_ms) if str(args.duration_ms).isdigit() else args.duration_ms,
        "status": args.status,
        "exit_code": int(args.exit_code) if str(args.exit_code).isdigit() else args.exit_code,
        "engine": args.engine,
        "handler": args.handler,
        "extra": extra,
    }

    out_path = args.out
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(doc, f, ensure_ascii=False, indent=2)

if __name__ == "__main__":
    main()
EOF
chmod +x .vision/scripts/write-run-json.py
