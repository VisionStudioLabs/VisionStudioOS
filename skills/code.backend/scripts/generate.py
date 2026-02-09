#!/usr/bin/env python3
"""
Code Backend Generator
Generates actual backend code files with template support
"""

import json
import sys
from pathlib import Path
from datetime import datetime

class BackendCodeGenerator:
    def __init__(self, feature_dir):
        self.feature_dir = Path(feature_dir)
        self.prd_file = self.feature_dir / "feature.spec.md"
        self.tasks_file = self.feature_dir / "feature.tasks.md"
        self.templates_dir = Path(__file__).parent.parent / "templates"
        
    def generate(self):
        """Generate backend code"""
        backend_dir = self.feature_dir / "code" / "backend"
        backend_dir.mkdir(parents=True, exist_ok=True)
        
        # Read PRD for context
        prd_content = ""
        if self.prd_file.exists():
            prd_content = self.prd_file.read_text(encoding='utf-8')
        
        # Determine backend type
        backend_type = self._detect_backend_type(prd_content)
        
        # Get feature name
        feature_name = self.feature_dir.name
        
        # Generate files
        if backend_type == "fastapi":
            self._generate_fastapi(backend_dir, feature_name)
        elif backend_type == "express":
            self._generate_express(backend_dir, feature_name)
        elif backend_type == "django":
            self._generate_django(backend_dir, feature_name)
        
        return {
            "status": "SUCCESS",
            "backend_type": backend_type,
            "files_generated": 3,
            "output_dir": str(backend_dir)
        }
    
    def _detect_backend_type(self, content):
        """Detect backend framework"""
        content_lower = content.lower()
        if "django" in content_lower:
            return "django"
        elif "express" in content_lower or "node" in content_lower:
            return "express"
        return "fastapi"
    
    def _generate_fastapi(self, backend_dir, feature_name):
        """Generate FastAPI backend from templates"""
        # main.py
        template = (self.templates_dir / "fastapi.main.py.j2").read_text()
        main_code = template.replace("{{ feature_name }}", feature_name)
        (backend_dir / "main.py").write_text(main_code)
        
        # requirements.txt
        requirements = (self.templates_dir / "fastapi.requirements.txt").read_text()
        (backend_dir / "requirements.txt").write_text(requirements)
        
        # Dockerfile
        dockerfile = (self.templates_dir / "fastapi.Dockerfile").read_text()
        (backend_dir / "Dockerfile").write_text(dockerfile)
        
        # Auth (optional)
        auth_template = (self.templates_dir / "fastapi.auth.py.j2").read_text()
        (backend_dir / "auth.py").write_text(auth_template)
        
        # API Docs
        docs_template = (self.templates_dir / "api-docs.md.j2").read_text()
        docs = docs_template.replace("{{ feature_name }}", feature_name)
        (backend_dir / "API.md").write_text(docs)
    
    def _generate_express(self, backend_dir, feature_name):
        """Generate Express backend from templates"""
        # main.js
        template = (self.templates_dir / "express.main.js.j2").read_text()
        main_code = template.replace("{{ feature_name }}", feature_name)
        (backend_dir / "main.js").write_text(main_code)
        
        # package.json
        package_json = f'''{{\n  "name": "{feature_name}",\n  "version": "1.0.0",\n  "main": "main.js",\n  "dependencies": {{\n    "express": "^4.18.2",\n    "cors": "^2.8.5"\n  }}\n}}\n'''
        (backend_dir / "package.json").write_text(package_json)
        
        # Dockerfile
        dockerfile = '''FROM node:18-alpine\nWORKDIR /app\nCOPY package*.json ./\nRUN npm install\nCOPY . .\nEXPOSE 8000\nCMD ["node", "main.js"]\n'''
        (backend_dir / "Dockerfile").write_text(dockerfile)
    
    def _generate_django(self, backend_dir, feature_name):
        """Generate Django backend from templates"""
        # views.py
        template = (self.templates_dir / "django.views.py.j2").read_text()
        views_code = template.replace("{{ feature_name }}", feature_name)
        (backend_dir / "views.py").write_text(views_code)
        
        # requirements.txt
        requirements = (self.templates_dir / "django.requirements.txt").read_text()
        (backend_dir / "requirements.txt").write_text(requirements)
        
        # Dockerfile
        dockerfile = '''FROM python:3.11-slim\nWORKDIR /app\nCOPY requirements.txt .\nRUN pip install --no-cache-dir -r requirements.txt\nCOPY . .\nEXPOSE 8000\nCMD ["gunicorn", "--bind", "0.0.0.0:8000", "app.wsgi:application"]\n'''
        (backend_dir / "Dockerfile").write_text(dockerfile)

def main():
    feature_dir = sys.argv[1] if len(sys.argv) > 1 else "."
    generator = BackendCodeGenerator(feature_dir)
    result = generator.generate()
    
    print(f"Backend Code Generation Complete")
    print(f"Status: {result['status']}")
    print(f"Backend Type: {result['backend_type']}")
    print(f"Files Generated: {result['files_generated']}")
    
    return 0 if result['status'] == 'SUCCESS' else 1

if __name__ == "__main__":
    sys.exit(main())
