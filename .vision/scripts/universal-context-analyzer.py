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
        """Detect domain from PRD content"""
        content_lower = content.lower()
        
        # AI/ML Domain
        ml_keywords = ["machine learning", "ml", "ai", "model", "training", "inference", 
                      "data pipeline", "mlops", "experiment", "feature store"]
        if any(keyword in content_lower for keyword in ml_keywords):
            return "ai_ml"
            
        # E-commerce Domain
        ecom_keywords = ["product", "cart", "payment", "order", "inventory", "checkout"]
        if any(keyword in content_lower for keyword in ecom_keywords):
            return "ecommerce"
            
        # Financial Domain
        fin_keywords = ["trading", "portfolio", "risk", "compliance", "market data", "order book"]
        if any(keyword in content_lower for keyword in fin_keywords):
            return "fintech"
            
        # Healthcare Domain
        health_keywords = ["patient", "medical", "hipaa", "ehr", "appointment", "prescription"]
        if any(keyword in content_lower for keyword in health_keywords):
            return "healthcare"
            
        # IoT Domain
        iot_keywords = ["device", "sensor", "mqtt", "edge", "telemetry", "monitoring"]
        if any(keyword in content_lower for keyword in iot_keywords):
            return "iot"
            
        return "generic"
    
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
        """Extract required components based on domain"""
        components = []
        
        if domain == "ai_ml":
            components = [
                {"name": "data_pipeline", "type": "streaming", "tech": ["kafka", "spark"]},
                {"name": "model_training", "type": "ml", "tech": ["mlflow", "kubeflow"]},
                {"name": "model_serving", "type": "api", "tech": ["tensorflow-serving", "seldon"]},
                {"name": "monitoring", "type": "observability", "tech": ["prometheus", "grafana"]},
                {"name": "feature_store", "type": "storage", "tech": ["feast", "redis"]}
            ]
        elif domain == "ecommerce":
            components = [
                {"name": "product_catalog", "type": "api", "tech": ["fastapi", "postgresql"]},
                {"name": "cart_service", "type": "api", "tech": ["redis", "fastapi"]},
                {"name": "payment_gateway", "type": "integration", "tech": ["stripe", "paypal"]},
                {"name": "order_management", "type": "workflow", "tech": ["celery", "rabbitmq"]},
                {"name": "user_service", "type": "auth", "tech": ["jwt", "oauth2"]}
            ]
        elif domain == "fintech":
            components = [
                {"name": "market_data", "type": "streaming", "tech": ["kafka", "timescaledb"]},
                {"name": "trading_engine", "type": "realtime", "tech": ["redis", "websocket"]},
                {"name": "risk_engine", "type": "calculation", "tech": ["python", "numpy"]},
                {"name": "compliance", "type": "audit", "tech": ["postgresql", "logging"]},
                {"name": "portfolio", "type": "analytics", "tech": ["pandas", "plotly"]}
            ]
        else:
            components = [
                {"name": "api_service", "type": "api", "tech": ["fastapi", "postgresql"]},
                {"name": "web_frontend", "type": "ui", "tech": ["react", "typescript"]},
                {"name": "database", "type": "storage", "tech": ["postgresql"]},
                {"name": "auth_service", "type": "auth", "tech": ["jwt"]}
            ]
            
        return components
    
    def _recommend_tech_stack(self, domain: str, complexity: str, components: List[Dict]) -> Dict[str, List[str]]:
        """Recommend technology stack based on context"""
        base_stack = {
            "backend": ["python", "fastapi"],
            "frontend": ["react", "typescript"],
            "database": ["postgresql"],
            "cache": ["redis"],
            "deployment": ["docker", "kubernetes"]
        }
        
        # Domain-specific additions
        if domain == "ai_ml":
            base_stack.update({
                "ml_frameworks": ["tensorflow", "pytorch", "scikit-learn"],
                "data_processing": ["apache-spark", "kafka"],
                "ml_ops": ["mlflow", "kubeflow", "seldon"],
                "monitoring": ["prometheus", "grafana", "elasticsearch"]
            })
        elif domain == "fintech":
            base_stack.update({
                "time_series": ["timescaledb", "influxdb"],
                "messaging": ["kafka", "rabbitmq"],
                "analytics": ["pandas", "numpy", "plotly"],
                "compliance": ["audit-logging", "encryption"]
            })
        elif domain == "iot":
            base_stack.update({
                "protocols": ["mqtt", "coap", "http"],
                "edge": ["edge-computing", "lightweight-containers"],
                "telemetry": ["influxdb", "grafana"],
                "device_management": ["device-registry", "ota-updates"]
            })
            
        # Complexity-based scaling
        if complexity == "high":
            base_stack["orchestration"] = ["kubernetes", "helm", "istio"]
            base_stack["monitoring"] = ["prometheus", "grafana", "jaeger"]
            base_stack["scaling"] = ["horizontal-pod-autoscaler", "cluster-autoscaler"]
            
        return base_stack
    
    def _design_architecture(self, domain: str, components: List[Dict]) -> Dict[str, Any]:
        """Design system architecture"""
        if domain == "ai_ml":
            return {
                "pattern": "event-driven-microservices",
                "data_flow": "streaming",
                "scaling": "horizontal",
                "consistency": "eventual"
            }
        elif domain == "fintech":
            return {
                "pattern": "cqrs-event-sourcing",
                "data_flow": "real-time",
                "scaling": "vertical-then-horizontal",
                "consistency": "strong"
            }
        else:
            return {
                "pattern": "layered-architecture",
                "data_flow": "request-response",
                "scaling": "horizontal",
                "consistency": "strong"
            }
    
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
        """Load domain-specific patterns"""
        return {
            "ai_ml": {
                "required_components": ["data_pipeline", "model_training", "model_serving"],
                "optional_components": ["feature_store", "experiment_tracking", "monitoring"]
            },
            "ecommerce": {
                "required_components": ["product_catalog", "cart", "payment", "order"],
                "optional_components": ["recommendation", "analytics", "inventory"]
            }
        }

def main():
    import sys
    feature_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(".")
    analyzer = UniversalContextAnalyzer(feature_dir)
    context = analyzer.analyze_context()
    
    # Save context for other skills to use
    context_file = feature_dir / "context.analysis.json"
    context_file.write_text(json.dumps(context, indent=2))
    
    print(f"Context Analysis Complete:")
    print(f"  Domain: {context['domain']}")
    print(f"  Complexity: {context['complexity']}")
    print(f"  Components: {len(context['components'])}")
    print(f"  Tech Stack: {len(context.get('tech_stack', {}))} categories")
    
    return 0

if __name__ == "__main__":
    sys.exit(main())