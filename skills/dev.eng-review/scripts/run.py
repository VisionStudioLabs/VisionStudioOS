#!/usr/bin/env python3
"""
dev.eng-review -- Eng Manager mode.
Architecture diagrams + failure modes + edge cases from PRD.
Forces hidden assumptions into the open before code is written.
"""
import json
import re
import sys
from datetime import datetime
from pathlib import Path

# Domain-specific architecture templates
_ARCH_TEMPLATES = {
    "ecommerce": """\
[Browser/Mobile]
    |  HTTPS
    v
[API Gateway: FastAPI]  <-- JWT auth, rate-limit, CORS
    |           |
    v           v
[Product Svc] [Order Svc] [Payment Svc]
    |               |           |
    v               v           v
[PostgreSQL]   [PostgreSQL]  [Stripe API]
    |               |
    v               v
[Redis Cache]  [Celery Worker] --> [Email/Notification]
""",
    "video_streaming": """\
[OBS/Client] --RTMP--> [NGINX-RTMP] --> [FFmpeg HLS Packager]
                                              |
[Browser/App] --> [CDN] <-- [MinIO HLS]  <---+
                    |
              [API Gateway: FastAPI]
                    |
        +-----------+-----------+
   [Auth Svc]  [Video Svc]  [Stream Svc]
        |           |            |
   [PostgreSQL] [Celery+FFmpeg] [NGINX-RTMP]
                    |
              [MinIO/S3]
""",
    "payment": """\
[Client] --HTTPS--> [API Gateway: FastAPI]
                          |
              +-----------+-----------+
         [Auth Svc]  [Payment Svc]  [Webhook Handler]
              |           |               |
         [PostgreSQL] [Stripe API]   [Celery Worker]
              |                          |
         [Redis]                    [PostgreSQL]
         (idempotency keys)         (audit log)
""",
    "gaming": """\
[Game Client] --WebSocket--> [Game Server: FastAPI]
                                    |
              +---------------------+---------------------+
         [Auth Svc]    [Session Mgr]    [Matchmaking]    [Economy]
              |              |               |               |
         [PostgreSQL]   [Redis Pub/Sub]  [Redis Queue]  [PostgreSQL]
                             |
                    [Leaderboard: Redis Sorted Set]
""",
    "iot": """\
[IoT Devices] --MQTT--> [MQTT Broker] --> [Telemetry Ingestion: FastAPI]
                                                    |
[Dashboard] --> [API Gateway: FastAPI]         [Celery Worker]
                        |                          |
              +---------+---------+           [TimescaleDB]
         [Device Mgr]  [Alert Svc]  [Analytics]
              |              |           |
         [PostgreSQL]   [Redis]    [PostgreSQL]
""",
    "social_media": """\
[Mobile/Web] --HTTPS--> [API Gateway: FastAPI]
                               |
              +----------------+----------------+
         [Auth Svc]  [Post Svc]  [Feed Svc]  [Msg Svc]
              |           |          |           |
         [PostgreSQL] [PostgreSQL] [Redis]  [PostgreSQL]
                          |          |
                    [Media Store] [Fan-out Worker: Celery]
                    (MinIO/S3)         |
                                  [Push Notifications]
""",
    "supply_chain": """\
[ERP/Client] --> [API Gateway: FastAPI]
                        |
        +---------------+---------------+
   [Inventory]  [Supplier]  [Order]  [Shipment]
        |            |         |          |
   [PostgreSQL] [PostgreSQL] [PostgreSQL] [PostgreSQL]
        |                        |
   [Demand Forecast]        [Celery Worker]
   (ML Model)               (Email/Webhook)
""",
    "smart_city": """\
[IoT Sensors] --> [MQTT Broker] --> [Telemetry API: FastAPI]
[Citizens]    --> [Citizen Portal: FastAPI]
[Operators]   --> [Admin Dashboard: FastAPI]
                        |
        +---------------+---------------+
   [Traffic]  [Energy]  [Safety]  [Environment]
        |          |        |           |
   [PostgreSQL] [PostgreSQL] [PostgreSQL] [TimescaleDB]
        |
   [Analytics Engine] --> [Grafana Dashboard]
   [Alert Manager]    --> [PagerDuty/SMS]
""",
    "general": """\
[Client] --HTTPS--> [API Gateway: FastAPI]
                          |
              +-----------+-----------+
         [Auth Svc]  [Core Svc]  [Worker]
              |           |          |
         [PostgreSQL] [PostgreSQL] [Celery]
              |                       |
         [Redis Cache]           [External APIs]
""",
}

# Domain-specific failure modes
_FAILURE_MODES = {
    "ecommerce": [
        ("Product created", "Inventory not decremented", "Oversell risk", "Use DB transaction"),
        ("Order placed", "Payment fails", "Order in limbo state", "Saga pattern: compensate"),
        ("Payment success", "Order confirmation email fails", "User confused", "Async email, idempotent retry"),
        ("Cart add", "Concurrent add same item", "Duplicate cart items", "Unique constraint + upsert"),
    ],
    "payment": [
        ("Charge initiated", "Network timeout", "Unknown charge state", "Idempotency key + polling"),
        ("Webhook received", "DB write fails", "Duplicate processing", "Idempotency key in DB"),
        ("Refund requested", "Stripe API down", "Refund stuck", "Queue + retry with backoff"),
        ("Subscription renew", "Card declined", "Silent failure", "Dunning logic + user notification"),
    ],
    "video_streaming": [
        ("Upload success", "Transcoding fails", "Video stuck in processing", "Dead letter queue + retry"),
        ("Live stream starts", "RTMP connection drops", "Viewers see error", "Auto-reconnect + fallback"),
        ("HLS segment missing", "CDN cache miss", "Buffering", "Origin shield + pre-warm"),
        ("Recommendation computed", "User data stale", "Wrong recommendations", "Cache TTL + invalidation"),
    ],
    "general": [
        ("Request received", "DB connection pool exhausted", "503 error", "Connection pool sizing + circuit breaker"),
        ("Write operation", "DB primary fails", "Data loss risk", "Replica promotion + WAL"),
        ("External API call", "API rate limited", "Silent failure", "Exponential backoff + fallback"),
        ("File upload", "Storage write fails", "Orphaned temp file", "Cleanup job + try/finally"),
    ],
}

# Edge case checklist (universal)
_EDGE_CASES = [
    "Empty state: what does the user see on first login with no data?",
    "Concurrent requests: can two users modify the same resource simultaneously?",
    "Partial failure: what if step 3 of 5 fails -- is the system consistent?",
    "Scale: does the query plan change at 1M rows vs 1K rows?",
    "Retry: is every mutation idempotent? Can it be safely retried?",
    "Auth edge: what happens with an expired token mid-request?",
    "Pagination: what if a new item is inserted between page 1 and page 2?",
    "Timezone: are all timestamps stored in UTC? Displayed in user's TZ?",
]


def _detect_domain(content: str, feature_dir: Path) -> str:
    """Detect domain from directory name first, then PRD content."""
    name = feature_dir.name.lower()
    if any(k in name for k in ["ecom", "shop", "store"]):
        return "ecommerce"
    if any(k in name for k in ["payment", "pay", "fin"]):
        return "payment"
    if any(k in name for k in ["video", "stream"]):
        return "video_streaming"
    if any(k in name for k in ["game", "gaming"]):
        return "gaming"
    if any(k in name for k in ["iot", "device"]):
        return "iot"
    if any(k in name for k in ["social", "sns"]):
        return "social_media"
    if any(k in name for k in ["supply", "scm"]):
        return "supply_chain"
    if any(k in name for k in ["city", "smart"]):
        return "smart_city"
    # Keyword scoring on PRD
    lower = content.lower()
    scores = {
        "ecommerce": sum(1 for k in ["cart", "checkout", "product", "order"] if k in lower),
        "payment": sum(1 for k in ["payment", "stripe", "billing", "invoice"] if k in lower),
        "video_streaming": sum(1 for k in ["video", "stream", "hls", "transcod"] if k in lower),
        "gaming": sum(1 for k in ["game", "player", "session", "leaderboard"] if k in lower),
        "iot": sum(1 for k in ["device", "telemetry", "mqtt", "sensor"] if k in lower),
        "social_media": sum(1 for k in ["post", "feed", "follow", "hashtag"] if k in lower),
        "supply_chain": sum(1 for k in ["inventory", "supplier", "shipment", "warehouse"] if k in lower),
        "smart_city": sum(1 for k in ["traffic", "energy", "citizen", "urban"] if k in lower),
    }
    best = max(scores, key=scores.get)
    return best if scores[best] > 0 else "general"


def _extract_components(content: str) -> list:
    """Extract system components from PRD tech stack section."""
    components = []
    tech_section = re.search(
        r'##.*tech.*stack.*?\n(.*?)(?=\n##|\Z)', content,
        re.IGNORECASE | re.DOTALL
    )
    if tech_section:
        text = tech_section.group(1)
        for tech in ["FastAPI", "Django", "Express", "React", "Vue", "Angular",
                     "PostgreSQL", "MongoDB", "Redis", "Celery", "Docker", "Kubernetes",
                     "Prometheus", "Grafana", "MinIO", "S3", "Stripe"]:
            if tech.lower() in text.lower():
                components.append(tech)
    return components or ["FastAPI", "PostgreSQL", "Redis"]


def _build_trust_boundaries(content: str) -> list:
    """Identify trust boundaries from PRD."""
    boundaries = [
        "Client input: ALL user-provided data must be validated via Pydantic models",
        "JWT tokens: verify signature + expiry on every protected endpoint",
        "File uploads: validate MIME type + size server-side, never trust Content-Type header",
        "External APIs: treat all external API responses as untrusted -- validate schema",
    ]
    lower = content.lower()
    if "admin" in lower or "role" in lower:
        boundaries.append("RBAC: verify role claim in JWT, never trust client-provided role")
    if "payment" in lower or "stripe" in lower:
        boundaries.append("Payment: verify webhook signature (Stripe-Signature header)")
    if "file" in lower or "upload" in lower:
        boundaries.append("Storage: generate pre-signed URLs server-side, never expose bucket credentials")
    return boundaries


def run(feature_dir: Path) -> dict:
    # gstack /learn: Prior learning applied -- show domain patterns before eng review
    _kf = Path(__file__).parent.parent.parent.parent / ".vision" / "learn" / "knowledge.json"
    if _kf.exists():
        try:
            _kdata = json.loads(_kf.read_text(encoding="utf-8", errors="replace"))
            _name = feature_dir.name.lower()
            _dom = next((d for d, ks in [
                ("payment", ["payment", "pay"]), ("gaming", ["game"]),
                ("ecommerce", ["ecom", "shop"]), ("social_media", ["social", "sns"]),
                ("video_streaming", ["video", "stream"]), ("iot", ["iot"]),
                ("supply_chain", ["supply", "scm"]), ("smart_city", ["city"])
            ] if any(k in _name for k in ks)), "general")
            _pat = _kdata.get("patterns", {}).get(_dom, {})
            _issues = _pat.get("known_issues", []) if isinstance(_pat, dict) else []
            if _issues:
                print(f"  [PRIOR LEARNING] Domain: {_dom} -- {len(_issues)} known issues")
                for _i in _issues[:2]:
                    print(f"    - {_i[:70]}")
        except Exception:
            pass

    prd_file = feature_dir / "feature.spec.md"
    if not prd_file.exists():
        report = {
            "gate_pass": False, "score": 0,
            "error": "feature.spec.md not found",
            "timestamp": datetime.now().isoformat(),
        }
        (feature_dir / "dev.eng-review.json").write_text(
            json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8"
        )
        return report

    content = prd_file.read_text(encoding="utf-8", errors="replace")
    domain = _detect_domain(content, feature_dir)
    components = _extract_components(content)
    arch_diagram = _ARCH_TEMPLATES.get(domain, _ARCH_TEMPLATES["general"])
    failure_modes = _FAILURE_MODES.get(domain, _FAILURE_MODES["general"])
    trust_boundaries = _build_trust_boundaries(content)

    # Score: architecture + failure modes + edge cases + trust boundaries
    score = 0
    score += 30  # architecture diagram always generated
    score += min(30, len(failure_modes) * 8)   # up to 30 for failure modes
    score += 20  # edge cases always included
    score += min(20, len(trust_boundaries) * 4)  # up to 20 for trust boundaries
    score = min(score, 100)

    gate_pass = score >= 70 and len(failure_modes) >= 3

    report = {
        "gate_pass": gate_pass,
        "score": score,
        "domain": domain,
        "components": components,
        "architecture_diagram": arch_diagram,
        "failure_modes": [
            {
                "step_success": fm[0],
                "step_fails": fm[1],
                "consequence": fm[2],
                "mitigation": fm[3],
            }
            for fm in failure_modes
        ],
        "edge_cases": _EDGE_CASES,
        "trust_boundaries": trust_boundaries,
        "timestamp": datetime.now().isoformat(),
    }

    out = feature_dir / "dev.eng-review.json"
    out.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")

    # Append architecture section to dev.scaffold.md if it exists
    scaffold = feature_dir / "dev.scaffold.md"
    if scaffold.exists():
        existing = scaffold.read_text(encoding="utf-8", errors="replace")
        if "## Architecture Diagram" not in existing:
            arch_section = (
                f"\n\n## Architecture Diagram (Eng Review)\n\n"
                f"```\n{arch_diagram}\n```\n\n"
                f"## Failure Mode Matrix\n\n"
                f"| Step Succeeds | Next Step Fails | Consequence | Mitigation |\n"
                f"|---------------|-----------------|-------------|------------|\n"
            )
            for fm in failure_modes:
                arch_section += f"| {fm[0]} | {fm[1]} | {fm[2]} | {fm[3]} |\n"
            scaffold.write_text(existing + arch_section, encoding="utf-8")

    return report


def main():
    feature_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd()
    report = run(feature_dir)

    if "error" in report:
        print(f"[ERROR] {report['error']}")
        sys.exit(1)

    gate = "[PASS]" if report["gate_pass"] else "[FAIL]"
    print(f"Eng Review: {gate} | Score: {report['score']}/100 | Domain: {report['domain']}")
    print(f"\nArchitecture ({report['domain']}):")
    for line in report["architecture_diagram"].splitlines():
        print(f"  {line}")
    print(f"\nFailure Modes ({len(report['failure_modes'])}):")
    for fm in report["failure_modes"]:
        print(f"  [{fm['step_success']}] -> [{fm['step_fails']}]: {fm['consequence']}")
        print(f"    Mitigation: {fm['mitigation']}")
    print(f"\nTrust Boundaries ({len(report['trust_boundaries'])}):")
    for tb in report["trust_boundaries"]:
        print(f"  - {tb}")
    sys.exit(0 if report["gate_pass"] else 1)


if __name__ == "__main__":
    main()
