#!/usr/bin/env python3
"""
Vision OS Universal Context Analyzer
Zero-to-One Strategy: Any Domain → Perfect System

Core Philosophy:
- PRD Analysis → Domain Detection → Specialized Generation
- One System, All Domains
- Context-Aware Intelligence
"""

import re
import json
import sys
from pathlib import Path
from typing import Dict, List, Any

class UniversalContextAnalyzer:
    def __init__(self, feature_dir: Path):
        self.feature_dir = Path(feature_dir)
        self.prd_file = self.feature_dir / "feature.spec.md"
        self.domain_patterns = self._load_domain_patterns()
        
    def analyze_context(self) -> Dict[str, Any]:
        """Analyze PRD and detect domain + requirements"""
        if not self.prd_file.exists():
            return {"domain": "generic", "complexity": "low", "components": []}
            
        prd_content = self.prd_file.read_text(encoding='utf-8', errors='ignore')
        
        # Domain Detection
        domain = self._detect_domain(prd_content)
        
        # Complexity Analysis
        complexity = self._analyze_complexity(prd_content)
        
        # Component Requirements
        components = self._extract_components(prd_content, domain)
        
        # Technology Stack
        tech_stack = self._recommend_tech_stack(domain, complexity, components)
        
        return {
            "domain": domain,
            "complexity": complexity,
            "components": components,
            "tech_stack": tech_stack,
            "architecture": self._design_architecture(domain, components),
            "deployment": self._plan_deployment(complexity, components)
        }
    
    def _detect_domain(self, content: str) -> str:
        """Detect domain — aligned with pipeline.py detect_feature_type() domains."""
        content_lower = content.lower()

        # Directory name takes priority (same logic as pipeline.py)
        dir_name = self.feature_dir.name.lower()
        if 'smart-city' in dir_name or 'smart_city' in dir_name or 'city' in dir_name:
            return 'smart_city'
        if 'gaming' in dir_name or 'metaverse' in dir_name or 'game' in dir_name:
            return 'gaming'
        if 'social' in dir_name or 'sns' in dir_name:
            return 'social_media'
        if 'supply' in dir_name or 'scm' in dir_name:
            return 'supply_chain'
        if 'video' in dir_name or 'stream' in dir_name:
            return 'video_streaming'
        if 'ecom' in dir_name or 'shop' in dir_name:
            return 'ecommerce'
        if 'iot' in dir_name:
            return 'iot'
        if 'payment' in dir_name or 'fin' in dir_name:
            return 'payment'

        # Keyword scoring — mirrors pipeline.py scoring weights
        scores: Dict[str, int] = {
            'smart_city': 0, 'gaming': 0, 'social_media': 0,
            'supply_chain': 0, 'video_streaming': 0, 'ecommerce': 0,
            'iot': 0, 'payment': 0,
        }
        domain_keywords = {
            'smart_city':      (['smart city', 'traffic management', 'energy grid', 'emergency response',
                                  'citizen services', 'environmental monitoring', 'urban', 'congestion'], 3,
                                 ['traffic', 'energy', 'citizen', 'environment', 'sensor', 'zone'], 1),
            'gaming':          (['game session', 'multiplayer', 'metaverse', 'virtual economy', 'nft mint',
                                  'matchmaking', 'leaderboard', 'avatar', 'guild', 'achievement'], 3,
                                 ['gaming', 'player', 'game'], 1),
            'social_media':    (['social graph', 'content feed', 'content moderation', 'direct messaging',
                                  'social media', 'hashtag', 'follow', 'like', 'retweet'], 3,
                                 ['post', 'feed', 'notification'], 1),
            'supply_chain':    (['supply chain', 'purchase order', 'warehouse management', 'demand forecasting',
                                  'shipment tracking', 'supplier management', 'inventory management'], 3,
                                 ['inventory', 'supplier', 'logistics', 'warehouse'], 1),
            'video_streaming': (['hls streaming', 'video upload', 'live stream', 'vod', 'cdn', 'transcoding',
                                  'video platform', 'streaming platform'], 3,
                                 ['video', 'stream', 'playback'], 1),
            'ecommerce':       (['product catalog', 'shopping cart', 'checkout', 'order management',
                                  'ecommerce', 'e-commerce', 'marketplace'], 3,
                                 ['product', 'cart', 'order', 'shop'], 1),
            'iot':             (['device management', 'telemetry ingestion', 'firmware ota', 'mqtt',
                                  'iot platform', 'device registry', 'sensor management'], 3,
                                 ['device', 'telemetry', 'firmware', 'mqtt'], 1),
            'payment':         (['payment gateway', 'stripe', 'subscription billing', 'recurring billing',
                                  'fraud detection', 'pci-dss', 'fintech', 'payment platform'], 3,
                                 ['payment', 'invoice', 'refund'], 1),
        }
        for domain, (hi_kws, hi_w, lo_kws, lo_w) in domain_keywords.items():
            scores[domain] += sum(hi_w for kw in hi_kws if kw in content_lower)
            scores[domain] += sum(lo_w for kw in lo_kws if kw in content_lower)

        best = max(scores, key=scores.get)
        return best if scores[best] > 0 else 'generic'
    
    def _analyze_complexity(self, content: str) -> str:
        """Analyze system complexity"""
        complexity_indicators = {
            "high": ["real-time", "scalability", "distributed", "microservices", "enterprise"],
            "medium": ["api", "database", "authentication", "integration"],
            "low": ["crud", "simple", "basic", "minimal"]
        }
        
        content_lower = content.lower()
        scores = {}
        
        for level, keywords in complexity_indicators.items():
            scores[level] = sum(1 for keyword in keywords if keyword in content_lower)
        
        return max(scores, key=scores.get)
    
    def _extract_components(self, content: str, domain: str) -> List[Dict[str, Any]]:
        """Extract required components based on domain (aligned with pipeline.py domains)."""
        domain_components = {
            "iot": [
                {"name": "device_registry", "type": "api", "tech": ["fastapi", "postgresql"]},
                {"name": "telemetry_ingestion", "type": "streaming", "tech": ["redis", "mqtt"]},
                {"name": "alert_engine", "type": "rules", "tech": ["fastapi", "redis"]},
                {"name": "analytics", "type": "observability", "tech": ["prometheus", "grafana"]},
            ],
            "ecommerce": [
                {"name": "product_catalog", "type": "api", "tech": ["fastapi", "postgresql"]},
                {"name": "cart_service", "type": "api", "tech": ["redis", "fastapi"]},
                {"name": "order_management", "type": "workflow", "tech": ["celery", "postgresql"]},
                {"name": "user_service", "type": "auth", "tech": ["jwt", "oauth2"]},
            ],
            "payment": [
                {"name": "payment_gateway", "type": "integration", "tech": ["stripe", "fastapi"]},
                {"name": "subscription_billing", "type": "workflow", "tech": ["celery", "postgresql"]},
                {"name": "fraud_detection", "type": "ml", "tech": ["python", "redis"]},
                {"name": "compliance", "type": "audit", "tech": ["postgresql", "logging"]},
            ],
            "gaming": [
                {"name": "game_session", "type": "realtime", "tech": ["fastapi", "redis"]},
                {"name": "matchmaking", "type": "queue", "tech": ["redis", "celery"]},
                {"name": "virtual_economy", "type": "api", "tech": ["fastapi", "postgresql"]},
                {"name": "leaderboard", "type": "cache", "tech": ["redis"]},
            ],
            "social_media": [
                {"name": "post_service", "type": "api", "tech": ["fastapi", "postgresql"]},
                {"name": "feed_engine", "type": "streaming", "tech": ["redis", "celery"]},
                {"name": "messaging", "type": "realtime", "tech": ["websocket", "redis"]},
                {"name": "notification", "type": "push", "tech": ["celery", "redis"]},
            ],
            "supply_chain": [
                {"name": "inventory", "type": "api", "tech": ["fastapi", "postgresql"]},
                {"name": "supplier_management", "type": "api", "tech": ["fastapi", "postgresql"]},
                {"name": "shipment_tracking", "type": "workflow", "tech": ["celery", "postgresql"]},
                {"name": "demand_forecasting", "type": "ml", "tech": ["python", "pandas"]},
            ],
            "video_streaming": [
                {"name": "video_upload", "type": "storage", "tech": ["minio", "fastapi"]},
                {"name": "hls_streaming", "type": "cdn", "tech": ["nginx", "ffmpeg"]},
                {"name": "recommendation", "type": "ml", "tech": ["python", "redis"]},
                {"name": "analytics", "type": "observability", "tech": ["prometheus", "grafana"]},
            ],
            "smart_city": [
                {"name": "traffic_management", "type": "api", "tech": ["fastapi", "postgresql"]},
                {"name": "energy_grid", "type": "iot", "tech": ["mqtt", "timescaledb"]},
                {"name": "citizen_services", "type": "api", "tech": ["fastapi", "postgresql"]},
                {"name": "city_analytics", "type": "observability", "tech": ["prometheus", "grafana"]},
            ],
        }
        return domain_components.get(domain, [
            {"name": "api_service", "type": "api", "tech": ["fastapi", "postgresql"]},
            {"name": "web_frontend", "type": "ui", "tech": ["react", "typescript"]},
            {"name": "database", "type": "storage", "tech": ["postgresql"]},
            {"name": "auth_service", "type": "auth", "tech": ["jwt"]},
        ])
    
    def _recommend_tech_stack(self, domain: str, complexity: str, components: List[Dict]) -> Dict[str, List[str]]:
        """Recommend technology stack based on context (aligned with pipeline.py defaults)."""
        base_stack = {
            "backend": ["python", "fastapi"],
            "frontend": ["react", "typescript"],
            "database": ["postgresql"],
            "cache": ["redis"],
            "deployment": ["docker", "docker-compose"],
            "monitoring": ["prometheus", "grafana"],
        }
        domain_extras = {
            "iot":            {"protocols": ["mqtt", "http"], "telemetry": ["timescaledb"]},
            "gaming":         {"realtime": ["websocket", "redis"], "queue": ["celery"]},
            "video_streaming":{"media": ["ffmpeg", "minio"], "cdn": ["nginx"]},
            "payment":        {"compliance": ["audit-logging", "encryption"], "gateway": ["stripe"]},
            "supply_chain":   {"analytics": ["pandas", "numpy"], "queue": ["celery"]},
            "social_media":   {"realtime": ["websocket", "redis"], "queue": ["celery"]},
            "smart_city":     {"iot": ["mqtt", "timescaledb"], "analytics": ["pandas"]},
        }
        if domain in domain_extras:
            base_stack.update(domain_extras[domain])
        if complexity == "high":
            base_stack["orchestration"] = ["kubernetes", "helm"]
        return base_stack
    
    def _design_architecture(self, domain: str, components: List[Dict]) -> Dict[str, Any]:
        """Design system architecture (aligned with pipeline.py domains)."""
        realtime_domains = {"gaming", "social_media", "video_streaming", "iot", "smart_city"}
        strong_consistency = {"payment", "supply_chain", "ecommerce"}
        if domain in realtime_domains:
            return {"pattern": "event-driven", "data_flow": "streaming",
                    "scaling": "horizontal", "consistency": "eventual"}
        if domain in strong_consistency:
            return {"pattern": "layered-architecture", "data_flow": "request-response",
                    "scaling": "horizontal", "consistency": "strong"}
        return {"pattern": "layered-architecture", "data_flow": "request-response",
                "scaling": "horizontal", "consistency": "strong"}
    
    def _plan_deployment(self, complexity: str, components: List[Dict]) -> Dict[str, Any]:
        """Plan deployment strategy"""
        if complexity == "high":
            return {
                "strategy": "blue-green",
                "orchestration": "kubernetes",
                "monitoring": "full-observability",
                "scaling": "auto-scaling"
            }
        elif complexity == "medium":
            return {
                "strategy": "rolling-update",
                "orchestration": "docker-compose",
                "monitoring": "basic-metrics",
                "scaling": "manual"
            }
        else:
            return {
                "strategy": "simple-deployment",
                "orchestration": "docker",
                "monitoring": "health-checks",
                "scaling": "single-instance"
            }
    
    def _load_domain_patterns(self) -> Dict[str, Any]:
        """Domain patterns aligned with pipeline.py detect_feature_type() domains."""
        return {
            "ecommerce":       {"required": ["product_catalog", "cart", "order"], "optional": ["recommendation", "analytics"]},
            "payment":         {"required": ["payment_gateway", "subscription"], "optional": ["fraud_detection", "analytics"]},
            "gaming":          {"required": ["game_session", "matchmaking", "leaderboard"], "optional": ["nft", "guild"]},
            "social_media":    {"required": ["post", "feed", "messaging"], "optional": ["moderation", "analytics"]},
            "supply_chain":    {"required": ["inventory", "supplier", "shipment"], "optional": ["forecasting", "analytics"]},
            "video_streaming": {"required": ["upload", "streaming", "recommendation"], "optional": ["cdn", "analytics"]},
            "iot":             {"required": ["device_registry", "telemetry", "alerts"], "optional": ["firmware", "analytics"]},
            "smart_city":      {"required": ["traffic", "energy", "citizen_services"], "optional": ["analytics", "open_data"]},
        }

def main():
    feature_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(".")
    analyzer = UniversalContextAnalyzer(feature_dir)
    context = analyzer.analyze_context()
    
    # Save context for other skills to use
    context_file = feature_dir / "context.analysis.json"
    context_file.write_text(json.dumps(context, indent=2), encoding='utf-8')
    
    print(f"Context Analysis Complete:")
    print(f"  Domain: {context['domain']}")
    print(f"  Complexity: {context['complexity']}")
    print(f"  Components: {len(context['components'])}")
    print(f"  Tech Stack: {len(context.get('tech_stack', {}))} categories")
    
    return 0

if __name__ == "__main__":
    sys.exit(main())