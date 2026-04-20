#!/usr/bin/env python3
"""
Dev Scaffold Generate Script
Generates development scaffolds and code structure templates
"""

import json
import os
import re
import sys
from datetime import datetime
from pathlib import Path

class DevScaffoldGenerator:
    def __init__(self, feature_dir):
        self.feature_dir = Path(feature_dir)
        self.tasks_file = self.feature_dir / "feature.tasks.md"
        self.design_file = self.feature_dir / "design.tokens.md"
        self.prd_file = self.feature_dir / "feature.spec.md"
        self.scaffold_file = self.feature_dir / "dev.scaffold.md"
        self.structure_file = self.feature_dir / "dev.structure.json"
        
    def generate(self):
        """Main scaffold generation process"""
        if not self.tasks_file.exists():
            return self._error_result("Tasks file not found")
            
        # Load content
        tasks_content = self.tasks_file.read_text(encoding='utf-8')
        
        design_content = ""
        if self.design_file.exists():
            design_content = self.design_file.read_text(encoding='utf-8')
            
        prd_content = ""
        if self.prd_file.exists():
            prd_content = self.prd_file.read_text(encoding='utf-8')
            
        # Analyze development requirements
        dev_analysis = self._analyze_development_needs(tasks_content, design_content, prd_content)
        
        # Generate scaffold structure
        scaffold = self._generate_scaffold(dev_analysis)
        
        # Write outputs (기존: 문서만)
        self._write_scaffold_file(scaffold, dev_analysis)
        self._write_structure_file(scaffold)
        
        # NEW: 실제 코드 생성
        self._generate_backend_code(dev_analysis)
        self._generate_frontend_code(dev_analysis)
        self._generate_database_schema(dev_analysis)
        self._generate_deployment_files(dev_analysis)
        self._generate_test_files(dev_analysis)
        
        result = {
            "timestamp": datetime.now().isoformat(),
            "status": "SUCCESS",
            "components_generated": len(scaffold.get('components', [])),
            "services_generated": len(scaffold.get('services', [])),
            "project_type": dev_analysis.get('project_type', 'web'),
            "code_files_generated": True
        }
        
        return result
    
    def _analyze_development_needs(self, tasks_content, design_content, prd_content):
        """Analyze development requirements from all sources"""
        analysis = {
            "project_type": "web",
            "framework": "react",
            "components": [],
            "services": [],
            "features": [],
            "ui_complexity": "medium"
        }
        
        # Determine project type and framework
        content_lower = (tasks_content + design_content + prd_content).lower()
        
        if any(word in content_lower for word in ["mobile", "app", "ios", "android"]):
            analysis["project_type"] = "mobile"
            analysis["framework"] = "react-native"
        elif any(word in content_lower for word in ["backend", "server", "express"]) and not any(word in content_lower for word in ["component", "interface", "form", "ui"]):
            analysis["project_type"] = "backend"
            analysis["framework"] = "express"
        elif any(word in content_lower for word in ["vue", "angular"]):
            if "vue" in content_lower:
                analysis["framework"] = "vue"
            elif "angular" in content_lower:
                analysis["framework"] = "angular"
                
        # Extract components from tasks
        dev_tasks = re.findall(r'DEV-\d+.*?:.*?(.+)', tasks_content)
        for task in dev_tasks:
            task_lower = task.lower()
            
            # UI Components
            if any(word in task_lower for word in ["component", "ui", "interface", "form", "button", "modal"]):
                components = re.findall(r'(auth|login|dashboard|form|modal|table|chart|nav|menu|header|footer)', task_lower)
                analysis["components"].extend(components)
                
            # Services/APIs
            if any(word in task_lower for word in ["api", "service", "integration", "endpoint"]):
                services = re.findall(r'(auth|user|data|payment|notification)', task_lower)
                analysis["services"].extend(services)
                
            # Features
            features = re.findall(r'(authentication|authorization|dashboard|analytics|reporting)', task_lower)
            analysis["features"].extend(features)
            
        # Remove duplicates and clean up
        analysis["components"] = list(set(analysis["components"]))
        analysis["services"] = list(set(analysis["services"]))
        analysis["features"] = list(set(analysis["features"]))
        
        # Determine UI complexity from design tokens
        if design_content:
            if "shadows" in design_content.lower() and "animations" in design_content.lower():
                analysis["ui_complexity"] = "high"
            elif len(analysis["components"]) > 5:
                analysis["ui_complexity"] = "high"
            elif len(analysis["components"]) < 3:
                analysis["ui_complexity"] = "low"
                
        return analysis
    
    def _generate_scaffold(self, analysis):
        """Generate scaffold structure based on analysis"""
        scaffold = {
            "project_structure": self._generate_project_structure(analysis),
            "components": self._generate_components(analysis),
            "services": self._generate_services(analysis),
            "utils": self._generate_utils(analysis),
            "config": self._generate_config(analysis)
        }
        
        return scaffold
    
    def _generate_project_structure(self, analysis):
        """Generate project directory structure"""
        if analysis["project_type"] == "backend":
            return {
                "src/": {
                    "controllers/": "API route handlers",
                    "services/": "Business logic services",
                    "models/": "Data models and schemas",
                    "middleware/": "Express middleware",
                    "routes/": "API route definitions",
                    "utils/": "Utility functions",
                    "config/": "Configuration files"
                },
                "tests/": "Test files",
                "docs/": "API documentation"
            }
        elif analysis["project_type"] == "mobile":
            return {
                "src/": {
                    "components/": "Reusable UI components",
                    "screens/": "Screen components",
                    "navigation/": "Navigation configuration",
                    "services/": "API and business services",
                    "store/": "State management",
                    "utils/": "Utility functions",
                    "assets/": "Images and static files"
                },
                "tests/": "Test files"
            }
        else:  # web
            return {
                "src/": {
                    "components/": "Reusable UI components",
                    "pages/": "Page components",
                    "services/": "API and business services",
                    "hooks/": "Custom React hooks",
                    "store/": "State management",
                    "utils/": "Utility functions",
                    "styles/": "CSS and styling"
                },
                "public/": "Static assets",
                "tests/": "Test files"
            }
    
    def _generate_components(self, analysis):
        """Generate component templates"""
        components = []
        
        # Generate components based on identified needs
        for comp_type in analysis["components"]:
            component = {
                "name": f"{comp_type.title()}Component",
                "type": "functional",
                "props": self._get_component_props(comp_type),
                "state": self._get_component_state(comp_type),
                "methods": self._get_component_methods(comp_type)
            }
            components.append(component)
            
        # Add default components if none identified
        if not components:
            components = [
                {
                    "name": "MainComponent",
                    "type": "functional",
                    "props": ["data", "onAction"],
                    "state": ["loading", "error"],
                    "methods": ["handleAction", "fetchData"]
                },
                {
                    "name": "UIComponent",
                    "type": "functional", 
                    "props": ["children", "className"],
                    "state": ["isVisible"],
                    "methods": ["toggle", "render"]
                }
            ]
            
        return components
    
    def _get_component_props(self, comp_type):
        """Get appropriate props for component type"""
        prop_map = {
            "auth": ["user", "onLogin", "onLogout", "loading"],
            "login": ["onSubmit", "loading", "error"],
            "dashboard": ["data", "filters", "onFilterChange"],
            "form": ["initialValues", "onSubmit", "validation"],
            "modal": ["isOpen", "onClose", "title", "children"],
            "table": ["data", "columns", "onSort", "onFilter"],
            "chart": ["data", "type", "options"],
            "nav": ["items", "activeItem", "onNavigate"],
            "menu": ["items", "onSelect", "isOpen"],
            "header": ["title", "user", "onMenuClick"],
            "footer": ["links", "copyright"]
        }
        return prop_map.get(comp_type, ["data", "onAction"])
    
    def _get_component_state(self, comp_type):
        """Get appropriate state for component type"""
        state_map = {
            "auth": ["isAuthenticated", "loading", "error"],
            "login": ["credentials", "loading", "error"],
            "dashboard": ["data", "loading", "filters"],
            "form": ["values", "errors", "isSubmitting"],
            "modal": ["isOpen"],
            "table": ["sortBy", "sortOrder", "filters"],
            "chart": ["data", "loading"],
            "nav": ["activeItem"],
            "menu": ["isOpen", "selectedItem"]
        }
        return state_map.get(comp_type, ["loading", "error"])
    
    def _get_component_methods(self, comp_type):
        """Get appropriate methods for component type"""
        methods_map = {
            "auth": ["handleLogin", "handleLogout", "checkAuth"],
            "login": ["handleSubmit", "handleInputChange", "validateForm"],
            "dashboard": ["fetchData", "applyFilters", "refreshData"],
            "form": ["handleSubmit", "handleChange", "validate"],
            "modal": ["open", "close", "toggle"],
            "table": ["handleSort", "handleFilter", "handlePagination"],
            "chart": ["updateData", "changeType", "export"],
            "nav": ["navigate", "setActive"],
            "menu": ["toggle", "select", "close"]
        }
        return methods_map.get(comp_type, ["handleAction", "render"])
    
    def _generate_services(self, analysis):
        """Generate service templates"""
        services = []
        
        for service_type in analysis["services"]:
            service = {
                "name": f"{service_type.title()}Service",
                "methods": self._get_service_methods(service_type),
                "endpoints": self._get_service_endpoints(service_type)
            }
            services.append(service)
            
        # Add default API service if none identified
        if not services:
            services = [{
                "name": "ApiService",
                "methods": ["get", "post", "put", "delete"],
                "endpoints": ["/api/data", "/api/status"]
            }]
            
        return services
    
    def _get_service_methods(self, service_type):
        """Get appropriate methods for service type"""
        methods_map = {
            "auth": ["login", "logout", "register", "validateToken", "refreshToken"],
            "user": ["getProfile", "updateProfile", "getUsers", "deleteUser"],
            "data": ["fetch", "create", "update", "delete", "search"],
            "payment": ["processPayment", "getTransactions", "refund"],
            "notification": ["send", "getNotifications", "markAsRead"]
        }
        return methods_map.get(service_type, ["fetch", "create", "update", "delete"])
    
    def _get_service_endpoints(self, service_type):
        """Get appropriate endpoints for service type"""
        endpoints_map = {
            "auth": ["/auth/login", "/auth/logout", "/auth/register", "/auth/refresh"],
            "user": ["/users", "/users/:id", "/users/profile"],
            "data": ["/data", "/data/:id", "/data/search"],
            "payment": ["/payments", "/payments/:id", "/payments/refund"],
            "notification": ["/notifications", "/notifications/:id"]
        }
        return endpoints_map.get(service_type, [f"/{service_type}", f"/{service_type}/:id"])
    
    def _generate_utils(self, analysis):
        """Generate utility functions"""
        utils = [
            {
                "name": "validation",
                "functions": ["validateEmail", "validatePassword", "validateRequired"]
            },
            {
                "name": "formatting",
                "functions": ["formatDate", "formatCurrency", "formatNumber"]
            },
            {
                "name": "helpers",
                "functions": ["debounce", "throttle", "deepClone"]
            }
        ]
        
        if "auth" in analysis["features"]:
            utils.append({
                "name": "auth",
                "functions": ["getToken", "setToken", "removeToken", "isAuthenticated"]
            })
            
        return utils
    
    def _generate_config(self, analysis):
        """Generate configuration structure"""
        config = {
            "environment": ["development", "staging", "production"],
            "api": {
                "baseURL": "process.env.REACT_APP_API_URL",
                "timeout": 10000,
                "headers": {"Content-Type": "application/json"}
            },
            "features": {
                "authentication": "auth" in analysis["features"],
                "analytics": "analytics" in analysis["features"]
            }
        }
        
        return config
    
    def _write_scaffold_file(self, scaffold, analysis):
        """Write human-readable scaffold markdown file"""
        content = f"""# Development Scaffold

**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}  
**Project Type:** {analysis['project_type'].title()}  
**Framework:** {analysis['framework'].title()}  
**UI Complexity:** {analysis['ui_complexity'].title()}

## Project Structure

```
{self._format_structure(scaffold['project_structure'])}
```

## Component Templates

"""
        
        for component in scaffold["components"]:
            content += f"""### {component['name']}
- **Type**: {component['type']}
- **Props**: {', '.join(component['props'])}
- **State**: {', '.join(component['state'])}
- **Methods**: {', '.join(component['methods'])}

"""
        
        content += "## API Services\n\n"
        
        for service in scaffold["services"]:
            content += f"""### {service['name']}
- **Methods**: {', '.join(service['methods'])}
- **Endpoints**: {', '.join(service['endpoints'])}

"""
        
        content += "## Utility Functions\n\n"
        
        for util in scaffold["utils"]:
            content += f"""### {util['name']}
- **Functions**: {', '.join(util['functions'])}

"""
        
        content += f"""## Configuration

### Environment Variables
```javascript
{json.dumps(scaffold['config'], indent=2)}
```

## Implementation Guidelines

### Getting Started
1. Set up project structure as outlined above
2. Install required dependencies for {analysis['framework']}
3. Configure environment variables
4. Implement components starting with core functionality

### Best Practices
- Follow component naming conventions
- Implement proper error handling
- Add comprehensive testing
- Use TypeScript for type safety
- Follow accessibility guidelines

### Development Workflow
1. Create component structure
2. Implement business logic
3. Add styling and design tokens
4. Write unit tests
5. Integration testing
6. Code review and optimization

"""
        
        self.scaffold_file.write_text(content, encoding='utf-8')
    
    def _format_structure(self, structure, indent=0):
        """Format project structure for display"""
        result = ""
        for key, value in structure.items():
            spaces = "  " * indent
            if isinstance(value, dict):
                result += f"{spaces}{key}\n"
                result += self._format_structure(value, indent + 1)
            else:
                result += f"{spaces}{key}  # {value}\n"
        return result
    
    def _write_structure_file(self, scaffold):
        """Write structured scaffold JSON file"""
        structure_data = {
            "version": "1.0",
            "generated": datetime.now().isoformat(),
            "scaffold": scaffold,
            "metadata": {
                "components_count": len(scaffold.get('components', [])),
                "services_count": len(scaffold.get('services', [])),
                "utils_count": len(scaffold.get('utils', []))
            }
        }
        
        self.structure_file.write_text(json.dumps(structure_data, indent=2), encoding='utf-8')
    
    def _error_result(self, message):
        """Return error result"""
        return {
            "timestamp": datetime.now().isoformat(),
            "status": "ERROR",
            "error": message
        }
    
    def _generate_backend_code(self, analysis):
        """Generate actual backend code files"""
        backend_dir = self.feature_dir / "code" / "backend"
        backend_dir.mkdir(parents=True, exist_ok=True)
        
        # main.py
        main_code = f'''from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

app = FastAPI(title="{self.feature_dir.name}")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health")
async def health_check():
    return {{"status": "healthy"}}

@app.get("/api/data")
async def get_data():
    return {{"message": "Data endpoint"}}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
'''
        (backend_dir / "main.py").write_text(main_code, encoding='utf-8')
        
        # requirements.txt
        requirements = ('fastapi==0.104.1\nuvicorn[standard]==0.24.0\n'
            'sqlalchemy==2.0.23\npsycopg2-binary==2.9.9\npydantic==2.5.0\n'
            'python-jose[cryptography]==3.3.0\npytest==7.4.3\nhttpx==0.25.2\n')
        (backend_dir / "requirements.txt").write_text(requirements, encoding='utf-8')
        
        # Dockerfile
        dockerfile = ('FROM python:3.11-slim\nWORKDIR /app\n'
            'COPY requirements.txt .\nRUN pip install --no-cache-dir -r requirements.txt\n'
            'COPY . .\nEXPOSE 8000\n'
            'CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]\n')
        (backend_dir / "Dockerfile").write_text(dockerfile, encoding='utf-8')
    
    def _generate_frontend_code(self, analysis):
        """Generate actual frontend code files"""
        frontend_dir = self.feature_dir / "code" / "frontend"
        frontend_dir.mkdir(parents=True, exist_ok=True)
        
        # App.jsx
        app_code = '''import React, { useState, useEffect } from 'react';
import './App.css';

function App() {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetch('http://localhost:8000/api/data')
      .then(res => res.json())
      .then(data => {
        setData(data);
        setLoading(false);
      })
      .catch(err => console.error(err));
  }, []);

  if (loading) return <div>Loading...</div>;

  return (
    <div className="App">
      <h1>Feature Application</h1>
      <pre>{JSON.stringify(data, null, 2)}</pre>
    </div>
  );
}

export default App;
'''
        (frontend_dir / "App.jsx").write_text(app_code, encoding='utf-8')
        
        # package.json
        package_json = ('{\n  "name": "feature-frontend",\n  "version": "1.0.0",\n'
            '  "dependencies": {\n    "react": "^18.2.0",\n    "react-dom": "^18.2.0"\n  },\n'
            '  "scripts": {\n    "start": "react-scripts start",\n    "build": "react-scripts build",\n    "test": "react-scripts test"\n  }\n}\n')
        (frontend_dir / "package.json").write_text(package_json, encoding='utf-8')
    
    def _generate_database_schema(self, analysis):
        """Generate actual database schema"""
        database_dir = self.feature_dir / "code" / "database"
        database_dir.mkdir(parents=True, exist_ok=True)
        
        schema_sql = '''-- Database Schema
CREATE TABLE IF NOT EXISTS records (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(255) NOT NULL,
    email VARCHAR(255) UNIQUE,
    data JSONB,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_records_email ON records(email);
CREATE INDEX idx_records_created_at ON records(created_at);

-- Audit log table
CREATE TABLE IF NOT EXISTS audit_logs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID,
    action VARCHAR(100),
    resource_type VARCHAR(50),
    resource_id UUID,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
'''
        (database_dir / "schema.sql").write_text(schema_sql, encoding='utf-8')
    
    def _generate_deployment_files(self, analysis):
        """Generate actual deployment files"""
        deployment_dir = self.feature_dir / "code" / "deployment"
        deployment_dir.mkdir(parents=True, exist_ok=True)
        
        # docker-compose.yml
        docker_compose = '''version: '3.8'

services:
  backend:
    build: ./backend
    ports:
      - "8000:8000"
    environment:
      - DATABASE_URL=postgresql://user:password@db:5432/appdb
    depends_on:
      - db

  frontend:
    build: ./frontend
    ports:
      - "3000:3000"
    depends_on:
      - backend

  db:
    image: postgres:15-alpine
    environment:
      POSTGRES_DB: appdb
      POSTGRES_USER: user
      POSTGRES_PASSWORD: password
    volumes:
      - postgres_data:/var/lib/postgresql/data
      - ./database/schema.sql:/docker-entrypoint-initdb.d/schema.sql
    ports:
      - "5432:5432"

volumes:
  postgres_data:
'''
        (deployment_dir / "docker-compose.yml").write_text(docker_compose, encoding='utf-8')
    
    def _generate_test_files(self, analysis):
        """Generate actual test files"""
        tests_dir = self.feature_dir / "tests"
        tests_dir.mkdir(exist_ok=True)
        
        test_code = '''import pytest
from fastapi.testclient import TestClient
import sys
from pathlib import Path

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent.parent / "code" / "backend"))
from main import app

client = TestClient(app)

def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}

def test_get_data():
    response = client.get("/api/data")
    assert response.status_code == 200
    assert "message" in response.json()

def test_cors_headers():
    response = client.get("/health")
    assert "access-control-allow-origin" in response.headers
'''
        (tests_dir / "test_api.py").write_text(test_code, encoding='utf-8')
        
        # pytest.ini
        pytest_ini = ('[pytest]\ntestpaths = tests\n'
            'python_files = test_*.py\npython_classes = Test*\npython_functions = test_*\n')
        (self.feature_dir / "pytest.ini").write_text(pytest_ini, encoding='utf-8')

def main():
    """Main entry point"""
    if len(sys.argv) > 1:
        feature_dir = sys.argv[1]
    else:
        feature_dir = os.environ.get('VISION_FEATURE_DIR', '.')
    
    if not os.path.exists(feature_dir):
        print(f"Error: Feature directory not found: {feature_dir}")
        sys.exit(1)
    
    generator = DevScaffoldGenerator(feature_dir)
    result = generator.generate()
    
    print(f"Dev Scaffold Generation Complete")
    print(f"Status: {result.get('status', 'ERROR')}")
    
    if result.get('status') == 'SUCCESS':
        print(f"Components Generated: {result.get('components_generated', 0)}")
        print(f"Services Generated: {result.get('services_generated', 0)}")
        print(f"Project Type: {result.get('project_type', 'web')}")
    else:
        print(f"Error: {result.get('error', 'Unknown error')}")
        
    return 0 if result.get('status') == 'SUCCESS' else 1

if __name__ == "__main__":
    sys.exit(main())
