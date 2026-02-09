#!/usr/bin/env python3
"""
Vision OS Dynamic Design System
Service intent-based design token generation
"""

import json
from typing import Dict, List, Any
from dataclasses import dataclass, asdict
from enum import Enum
from datetime import datetime

class ServiceIntent(Enum):
    PRODUCTIVITY = "productivity"
    CREATIVITY = "creativity"
    ANALYTICS = "analytics"
    ECOMMERCE = "ecommerce"

class PlatformType(Enum):
    WEB = "web"
    MOBILE = "mobile"
    DESKTOP = "desktop"

@dataclass
class ColorToken:
    name: str
    hex: str
    usage: str

@dataclass
class TypographyToken:
    name: str
    font_size: str
    font_weight: int
    usage: str

class DynamicDesignSystem:
    def __init__(self, service_intent: ServiceIntent, platform: PlatformType):
        self.service_intent = service_intent
        self.platform = platform
        self.tokens = {'colors': [], 'typography': []}
    
    def generate_color_palette(self) -> List[ColorToken]:
        base_colors = self._get_intent_base_colors()
        palette = []
        
        for color_name, hex_color in base_colors.items():
            token = ColorToken(
                name=color_name,
                hex=hex_color,
                usage=f"{color_name} color for {self.service_intent.value}"
            )
            palette.append(token)
        
        return palette
    
    def generate_typography_scale(self) -> List[TypographyToken]:
        typography_tokens = []
        sizes = ['sm', 'base', 'lg', 'xl']
        
        for size_name in sizes:
            token = TypographyToken(
                name=f"text-{size_name}",
                font_size=self._get_font_size(size_name),
                font_weight=400,
                usage=f"{size_name} text size"
            )
            typography_tokens.append(token)
        
        return typography_tokens
    
    def generate_design_system(self) -> Dict[str, Any]:
        self.tokens['colors'] = self.generate_color_palette()
        self.tokens['typography'] = self.generate_typography_scale()
        
        return {
            'metadata': {
                'generated_at': datetime.utcnow().isoformat(),
                'service_intent': self.service_intent.value,
                'platform': self.platform.value
            },
            'tokens': {
                'colors': [asdict(token) for token in self.tokens['colors']],
                'typography': [asdict(token) for token in self.tokens['typography']]
            }
        }
    
    def _get_intent_base_colors(self) -> Dict[str, str]:
        color_schemes = {
            ServiceIntent.PRODUCTIVITY: {
                'primary': '#3B82F6',
                'secondary': '#10B981'
            },
            ServiceIntent.CREATIVITY: {
                'primary': '#8B5CF6',
                'secondary': '#EC4899'
            },
            ServiceIntent.ANALYTICS: {
                'primary': '#1F2937',
                'secondary': '#3B82F6'
            },
            ServiceIntent.ECOMMERCE: {
                'primary': '#DC2626',
                'secondary': '#059669'
            }
        }
        return color_schemes.get(self.service_intent, color_schemes[ServiceIntent.PRODUCTIVITY])
    
    def _get_font_size(self, size_name: str) -> str:
        sizes = {
            'sm': '0.875rem',
            'base': '1rem',
            'lg': '1.125rem',
            'xl': '1.25rem'
        }
        return sizes.get(size_name, '1rem')

if __name__ == "__main__":
    design_system = DynamicDesignSystem(
        service_intent=ServiceIntent.PRODUCTIVITY,
        platform=PlatformType.WEB
    )
    
    tokens = design_system.generate_design_system()
    
    with open('design-system.json', 'w') as f:
        json.dump(tokens, f, indent=2)
    
    print("Dynamic design system generated successfully!")