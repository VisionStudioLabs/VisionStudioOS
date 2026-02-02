#!/usr/bin/env python3
"""
Design Map Generate Script
Generates design maps and component-token mappings
"""

import json
import os
import re
import sys
from datetime import datetime
from pathlib import Path

class DesignMapGenerator:
    def __init__(self, feature_dir):
        self.feature_dir = Path(feature_dir)
        self.tokens_file = self.feature_dir / "design.tokens.md"
        self.scaffold_file = self.feature_dir / "dev.scaffold.md"
        self.tasks_file = self.feature_dir / "feature.tasks.md"
        self.map_file = self.feature_dir / "design.map.md"
        self.flow_file = self.feature_dir / "design.flow.json"
        
    def generate(self):
        """Main design map generation process"""
        if not self.tokens_file.exists():
            return self._error_result("Design tokens file not found")
            
        # Load content
        tokens_content = self.tokens_file.read_text(encoding='utf-8')
        
        scaffold_content = ""
        if self.scaffold_file.exists():
            scaffold_content = self.scaffold_file.read_text(encoding='utf-8')
            
        tasks_content = ""
        if self.tasks_file.exists():
            tasks_content = self.tasks_file.read_text(encoding='utf-8')
            
        # Parse design tokens
        tokens = self._parse_tokens(tokens_content)
        
        # Parse components
        components = self._parse_components(scaffold_content, tasks_content)
        
        # Generate mappings
        mappings = self._generate_mappings(components, tokens)
        
        # Generate user flow
        user_flow = self._generate_user_flow(components, tasks_content)
        
        # Write outputs
        self._write_map_file(mappings, user_flow, tokens)
        self._write_flow_file(user_flow, mappings)
        
        result = {
            "timestamp": datetime.now().isoformat(),
            "status": "SUCCESS",
            "components_mapped": len(mappings),
            "flow_steps": len(user_flow.get('steps', [])),
            "token_categories": len(tokens)
        }
        
        return result
    
    def _parse_tokens(self, content):
        """Parse design tokens from content"""
        tokens = {}
        
        # Extract colors
        colors_match = re.search(r'## Colors\s*\n(.*?)(?=\n##|\n#|\Z)', content, re.DOTALL)
        if colors_match:
            colors = re.findall(r'-\s*\*\*([^*]+)\*\*:\s*`([^`]+)`', colors_match.group(1))
            tokens['colors'] = {name.lower().replace(' ', '_'): value for name, value in colors}
            
        # Extract typography
        typo_match = re.search(r'## Typography\s*\n(.*?)(?=\n##|\n#|\Z)', content, re.DOTALL)
        if typo_match:
            typo_items = re.findall(r'-\s*\*\*([^*]+)\*\*:\s*([^\n]+)', typo_match.group(1))
            tokens['typography'] = {name.lower().replace(' ', '_'): value for name, value in typo_items}
            
        # Extract spacing
        spacing_match = re.search(r'## Spacing\s*\n(.*?)(?=\n##|\n#|\Z)', content, re.DOTALL)
        if spacing_match:
            spacing_items = re.findall(r'-\s*\*\*([^*]+)\*\*:\s*([^\n]+)', spacing_match.group(1))
            tokens['spacing'] = {name.lower(): value for name, value in spacing_items}
            
        return tokens
    
    def _parse_components(self, scaffold_content, tasks_content):
        """Parse components from scaffold and tasks"""
        components = []
        
        # From scaffold
        if scaffold_content:
            comp_matches = re.findall(r'### ([A-Za-z]+Component)', scaffold_content)
            components.extend(comp_matches)
            
        # From tasks
        if tasks_content:
            task_comps = re.findall(r'(login|dashboard|form|modal|nav|menu|header|footer|auth)', tasks_content.lower())
            components.extend([comp.title() + "Component" for comp in set(task_comps)])
            
        # Remove duplicates and ensure we have at least basic components
        components = list(set(components))
        if not components:
            components = ["MainComponent", "UIComponent"]
            
        return components
    
    def _generate_mappings(self, components, tokens):
        """Generate component-token mappings"""
        mappings = []
        
        for component in components:
            comp_lower = component.lower()
            mapping = {
                "component": component,
                "tokens": {
                    "colors": [],
                    "typography": [],
                    "spacing": []
                },
                "usage": self._get_component_usage(comp_lower)
            }
            
            # Map colors based on component type
            if tokens.get('colors'):
                if 'login' in comp_lower or 'auth' in comp_lower:
                    mapping["tokens"]["colors"] = ["primary", "error", "background"]
                elif 'dashboard' in comp_lower:
                    mapping["tokens"]["colors"] = ["primary", "secondary", "success", "info"]
                elif 'form' in comp_lower:
                    mapping["tokens"]["colors"] = ["primary", "error", "warning", "background"]
                elif 'nav' in comp_lower or 'header' in comp_lower:
                    mapping["tokens"]["colors"] = ["primary", "background", "text"]
                else:
                    mapping["tokens"]["colors"] = ["primary", "background", "text"]
                    
            # Map typography
            if tokens.get('typography'):
                if 'header' in comp_lower:
                    mapping["tokens"]["typography"] = ["h1", "h2", "body"]
                elif 'nav' in comp_lower or 'menu' in comp_lower:
                    mapping["tokens"]["typography"] = ["body", "caption"]
                else:
                    mapping["tokens"]["typography"] = ["body", "caption"]
                    
            # Map spacing
            if tokens.get('spacing'):
                if 'dashboard' in comp_lower:
                    mapping["tokens"]["spacing"] = ["lg", "xl", "md"]
                elif 'form' in comp_lower:
                    mapping["tokens"]["spacing"] = ["md", "sm", "lg"]
                else:
                    mapping["tokens"]["spacing"] = ["md", "sm"]
                    
            mappings.append(mapping)
            
        return mappings
    
    def _get_component_usage(self, component_name):
        """Get usage description for component"""
        usage_map = {
            "login": "User authentication and login form",
            "dashboard": "Main application dashboard and overview",
            "form": "Data input and form interactions",
            "modal": "Overlay dialogs and popups",
            "nav": "Navigation and menu systems",
            "header": "Page headers and branding",
            "footer": "Page footers and links",
            "auth": "Authentication and security components"
        }
        
        for key, usage in usage_map.items():
            if key in component_name:
                return usage
                
        return "General UI component"
    
    def _generate_user_flow(self, components, tasks_content):
        """Generate user flow based on components and tasks"""
        flow = {
            "name": "Feature User Flow",
            "steps": [],
            "connections": []
        }
        
        # Determine flow based on component types
        step_order = []
        
        # Check for authentication flow
        if any('login' in comp.lower() or 'auth' in comp.lower() for comp in components):
            step_order.extend(["Landing", "Login"])
            
        # Check for main application flow
        if any('dashboard' in comp.lower() for comp in components):
            step_order.append("Dashboard")
            
        # Check for form interactions
        if any('form' in comp.lower() for comp in components):
            step_order.append("Form Input")
            
        # Default flow if nothing specific found
        if not step_order:
            step_order = ["Landing", "Main Interface", "Feature Interaction"]
            
        # Generate steps
        for i, step_name in enumerate(step_order):
            step = {
                "id": f"step_{i+1}",
                "name": step_name,
                "description": self._get_step_description(step_name),
                "components": self._get_step_components(step_name, components)
            }
            flow["steps"].append(step)
            
        # Generate connections
        for i in range(len(flow["steps"]) - 1):
            connection = {
                "from": flow["steps"][i]["id"],
                "to": flow["steps"][i+1]["id"],
                "action": f"Navigate to {flow['steps'][i+1]['name']}"
            }
            flow["connections"].append(connection)
            
        return flow
    
    def _get_step_description(self, step_name):
        """Get description for flow step"""
        descriptions = {
            "Landing": "Initial page where users arrive",
            "Login": "User authentication and login process",
            "Dashboard": "Main application interface and overview",
            "Form Input": "Data entry and form interactions",
            "Main Interface": "Primary application interface",
            "Feature Interaction": "Core feature functionality"
        }
        return descriptions.get(step_name, f"{step_name} interaction")
    
    def _get_step_components(self, step_name, components):
        """Get components used in flow step"""
        step_components = []
        step_lower = step_name.lower()
        
        for component in components:
            comp_lower = component.lower()
            if (step_lower == "login" and ("login" in comp_lower or "auth" in comp_lower)) or \
               (step_lower == "dashboard" and "dashboard" in comp_lower) or \
               (step_lower == "form input" and "form" in comp_lower) or \
               (step_lower in ["landing", "main interface"] and "main" in comp_lower):
                step_components.append(component)
                
        return step_components if step_components else [components[0] if components else "DefaultComponent"]
    
    def _write_map_file(self, mappings, user_flow, tokens):
        """Write design map markdown file"""
        content = f"""# Design Map

**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}  
**Components:** {len(mappings)}  
**Flow Steps:** {len(user_flow.get('steps', []))}

## Component-Token Mapping

"""
        
        for mapping in mappings:
            content += f"""### {mapping['component']}
**Usage:** {mapping['usage']}

**Design Tokens:**
- **Colors:** {', '.join(mapping['tokens']['colors'])}
- **Typography:** {', '.join(mapping['tokens']['typography'])}
- **Spacing:** {', '.join(mapping['tokens']['spacing'])}

"""
        
        content += "## User Flow\n\n"
        
        for i, step in enumerate(user_flow.get('steps', []), 1):
            content += f"""{i}. **{step['name']}**
   - {step['description']}
   - Components: {', '.join(step['components'])}

"""
        
        content += """## Implementation Guidelines

### Design Consistency
- Use mapped tokens consistently across components
- Follow the defined user flow for navigation
- Maintain visual hierarchy through typography tokens

### Component Development
- Reference token values, not hardcoded styles
- Implement components according to the flow sequence
- Test component interactions within the user flow

### Quality Assurance
- Verify token usage matches the mapping
- Test user flow completeness
- Validate design-development alignment

"""
        
        self.map_file.write_text(content, encoding='utf-8')
    
    def _write_flow_file(self, user_flow, mappings):
        """Write structured flow JSON file"""
        flow_data = {
            "version": "1.0",
            "generated": datetime.now().isoformat(),
            "user_flow": user_flow,
            "component_mappings": mappings,
            "metadata": {
                "total_steps": len(user_flow.get('steps', [])),
                "total_components": len(mappings),
                "flow_complexity": "simple" if len(user_flow.get('steps', [])) <= 3 else "complex"
            }
        }
        
        self.flow_file.write_text(json.dumps(flow_data, indent=2), encoding='utf-8')
    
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
    
    generator = DesignMapGenerator(feature_dir)
    result = generator.generate()
    
    print(f"Design Map Generation Complete")
    print(f"Status: {result.get('status', 'ERROR')}")
    
    if result.get('status') == 'SUCCESS':
        print(f"Components Mapped: {result.get('components_mapped', 0)}")
        print(f"Flow Steps: {result.get('flow_steps', 0)}")
        print(f"Token Categories: {result.get('token_categories', 0)}")
    else:
        print(f"Error: {result.get('error', 'Unknown error')}")
        
    return 0 if result.get('status') == 'SUCCESS' else 1

if __name__ == "__main__":
    sys.exit(main())