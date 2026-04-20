#!/usr/bin/env python3
"""
prd.generate — Natural language description -> World-Class 16-section PRD
CEO Scope Modes: expansion | selective_expansion | hold_scope | reduction
Uses knowledge.json patterns as domain knowledge base
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).parent.parent.parent.parent
TEMPLATE = ROOT / ".vision" / "templates" / "feature.spec.md"
KNOWLEDGE = ROOT / ".vision" / "learn" / "knowledge.json"

DOMAIN_DEFAULTS = {
    "video_streaming": {
        "backend": "FastAPI (Python)", "backend_reason": "비동기 ASGI + WebSocket + 고성능, 트랜스코딩 상태 실시간 push",
        "frontend": "React + Video.js", "frontend_reason": "HLS.js ABR 통합, 커스텀 플레이어, 저지연 라이브 재생",
        "database": "PostgreSQL", "database_reason": "관계형 데이터(사용자/영상/구독) + FTS 내장 + ACID 보장",
        "cache": "Redis", "cache_reason": "추천 결과 캐싱, 실시간 시청자 카운터, WebSocket Pub/Sub",
        "queue": "Celery + Redis", "queue_reason": "FFmpeg 트랜스코딩 비동기 처리, 우선순위 큐(720p 먼저)",
        "storage": "MinIO (S3 호환)", "storage_reason": "영상 원본 + HLS 세그먼트 저장, 멀티파트 업로드",
        "compliance": ["GDPR: 사용자 데이터 삭제 요청 처리 30일 이내, 데이터 이동권 보장", "DMCA: Content ID 해시 비교 + 저작권 침해 신고 자동 처리 워크플로우"],
        "rate_limit": "업로드 10GB/일, API 1000req/분, 인증 10req/분",
        "resource": "videos",
        "entity1": "Video",
        "entity1_fields": "creator_id: UUID (FK → User)\n  title: VARCHAR(500)\n  status: ENUM(uploading,processing,ready,failed)\n  duration: INTEGER  -- seconds\n  views: BIGINT DEFAULT 0\n  storage_path: TEXT\n  thumbnail_url: TEXT\n  tags: TEXT[]",
        "entity2": "VideoStream",
        "entity2_fields": "video_id: UUID (FK → Video)\n  resolution: VARCHAR(10)  -- 4K,1080p,720p,480p,360p\n  hls_url: TEXT\n  bitrate: INTEGER  -- kbps\n  codec: VARCHAR(20)  -- h264,h265",
        "biz_metric1": "active_streams_total, transcoding_queue_depth, upload_success_rate",
        "biz_metric2": "recommendation_ctr, creator_revenue_daily, live_viewer_count",
        "comp1": "YouTube", "comp1_str": "글로벌 1위, 생태계, 무료", "comp1_weak": "크리에이터 수익 30%만, 알고리즘 불투명", "adv1": "크리에이터 70% 수익 공유 + 투명한 추천 알고리즘",
        "comp2": "Twitch", "comp2_str": "라이브 특화, 게이머 커뮤니티", "comp2_weak": "VOD 기능 약함, 고지연(6~8초)", "adv2": "VOD + 라이브 통합 + 저지연 < 3초",
        "comp3": "Vimeo", "comp3_str": "고화질 전문가용, 광고 없음", "comp3_weak": "높은 비용($65/월+), 제한된 기능", "adv3": "오픈소스 $0 라이선스 + 동등한 품질",
        "goals": [
            "영상 업로드 완료 후 5분 이내 720p 이상 스트리밍 가능 (트랜스코딩 SLA)",
            "버퍼링 발생률 < 0.1%, 스트리밍 시작 시간(TTFB) < 500ms (World-Class 시청 경험)",
            "동시 스트리밍 100만 처리, API 응답 시간 p99 < 50ms",
            "추천 CTR > 8% (협업 필터링 + 콘텐츠 기반 하이브리드)",
            "크리에이터 수익 정산 자동화 — 월 1회, 오차율 0% (Stripe 연동)",
        ],
        "problem": "중소 규모 서비스가 YouTube/Netflix 수준의 스트리밍 기술(ABR, CDN, 실시간 추천)을 구현하려면 고비용 상용 솔루션에 의존하거나 수개월의 개발 기간이 필요하다. 오픈소스 기반으로 엔터프라이즈급 품질을 5분 만에 생성할 수 있는 플랫폼이 없다.",
        "market_size": "글로벌 비디오 스트리밍 시장 $842B (2027년 예상), CAGR 21%",
        "pains": [
            "고화질 영상 업로드 후 트랜스코딩 대기 30분+ → 사용자 이탈 (업계 평균 이탈률 68%)",
            "네트워크 변화 시 버퍼링 발생 → 시청 중단율 증가 (버퍼링 1초당 이탈률 5.8% 증가)",
            "크리에이터 수익화 도구 부재 → 플랫폼 생태계 형성 불가, 콘텐츠 공급 감소",
        ],
        "personas": [
            {"name": "Content Creator (크리에이터)", "role": "영상 콘텐츠 제작자 (유튜버, 강사, 스트리머) — 월 10편 이상 업로드", "goal": "고품질 영상을 빠르게 업로드하고 구독자에게 즉시 전달, 광고/구독으로 수익 창출", "pain": "업로드 후 처리 시간 30분+, 수익 정산 불투명, 실시간 방송 품질 불안정"},
            {"name": "Viewer (시청자)", "role": "콘텐츠 소비자 (모바일 60% / PC 30% / TV 10%)", "goal": "원하는 콘텐츠를 끊김 없이 시청하고 관심 콘텐츠를 자동 추천받기", "pain": "느린 로딩 (3초 이상 시 53% 이탈), 잦은 버퍼링, 관심 없는 콘텐츠 추천"},
        ],
        "stories": [
            {"type": "Content Creator", "action": "4K 영상을 업로드하면 자동으로 5개 해상도(4K/1080p/720p/480p/360p)로 트랜스코딩되기를", "benefit": "시청자 네트워크 환경에 맞는 최적 화질로 즉시 제공할 수 있다", "ac": ["업로드 완료 후 5분 이내 720p 이상 시청 가능", "트랜스코딩 진행률 실시간 표시 (WebSocket)"]},
            {"type": "Viewer", "action": "영상 시청 중 네트워크 상태에 따라 화질이 자동으로 조정되기를", "benefit": "버퍼링 없이 끊김 없는 시청 경험을 얻을 수 있다", "ac": ["HLS/DASH 지원, 네트워크 변화 후 3초 이내 화질 전환", "버퍼링 발생률 < 0.1%, TTFB < 500ms"]},
            {"type": "Content Creator", "action": "RTMP로 라이브 방송을 시작하면 전 세계 시청자에게 3초 이내 지연으로 전달되기를", "benefit": "실시간 소통과 이벤트 방송이 가능하다", "ac": ["지연 시간 < 3초, 동시 시청자 10만명 처리", "실시간 채팅 메시지 처리 < 100ms"]},
        ],
        "reqs_p0": [
            "영상 업로드 API (최대 10GB, 청크 업로드, 재개 가능)",
            "FFmpeg 기반 자동 트랜스코딩 (5개 해상도: 4K/1080p/720p/480p/360p)",
            "HLS 스트리밍 (m3u8 + ts 세그먼트, ABR 지원)",
            "사용자 인증/인가 (JWT + OAuth2: Google/GitHub, RBAC)",
            "CDN 연동 (CloudFront 호환 구조, Origin Shield)",
        ],
        "reqs_p1": [
            "RTMP 라이브 스트리밍 수신 + HLS 변환 (NGINX-RTMP)",
            "실시간 채팅 (WebSocket, Redis Pub/Sub)",
            "협업 필터링 기반 AI 추천 엔진 + 크리에이터 수익 대시보드",
        ],
        "reqs_p2": [
            "오프라인 다운로드 (DRM 보호, Widevine)",
            "AI 썸네일 자동 생성 + 다국어 자동 번역 자막",
        ],
        "metrics": [
            ("트랜스코딩 완료 시간 (1080p 10분)", "< 5분", "< 2분"),
            ("스트리밍 시작 시간 (TTFB)", "< 2초", "< 500ms"),
            ("버퍼링 발생률", "< 1%", "< 0.1%"),
            ("동시 스트리밍 처리", "10만", "100만"),
            ("추천 CTR", "> 5%", "> 10%"),
            ("API 응답 시간 (p99)", "< 200ms", "< 50ms"),
        ],
        "architecture": "[OBS/Client] ──RTMP──→ [NGINX-RTMP] ──→ [FFmpeg HLS Packager]\n                                                    ↓\n[Browser/App] → [CDN (CloudFront)] ← [MinIO HLS Segments]\n                        ↓\n              [API Gateway (FastAPI)]\n                        ↓\n        ┌───────────────┼───────────────┐\n   [Auth Service]  [Video Service]  [Stream Service]\n        ↓               ↓                ↓\n   [PostgreSQL]  [Celery+FFmpeg]   [NGINX-RTMP]\n                        ↓                ↓\n                  [MinIO/S3]      [HLS Packager]\n                        ↓\n                  [Redis Cache]\n                        ↓\n             [Recommendation Engine]",
        "components": [
            ("Video Ingestion", "청크 업로드 수신 → MinIO 저장 → Celery 트랜스코딩 큐 등록"),
            ("Transcoding Worker", "FFmpeg 5개 해상도 HLS 세그먼트 생성 → MinIO → DB 상태 업데이트"),
            ("Live Stream Service", "RTMP 수신 → 실시간 HLS 변환 → WebSocket 채팅 연동"),
        ],
        "flows": [
            "업로드: Client → API → MinIO(원본) → Celery → FFmpeg → MinIO(HLS) → DB(ready)",
            "시청: Client → CDN → MinIO(HLS 세그먼트) → Video.js ABR 자동 화질 조정",
            "라이브: OBS → NGINX-RTMP → FFmpeg → HLS → CDN → 시청자 (< 3초 지연)",
        ],
        "risks": [
            ("트랜스코딩 서버 과부하", "High", "High", "Celery 워커 자동 스케일링 + 우선순위 큐 (P0: 720p 먼저)"),
            ("스토리지 비용 폭증", "Medium", "High", "90일 미조회 영상 Cold Storage 이동 + 중복 제거"),
            ("저작권 침해 콘텐츠", "High", "Critical", "Content ID 해시 비교 + DMCA 자동 처리 + 수동 검토 큐"),
            ("CDN 장애", "Low", "Critical", "Multi-CDN 폴백 (CloudFront + Fastly) + Origin Shield"),
        ],
        "revenue_model": "광고 수익 공유 (크리에이터 70% / 플랫폼 30%) + 프리미엄 구독 ($9.99/월, 광고 없음)",
        "roi": [("100K", "$500K", "$300K", "67%"), ("500K", "$3M", "$800K", "275%"), ("2M", "$15M", "$2M", "650%")],
        "roi_5y": "1,200", "breakeven": "Month 8",
        "competitive_advantage": "오픈소스 기반 $0 라이선스 + Vision OS 자동 생성으로 개발 비용 95% 절감\n+ 크리에이터 70% 수익 공유로 YouTube 대비 2.3배 높은 크리에이터 유치력",
        "alerts": [
            ("Error Rate", "> 1%", "Critical", "Page on-call (PagerDuty)"),
            ("Transcoding Queue", "> 100 jobs", "Warning", "Scale Celery workers"),
            ("Latency p99", "> 500ms", "Warning", "Investigate + cache review"),
            ("Live Stream Latency", "> 5초", "Critical", "NGINX-RTMP restart"),
            ("Storage Usage", "> 80%", "Warning", "Provision additional storage"),
        ],
        "extra_entities": """LiveStream {
  id: UUID (PK)
  creator_id: UUID (FK → User)
  title: VARCHAR(500)
  rtmp_key: VARCHAR(100) UNIQUE
  status: ENUM(idle,live,ended)
  viewer_count: INTEGER DEFAULT 0
  started_at: TIMESTAMP
  ended_at: TIMESTAMP
}

WatchHistory {
  id: UUID (PK)
  user_id: UUID (FK → User)
  video_id: UUID (FK → Video)
  watched_seconds: INTEGER
  completed: BOOLEAN
  watched_at: TIMESTAMP
}""",
        "extra_indexes": [
            "videos(creator_id, created_at DESC) — 크리에이터 영상 목록",
            "watch_history(user_id, watched_at DESC) — 추천 엔진 조회",
            "videos USING GIN(to_tsvector('english', title)) — 전문 검색",
        ],
        "extra_endpoints": """GET    /api/v1/videos/{id}/stream     — HLS manifest (m3u8) 반환
POST   /api/v1/streams/start          — 라이브 방송 시작 (RTMP key 발급)
POST   /api/v1/streams/{id}/end       — 라이브 방송 종료
GET    /api/v1/recommendations        — 개인화 추천 목록
POST   /api/v1/watch-history          — 시청 이력 기록
GET    /api/v1/creators/{id}/revenue  — 수익 대시보드""",
    },
    "payment": {
        "backend": "FastAPI (Python)", "backend_reason": "비동기 처리 + Stripe webhook",
        "frontend": "React + TypeScript", "frontend_reason": "타입 안전성 + 결제 UI",
        "database": "PostgreSQL", "database_reason": "ACID 트랜잭션 필수 (금융)",
        "cache": "Redis", "cache_reason": "idempotency key, 중복 결제 방지",
        "queue": "Celery + Redis", "queue_reason": "결제 이벤트 비동기 처리",
        "storage": "S3 (AWS)", "storage_reason": "영수증/인보이스 저장",
        "compliance": ["PCI-DSS Level 1 준수", "GDPR: 결제 데이터 암호화"],
        "rate_limit": "결제 API 100req/분, 일반 1000req/분",
        "resource": "payments",
        "entity1": "Payment", "entity1_fields": "amount: DECIMAL(10,2)\n  currency: VARCHAR(3)\n  status: ENUM(pending,success,failed)\n  user_id: UUID (FK)",
        "entity2": "Subscription", "entity2_fields": "plan: VARCHAR(50)\n  user_id: UUID (FK)\n  expires_at: TIMESTAMP",
        "biz_metric1": "payment_success_rate", "biz_metric2": "revenue_per_day",
        "comp1": "Stripe", "comp1_str": "개발자 경험", "comp1_weak": "2.9% 수수료", "adv1": "자체 처리로 수수료 절감",
        "comp2": "PayPal", "comp2_str": "브랜드 신뢰", "comp2_weak": "복잡한 API", "adv2": "단순한 통합 API",
        "comp3": "Square", "comp3_str": "오프라인 결제", "comp3_weak": "온라인 기능 약함", "adv3": "온라인 특화 최적화",
    },
    "default": {
        "backend": "FastAPI (Python)", "backend_reason": "고성능 비동기, 자동 API 문서화",
        "frontend": "React + TypeScript", "frontend_reason": "컴포넌트 재사용성, 타입 안전성",
        "database": "PostgreSQL", "database_reason": "안정성, ACID, 풍부한 쿼리",
        "cache": "Redis", "cache_reason": "고성능 캐싱, 세션 관리",
        "queue": "Celery + Redis", "queue_reason": "비동기 작업, 재시도 메커니즘",
        "storage": "S3 (AWS)", "storage_reason": "확장 가능한 오브젝트 스토리지",
        "compliance": ["GDPR: 개인정보 처리 방침", "SOC2: 보안 감사"],
        "rate_limit": "API 1000req/분, 인증 10req/분",
        "resource": "resources",
        "entity1": "User", "entity1_fields": "email: VARCHAR(255) UNIQUE\n  role: ENUM(user,admin)\n  is_active: BOOLEAN",
        "entity2": "Resource", "entity2_fields": "title: VARCHAR(500)\n  status: ENUM(active,inactive)\n  owner_id: UUID (FK)",
        "biz_metric1": "active_users_total", "biz_metric2": "feature_usage_rate",
        "comp1": "Competitor A", "comp1_str": "시장 점유율", "comp1_weak": "높은 비용", "adv1": "오픈소스 $0 라이선스",
        "comp2": "Competitor B", "comp2_str": "기능 다양성", "comp2_weak": "복잡한 UX", "adv2": "5분 온보딩",
        "comp3": "Competitor C", "comp3_str": "도메인 전문성", "comp3_weak": "확장성 부족", "adv3": "무한 수평 확장",
    }
}

# CEO Scope Mode definitions (gstack /plan-ceo-review)
_SCOPE_MODES = {
    "expansion": {
        "label": "SCOPE EXPANSION",
        "desc": "Dream big. Propose the ambitious version.",
        "req_prefix": "[AMBITIOUS]",
        "goal_suffix": " (10-star vision)",
    },
    "selective_expansion": {
        "label": "SELECTIVE EXPANSION",
        "desc": "Hold current scope as baseline. Surface opportunities one by one.",
        "req_prefix": "[OPTIONAL]",
        "goal_suffix": " (selective)",
    },
    "hold_scope": {
        "label": "HOLD SCOPE",
        "desc": "Maximum rigor on existing plan. No expansions.",
        "req_prefix": "[REQUIRED]",
        "goal_suffix": "",
    },
    "reduction": {
        "label": "SCOPE REDUCTION",
        "desc": "Find the minimum viable version. Cut everything else.",
        "req_prefix": "[MVP]",
        "goal_suffix": " (MVP only)",
    },
}


def apply_scope_mode(ctx: dict, mode: str) -> dict:
    """Annotate PRD context with CEO scope mode framing."""
    m = _SCOPE_MODES.get(mode, _SCOPE_MODES["hold_scope"])
    ctx["{{CEO_SCOPE_MODE}}"] = m["label"]
    ctx["{{CEO_SCOPE_DESC}}"] = m["desc"]
    # Annotate goals with scope suffix
    for i in range(1, 6):
        key = f"{{{{GOAL_{i}}}}}"
        if key in ctx:
            ctx[key] = ctx[key] + m["goal_suffix"]
    # Annotate P0 reqs with scope prefix
    for i in range(1, 6):
        key = f"{{{{REQ_P0_{i}}}}}"
        if key in ctx and not ctx[key].startswith("["):
            ctx[key] = f"{m['req_prefix']} {ctx[key]}"
    return ctx


    t = text.lower()
    if any(k in t for k in ['smart city', 'smart-city', 'traffic management', 'energy grid', 'citizen services', 'urban', 'city os']):
        return 'smart_city'
    if any(k in t for k in ['gaming', 'game session', 'multiplayer', 'metaverse', 'nft mint', 'matchmaking', 'leaderboard', 'avatar', 'guild']):
        return 'gaming'
    if any(k in t for k in ['social media', 'social graph', 'content feed', 'sns', 'hashtag', 'follow', 'retweet']):
        return 'social_media'
    if any(k in t for k in ['supply chain', 'purchase order', 'warehouse', 'shipment tracking', 'supplier management', 'inventory management', 'scm']):
        return 'supply_chain'
    if any(k in t for k in ['video', 'stream', 'hls', 'rtmp', 'transcod', 'youtube', 'netflix', 'vod']):
        return 'video_streaming'
    if any(k in t for k in ['ecommerce', 'e-commerce', 'shopping cart', 'product catalog', 'checkout', 'marketplace']):
        return 'ecommerce'
    if any(k in t for k in ['iot', 'device management', 'telemetry', 'firmware', 'mqtt', 'sensor management']):
        return 'iot'
    if any(k in t for k in ['payment', 'billing', 'subscription', 'stripe', 'pci-dss', 'fintech', 'invoice']):
        return 'payment'
    return 'default'

def load_known_issues(domain: str) -> str:
    if not KNOWLEDGE.exists():
        return ""
    try:
        data = json.loads(KNOWLEDGE.read_text(encoding="utf-8"))
        issues = data.get("patterns", {}).get(domain, {}).get("known_issues", [])
        return f" (주의: {', '.join(issues[:2])})" if issues else ""
    except Exception:
        return ""

def build_context(title: str, desc: str, domain: str) -> dict:
    d = DOMAIN_DEFAULTS.get(domain, DOMAIN_DEFAULTS["default"])
    issues_note = load_known_issues(domain)

    # domain-specific rich data (falls back to generic if key missing)
    goals = d.get("goals", ["핵심 기능 5분 이내 온보딩", "API p99 < 50ms", "99.99% 가용성", "Test Coverage 95%", "OWASP Top 10 완전 대응"])
    pains = d.get("pains", ["기존 솔루션의 성능/확장성 한계", "높은 운영 비용", "사용자 경험 저하"])
    personas = d.get("personas", [{"name": "Power User", "role": "핵심 사용자", "goal": "빠른 목표 달성", "pain": "느린 응답"}, {"name": "Admin", "role": "운영자", "goal": "자동화된 운영", "pain": "수동 작업 과다"}])
    stories = d.get("stories", [{"type": "사용자", "action": "핵심 기능 사용", "benefit": "목표 달성", "ac": ["응답 < 200ms", "에러율 < 0.1%"]}, {"type": "사용자", "action": "실시간 데이터 확인", "benefit": "즉각 의사결정", "ac": ["지연 < 1초", "정확도 99.9%"]}, {"type": "Admin", "action": "시스템 모니터링", "benefit": "장애 사전 감지", "ac": ["알림 < 30초", "False positive < 1%"]}])
    reqs_p0 = d.get("reqs_p0", ["사용자 인증/인가 (JWT + OAuth2)", "핵심 CRUD API", "데이터 유효성 검증", "Rate Limiting + CORS", "Health check"])
    reqs_p1 = d.get("reqs_p1", ["실시간 알림 (WebSocket)", "검색 및 필터링", "대시보드 및 분석"])
    reqs_p2 = d.get("reqs_p2", ["AI/ML 기반 추천", "다국어 지원 (i18n)"])
    metrics = d.get("metrics", [("API 응답 시간 (p99)", "<200ms", "<50ms"), ("에러율", "<1%", "<0.1%"), ("동시 사용자", "10,000", "1,000,000")])
    components = d.get("components", [("API Gateway", "인증/인가, Rate Limiting"), ("Core Service", "비즈니스 로직"), ("Worker", "비동기 작업")])
    flows = d.get("flows", ["Client → API → DB", "API → Cache → Response", "Queue → Worker → Done"])
    risks = d.get("risks", [("트래픽 급증", "Medium", "High", "K8s HPA"), ("데이터 손실", "Low", "Critical", "자동 백업"), ("보안 침해", "Medium", "Critical", "OWASP 대응")])
    roi = d.get("roi", [("10K", "$100K", "$60K", "67%"), ("100K", "$1M", "$300K", "233%"), ("500K", "$5M", "$800K", "525%")])
    alerts = d.get("alerts", [("Error Rate", ">1%", "Critical", "Page on-call"), ("Latency p99", ">500ms", "Warning", "Investigate"), ("Uptime", "<99.9%", "Critical", "Incident response")])

    # Build alert table rows
    alert_rows = "\n".join(f"| {a[0]} | {a[1]} | {a[2]} | {a[3]} |" for a in alerts)
    # Build risk table rows
    risk_rows = "\n".join(f"| {r[0]} | {r[1]} | {r[2]} | {r[3]} |" for r in risks)
    # Build metric table rows
    metric_rows = "\n".join(f"| {m[0]} | - | {m[1]} | {m[2]} |" for m in metrics)
    # Build ROI table rows
    roi_rows = "\n".join(f"| Year {i+1} | {r[0]} | {r[1]} | {r[2]} | {r[3]} |" for i, r in enumerate(roi))

    return {
        "{{TITLE}}": title,
        "{{PURPOSE}}": d.get("problem", desc[:200]),
        "{{GOAL_1}}": goals[0], "{{GOAL_2}}": goals[1], "{{GOAL_3}}": goals[2],
        "{{GOAL_4}}": goals[3] if len(goals) > 3 else "Test Coverage 95% 이상",
        "{{GOAL_5}}": goals[4] if len(goals) > 4 else "보안 취약점 0건",
        "{{PROBLEM}}": d.get("problem", desc[:200]),
        "{{MARKET_SIZE}}": d.get("market_size", "글로벌 시장 $100B+ (2027년 예상), CAGR 20%+"),
        "{{PAIN_1}}": pains[0], "{{PAIN_2}}": pains[1], "{{PAIN_3}}": pains[2],
        "{{COMP_1}}": d["comp1"], "{{COMP_1_STR}}": d["comp1_str"], "{{COMP_1_WEAK}}": d["comp1_weak"], "{{OUR_ADV_1}}": d["adv1"],
        "{{COMP_2}}": d["comp2"], "{{COMP_2_STR}}": d["comp2_str"], "{{COMP_2_WEAK}}": d["comp2_weak"], "{{OUR_ADV_2}}": d["adv2"],
        "{{COMP_3}}": d["comp3"], "{{COMP_3_STR}}": d["comp3_str"], "{{COMP_3_WEAK}}": d["comp3_weak"], "{{OUR_ADV_3}}": d["adv3"],
        "{{UVP}}": d.get("competitive_advantage", f"{title}: World-class quality + Zero cost + 5-minute setup").split("\n")[0],
        "{{PERSONA_1_NAME}}": personas[0]["name"], "{{PERSONA_1_ROLE}}": personas[0]["role"],
        "{{PERSONA_1_GOAL}}": personas[0]["goal"], "{{PERSONA_1_PAIN}}": personas[0]["pain"],
        "{{PERSONA_2_NAME}}": personas[1]["name"], "{{PERSONA_2_ROLE}}": personas[1]["role"],
        "{{PERSONA_2_GOAL}}": personas[1]["goal"], "{{PERSONA_2_PAIN}}": personas[1]["pain"],
        "{{USER_TYPE_1}}": stories[0]["type"], "{{ACTION_1}}": stories[0]["action"], "{{BENEFIT_1}}": stories[0]["benefit"],
        "{{AC_1_1}}": stories[0]["ac"][0], "{{AC_1_2}}": stories[0]["ac"][1],
        "{{USER_TYPE_2}}": stories[1]["type"], "{{ACTION_2}}": stories[1]["action"], "{{BENEFIT_2}}": stories[1]["benefit"],
        "{{AC_2_1}}": stories[1]["ac"][0], "{{AC_2_2}}": stories[1]["ac"][1],
        "{{USER_TYPE_3}}": stories[2]["type"], "{{ACTION_3}}": stories[2]["action"], "{{BENEFIT_3}}": stories[2]["benefit"],
        "{{AC_3_1}}": stories[2]["ac"][0], "{{AC_3_2}}": stories[2]["ac"][1],
        "{{REQ_P0_1}}": reqs_p0[0], "{{REQ_P0_2}}": reqs_p0[1], "{{REQ_P0_3}}": reqs_p0[2],
        "{{REQ_P0_4}}": reqs_p0[3], "{{REQ_P0_5}}": reqs_p0[4],
        "{{REQ_P1_1}}": reqs_p1[0], "{{REQ_P1_2}}": reqs_p1[1], "{{REQ_P1_3}}": reqs_p1[2],
        "{{REQ_P2_1}}": reqs_p2[0], "{{REQ_P2_2}}": reqs_p2[1],
        "{{METRIC_1}}": metrics[0][0], "{{TARGET_1}}": metrics[0][1], "{{WORLD_CLASS_1}}": metrics[0][2],
        "{{METRIC_2}}": metrics[1][0], "{{TARGET_2}}": metrics[1][1], "{{WORLD_CLASS_2}}": metrics[1][2],
        "{{METRIC_3}}": metrics[2][0], "{{TARGET_3}}": metrics[2][1], "{{WORLD_CLASS_3}}": metrics[2][2],
        "{{BACKEND}}": d["backend"], "{{BACKEND_REASON}}": d["backend_reason"],
        "{{FRONTEND}}": d["frontend"], "{{FRONTEND_REASON}}": d["frontend_reason"],
        "{{DATABASE}}": d["database"], "{{DATABASE_REASON}}": d["database_reason"],
        "{{CACHE}}": d["cache"], "{{CACHE_REASON}}": d["cache_reason"],
        "{{QUEUE}}": d["queue"], "{{QUEUE_REASON}}": d["queue_reason"],
        "{{STORAGE}}": d["storage"], "{{STORAGE_REASON}}": d["storage_reason"],
        "{{ENTITY_1}}": d["entity1"], "{{ENTITY_1_FIELDS}}": d["entity1_fields"],
        "{{ENTITY_2}}": d["entity2"], "{{ENTITY_2_FIELDS}}": d["entity2_fields"],
        "{{RELATION_1}}": f"{d['entity1']} 1:N {d['entity2']} — 소유 관계",
        "{{RELATION_2}}": f"User 1:N {d['entity1']} — 생성 관계",
        "{{INDEX_1}}": d.get("extra_indexes", [""])[0] if d.get("extra_indexes") else f"{d['entity1'].lower()}s(created_at DESC)",
        "{{INDEX_2}}": d.get("extra_indexes", ["", ""])[1] if d.get("extra_indexes") and len(d["extra_indexes"]) > 1 else f"{d['entity1'].lower()}s(status)",
        "{{RESOURCE}}": d["resource"],
        "{{API_DESC_1}}": f"{d['resource']} 생성",
        "{{API_DESC_2}}": f"{d['resource']} 단건 조회",
        "{{API_DESC_3}}": f"{d['resource']} 수정",
        "{{API_DESC_4}}": f"{d['resource']} 삭제",
        "{{API_DESC_5}}": f"{d['resource']} 목록 조회",
        "{{ARCHITECTURE_DIAGRAM}}": d.get("architecture", f"[Client] → [CDN] → [API Gateway ({d['backend'].split()[0]})]\n  ↓\n[{d['database']}] [{d['cache']}] [{d['storage']}]"),
        "{{COMPONENT_1}}": components[0][0], "{{COMPONENT_1_DESC}}": components[0][1],
        "{{COMPONENT_2}}": components[1][0], "{{COMPONENT_2_DESC}}": components[1][1],
        "{{COMPONENT_3}}": components[2][0], "{{COMPONENT_3_DESC}}": components[2][1],
        "{{FLOW_1}}": flows[0], "{{FLOW_2}}": flows[1], "{{FLOW_3}}": flows[2],
        "{{COMPLIANCE_1}}": d["compliance"][0], "{{COMPLIANCE_2}}": d["compliance"][1],
        "{{RATE_LIMIT}}": d["rate_limit"],
        "{{NORMAL_USERS}}": "10,000", "{{NORMAL_RT}}": "100", "{{NORMAL_RPS}}": "5,000",
        "{{PEAK_USERS}}": "100,000", "{{PEAK_RT}}": "200", "{{PEAK_RPS}}": "50,000",
        "{{STRESS_USERS}}": "1,000,000", "{{STRESS_RT}}": "500", "{{STRESS_RPS}}": "500,000",
        "{{BIZ_METRIC_1}}": d["biz_metric1"], "{{BIZ_METRIC_2}}": d["biz_metric2"],
        "{{RISK_1}}": risks[0][0], "{{PROB_1}}": risks[0][1], "{{IMPACT_1}}": risks[0][2], "{{MITIGATION_1}}": risks[0][3],
        "{{RISK_2}}": risks[1][0], "{{PROB_2}}": risks[1][1], "{{IMPACT_2}}": risks[1][2], "{{MITIGATION_2}}": risks[1][3],
        "{{RISK_3}}": risks[2][0], "{{PROB_3}}": risks[2][1], "{{IMPACT_3}}": risks[2][2], "{{MITIGATION_3}}": risks[2][3],
        "{{REVENUE_MODEL}}": d.get("revenue_model", "SaaS 구독 (Free/Pro/Enterprise)"),
        "{{Y1_USERS}}": roi[0][0], "{{Y1_REVENUE}}": roi[0][1], "{{Y1_COST}}": roi[0][2], "{{Y1_ROI}}": roi[0][3],
        "{{Y2_USERS}}": roi[1][0], "{{Y2_REVENUE}}": roi[1][1], "{{Y2_COST}}": roi[1][2], "{{Y2_ROI}}": roi[1][3],
        "{{Y3_USERS}}": roi[2][0], "{{Y3_REVENUE}}": roi[2][1], "{{Y3_COST}}": roi[2][2], "{{Y3_ROI}}": roi[2][3],
        "{{ROI_5Y}}": d.get("roi_5y", "1,200"),
        "{{BREAKEVEN}}": d.get("breakeven", "Month 8"),
        "{{COMPETITIVE_ADVANTAGE}}": d.get("competitive_advantage", f"오픈소스 기반 $0 라이선스 + Vision OS 자동 생성{issues_note}"),
    }

def generate(feature_dir: str, title: str, desc: str, scope_mode: str = "hold_scope") -> dict:
    path = Path(feature_dir)
    path.mkdir(parents=True, exist_ok=True)
    prd = path / "feature.spec.md"

    if prd.exists():
        return {"status": "SKIPPED", "reason": "feature.spec.md already exists"}
    if not TEMPLATE.exists():
        return {"status": "ERROR", "reason": f"Template not found: {TEMPLATE}"}

    domain = detect_domain(f"{title} {desc}")
    ctx = build_context(title, desc, domain)
    ctx = apply_scope_mode(ctx, scope_mode)
    content = TEMPLATE.read_text(encoding="utf-8")
    for k, v in ctx.items():
        content = content.replace(k, v)

    prd.write_text(content, encoding="utf-8")
    remaining = content.count("{{")
    return {"status": "SUCCESS", "domain": domain, "scope_mode": scope_mode, "sections": 16, "output": str(prd), "placeholders_remaining": remaining}

def main():
    # Usage: generate.py <feature_dir> <title> [desc] [--scope expansion|selective_expansion|hold_scope|reduction]
    if len(sys.argv) < 3:
        print("Usage: generate.py <feature_dir> <title> [desc] [--scope MODE]")
        sys.exit(1)
    scope_mode = "hold_scope"
    args = sys.argv[1:]
    if "--scope" in args:
        idx = args.index("--scope")
        if idx + 1 < len(args):
            scope_mode = args[idx + 1]
            args = args[:idx] + args[idx + 2:]
    feature_dir = args[0]
    title = args[1]
    desc = args[2] if len(args) > 2 else title
    result = generate(feature_dir, title, desc, scope_mode)
    print(f"PRD Generate: {result['status']}")
    if result["status"] == "SUCCESS":
        print(f"Domain: {result['domain']} | Scope: {result['scope_mode']} | Sections: {result['sections']}")
        if result["placeholders_remaining"]:
            print(f"[WARN] Placeholders remaining: {result['placeholders_remaining']} -- AI fill required")
    else:
        print(f"Reason: {result.get('reason')}")
    sys.exit(0 if result["status"] in ("SUCCESS", "SKIPPED") else 1)

if __name__ == "__main__":
    main()
