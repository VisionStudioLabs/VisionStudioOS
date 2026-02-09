#!/usr/bin/env python3
"""
Code Frontend Generator
Generates actual frontend code files with template support
"""

import sys
from pathlib import Path

class FrontendCodeGenerator:
    def __init__(self, feature_dir):
        self.feature_dir = Path(feature_dir)
        self.prd_file = self.feature_dir / "feature.spec.md"
        self.templates_dir = Path(__file__).parent.parent / "templates"
        
    def generate(self):
        """Generate frontend code"""
        frontend_dir = self.feature_dir / "code" / "frontend"
        frontend_dir.mkdir(parents=True, exist_ok=True)
        
        # Read PRD for framework detection
        prd_content = ""
        if self.prd_file.exists():
            prd_content = self.prd_file.read_text(encoding='utf-8')
        
        framework = self._detect_framework(prd_content)
        feature_name = self.feature_dir.name
        
        if framework == "react":
            self._generate_react(frontend_dir, feature_name)
        elif framework == "vue":
            self._generate_vue(frontend_dir, feature_name)
        elif framework == "angular":
            self._generate_angular(frontend_dir, feature_name)
        
        return {
            "status": "SUCCESS",
            "framework": framework,
            "files_generated": 3,
            "output_dir": str(frontend_dir)
        }
    
    def _detect_framework(self, content):
        """Detect frontend framework"""
        content_lower = content.lower()
        if "vue" in content_lower:
            return "vue"
        elif "angular" in content_lower:
            return "angular"
        return "react"
    
    def _generate_react(self, frontend_dir, feature_name):
        """Generate React frontend from templates"""
        # App.jsx
        template = (self.templates_dir / "react.App.jsx.j2").read_text()
        app_code = template.replace("{{ feature_name }}", feature_name)
        (frontend_dir / "App.jsx").write_text(app_code)
        
        # App.css
        css_code = '''.App {
  text-align: center;
  padding: 20px;
  min-height: 100vh;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.App-header {
  color: white;
}

h1 {
  font-size: 2.5rem;
  margin-bottom: 2rem;
}

.loading, .error {
  font-size: 1.5rem;
  color: white;
}

.data-display {
  background: rgba(255, 255, 255, 0.1);
  border-radius: 10px;
  padding: 20px;
  margin: 20px auto;
  max-width: 600px;
}

pre {
  text-align: left;
  color: white;
}
'''
        (frontend_dir / "App.css").write_text(css_code)
        
        # package.json
        package_json = f'''{{\n  "name": "{feature_name}",\n  "version": "1.0.0",\n  "dependencies": {{\n    "react": "^18.2.0",\n    "react-dom": "^18.2.0",\n    "react-scripts": "5.0.1"\n  }},\n  "scripts": {{\n    "start": "react-scripts start",\n    "build": "react-scripts build",\n    "test": "react-scripts test"\n  }}\n}}\n'''
        (frontend_dir / "package.json").write_text(package_json)
    
    def _generate_vue(self, frontend_dir, feature_name):
        """Generate Vue frontend from templates"""
        # App.vue
        template = (self.templates_dir / "vue.App.vue.j2").read_text()
        app_code = template.replace("{{ feature_name }}", feature_name)
        (frontend_dir / "App.vue").write_text(app_code)
        
        # package.json
        package_json = f'''{{\n  "name": "{feature_name}",\n  "version": "1.0.0",\n  "dependencies": {{\n    "vue": "^3.3.0"\n  }},\n  "devDependencies": {{\n    "@vitejs/plugin-vue": "^4.0.0",\n    "vite": "^4.0.0"\n  }},\n  "scripts": {{\n    "dev": "vite",\n    "build": "vite build"\n  }}\n}}\n'''
        (frontend_dir / "package.json").write_text(package_json)
    
    def _generate_angular(self, frontend_dir, feature_name):
        """Generate Angular frontend from templates"""
        # app.component.ts
        template = (self.templates_dir / "angular.app.component.ts.j2").read_text()
        app_code = template.replace("{{ feature_name }}", feature_name)
        (frontend_dir / "app.component.ts").write_text(app_code)
        
        # package.json
        package_json = f'''{{\n  "name": "{feature_name}",\n  "version": "1.0.0",\n  "dependencies": {{\n    "@angular/core": "^16.0.0",\n    "@angular/common": "^16.0.0",\n    "@angular/platform-browser": "^16.0.0"\n  }},\n  "scripts": {{\n    "start": "ng serve",\n    "build": "ng build"\n  }}\n}}\n'''
        (frontend_dir / "package.json").write_text(package_json)

def main():
    feature_dir = sys.argv[1] if len(sys.argv) > 1 else "."
    generator = FrontendCodeGenerator(feature_dir)
    result = generator.generate()
    
    print(f"Frontend Code Generation Complete")
    print(f"Status: {result['status']}")
    print(f"Framework: {result['framework']}")
    print(f"Files Generated: {result['files_generated']}")
    
    return 0 if result['status'] == 'SUCCESS' else 1

if __name__ == "__main__":
    sys.exit(main())
