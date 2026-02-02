#!/usr/bin/env python3
"""
Design Tokens Generate Script
Generates design tokens and system guidelines from PRD context
"""

import json
import os
import re
import sys
from datetime import datetime
from pathlib import Path

class DesignTokensGenerator:
    def __init__(self, feature_dir):
        self.feature_dir = Path(feature_dir)
        self.prd_file = self.feature_dir / "feature.spec.md"
        self.tasks_file = self.feature_dir / "feature.tasks.md"
        self.tokens_file = self.feature_dir / "design.tokens.md"
        self.system_file = self.feature_dir / "design.system.json"
        
    def generate(self):
        """Main design tokens generation process"""
        if not self.prd_file.exists():
            return self._error_result("PRD file not found")
            
        # Load PRD content
        prd_content = self.prd_file.read_text(encoding='utf-8')
        
        # Load tasks if available
        tasks_content = ""
        if self.tasks_file.exists():
            tasks_content = self.tasks_file.read_text(encoding='utf-8')
            
        # Analyze context
        context = self._analyze_context(prd_content, tasks_content)
        
        # Generate design tokens
        tokens = self._generate_tokens(context)
        
        # Write outputs
        self._write_tokens_file(tokens, context)
        self._write_system_file(tokens)
        
        result = {
            "timestamp": datetime.now().isoformat(),
            "status": "SUCCESS",
            "tokens_generated": sum(len(category_tokens) for category_tokens in tokens.values()),
            "categories": list(tokens.keys()),
            "context_type": context.get('type', 'general')
        }
        
        return result
    
    def _analyze_context(self, prd_content, tasks_content):
        """Analyze PRD and tasks to determine design context"""
        context = {
            "type": "general",
            "domain": "web",
            "complexity": "medium",
            "ui_components": [],
            "brand_hints": []
        }
        
        # Determine domain/type
        content_lower = prd_content.lower()
        if any(word in content_lower for word in ["auth", "login", "signup", "security"]):
            context["type"] = "authentication"
        elif any(word in content_lower for word in ["dashboard", "analytics", "chart", "graph"]):
            context["type"] = "dashboard"
        elif any(word in content_lower for word in ["form", "input", "submit", "validation"]):
            context["type"] = "forms"
        elif any(word in content_lower for word in ["mobile", "app", "ios", "android"]):
            context["domain"] = "mobile"
        elif any(word in content_lower for word in ["admin", "management", "control"]):
            context["type"] = "admin"
            
        # Extract UI components from tasks
        if tasks_content:
            components = re.findall(r'(button|input|form|modal|card|table|nav|menu|header|footer)', 
                                  tasks_content.lower())
            context["ui_components"] = list(set(components))
            
        # Determine complexity
        if len(context["ui_components"]) > 5 or "complex" in content_lower:
            context["complexity"] = "high"
        elif len(context["ui_components"]) < 3:
            context["complexity"] = "low"
            
        return context
    
    def _generate_tokens(self, context):
        """Generate design tokens based on context"""
        tokens = {}
        
        # Colors
        tokens["colors"] = self._generate_colors(context)
        
        # Typography
        tokens["typography"] = self._generate_typography(context)
        
        # Spacing
        tokens["spacing"] = self._generate_spacing(context)
        
        # Conditional tokens based on context
        if context["type"] in ["dashboard", "admin"]:
            tokens["shadows"] = self._generate_shadows()
            
        if "form" in context["ui_components"] or context["type"] == "forms":
            tokens["borders"] = self._generate_borders()
            
        return tokens
    
    def _generate_colors(self, context):
        """Generate color tokens based on context"""
        color_schemes = {
            "authentication": {
                "primary": "#007bff",
                "secondary": "#6c757d", 
                "success": "#28a745",
                "error": "#dc3545",
                "warning": "#ffc107",
                "background": "#ffffff",
                "surface": "#f8f9fa",
                "text": "#212529"
            },
            "dashboard": {
                "primary": "#0066cc",
                "secondary": "#5a6c7d",
                "success": "#00b894",
                "error": "#e17055",
                "warning": "#fdcb6e",
                "info": "#74b9ff",
                "background": "#ffffff",
                "surface": "#f1f3f4",
                "text": "#2d3748"
            },
            "forms": {
                "primary": "#4f46e5",
                "secondary": "#64748b",
                "success": "#10b981",
                "error": "#ef4444",
                "warning": "#f59e0b",
                "background": "#ffffff",
                "surface": "#f9fafb",
                "text": "#1f2937"
            },
            "general": {
                "primary": "#3b82f6",
                "secondary": "#6b7280",
                "success": "#22c55e",
                "error": "#ef4444",
                "warning": "#eab308",
                "background": "#ffffff",
                "surface": "#f3f4f6",
                "text": "#111827"
            }
        }
        
        return color_schemes.get(context["type"], color_schemes["general"])
    
    def _generate_typography(self, context):
        """Generate typography tokens"""
        base_sizes = {
            "mobile": {"base": 14, "scale": 1.2},
            "web": {"base": 16, "scale": 1.25}
        }
        
        config = base_sizes[context["domain"]]
        base = config["base"]
        scale = config["scale"]
        
        return {
            "font_family": "Inter, system-ui, sans-serif",
            "font_family_mono": "JetBrains Mono, Consolas, monospace",
            "h1": f"{int(base * scale ** 3)}px",
            "h2": f"{int(base * scale ** 2)}px", 
            "h3": f"{int(base * scale ** 1)}px",
            "body": f"{base}px",
            "caption": f"{int(base * 0.875)}px",
            "small": f"{int(base * 0.75)}px",
            "line_height_tight": "1.25",
            "line_height_normal": "1.5",
            "line_height_loose": "1.75"
        }
    
    def _generate_spacing(self, context):
        """Generate spacing tokens"""
        if context["domain"] == "mobile":
            return {
                "xs": "4px",
                "sm": "8px", 
                "md": "12px",
                "lg": "16px",
                "xl": "24px",
                "2xl": "32px",
                "3xl": "48px"
            }
        else:
            return {
                "xs": "4px",
                "sm": "8px",
                "md": "16px", 
                "lg": "24px",
                "xl": "32px",
                "2xl": "48px",
                "3xl": "64px",
                "4xl": "96px"
            }
    
    def _generate_shadows(self):
        """Generate shadow tokens for complex UIs"""
        return {
            "sm": "0 1px 2px 0 rgba(0, 0, 0, 0.05)",
            "md": "0 4px 6px -1px rgba(0, 0, 0, 0.1)",
            "lg": "0 10px 15px -3px rgba(0, 0, 0, 0.1)",
            "xl": "0 20px 25px -5px rgba(0, 0, 0, 0.1)"
        }
    
    def _generate_borders(self):
        """Generate border tokens for forms"""
        return {
            "width_thin": "1px",
            "width_medium": "2px",
            "width_thick": "4px",
            "radius_sm": "4px",
            "radius_md": "8px",
            "radius_lg": "12px",
            "radius_full": "9999px"
        }
    
    def _write_tokens_file(self, tokens, context):
        """Write human-readable tokens markdown file"""
        content = f"""# Design Tokens

**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}  
**Context:** {context['type'].title()} ({context['domain']})  
**Complexity:** {context['complexity'].title()}

"""
        
        # Colors section
        if "colors" in tokens:
            content += "## Colors\n\n"
            for name, value in tokens["colors"].items():
                content += f"- **{name.replace('_', ' ').title()}**: `{value}`\n"
            content += "\n"
            
        # Typography section
        if "typography" in tokens:
            content += "## Typography\n\n"
            typo = tokens["typography"]
            content += f"- **Font Family**: {typo['font_family']}\n"
            content += f"- **Monospace**: {typo['font_family_mono']}\n\n"
            content += "### Font Sizes\n"
            for size in ["h1", "h2", "h3", "body", "caption", "small"]:
                if size in typo:
                    content += f"- **{size.upper()}**: {typo[size]}\n"
            content += "\n"
            
        # Spacing section
        if "spacing" in tokens:
            content += "## Spacing\n\n"
            for name, value in tokens["spacing"].items():
                content += f"- **{name.upper()}**: {value}\n"
            content += "\n"
            
        # Optional sections
        for section in ["shadows", "borders"]:
            if section in tokens:
                content += f"## {section.title()}\n\n"
                for name, value in tokens[section].items():
                    display_name = name.replace('_', ' ').title()
                    content += f"- **{display_name}**: `{value}`\n"
                content += "\n"
                
        content += """## Usage Guidelines

### Implementation
1. Use these tokens consistently across all UI components
2. Avoid hardcoded values - always reference tokens
3. Test color contrast ratios for accessibility
4. Maintain spacing rhythm using the defined scale

### Customization
- Tokens can be customized per theme/brand requirements
- Maintain semantic naming (primary, secondary, etc.)
- Keep consistent proportional relationships

### Tools Integration
- Export to CSS custom properties
- Generate theme files for design tools
- Integrate with component libraries

"""
        
        self.tokens_file.write_text(content, encoding='utf-8')
    
    def _write_system_file(self, tokens):
        """Write structured design system JSON"""
        system_data = {
            "version": "1.0",
            "generated": datetime.now().isoformat(),
            "tokens": tokens,
            "metadata": {
                "categories": list(tokens.keys()),
                "total_tokens": sum(len(category_tokens) for category_tokens in tokens.values())
            }
        }
        
        self.system_file.write_text(json.dumps(system_data, indent=2), encoding='utf-8')
    
    def _error_result(self, message):
        """Return error result"""
        return {
            "timestamp": datetime.now().isoformat(),
            "status": "ERROR",
            "error": message
        }

def main():
    """Main entry point"""
    if len(sys.argv) > 1:
        feature_dir = sys.argv[1]
    else:
        feature_dir = os.environ.get('VISION_FEATURE_DIR', '.')
    
    if not os.path.exists(feature_dir):
        print(f"Error: Feature directory not found: {feature_dir}")
        sys.exit(1)
    
    generator = DesignTokensGenerator(feature_dir)
    result = generator.generate()
    
    print(f"Design Tokens Generation Complete")
    print(f"Status: {result.get('status', 'ERROR')}")
    
    if result.get('status') == 'SUCCESS':
        print(f"Tokens Generated: {result.get('tokens_generated', 0)}")
        print(f"Categories: {', '.join(result.get('categories', []))}")
        print(f"Context: {result.get('context_type', 'general')}")
    else:
        print(f"Error: {result.get('error', 'Unknown error')}")
        
    return 0 if result.get('status') == 'SUCCESS' else 1

if __name__ == "__main__":
    sys.exit(main())