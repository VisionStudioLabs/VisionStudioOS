#!/usr/bin/env python3
"""
Code Deployment Generator
Generates actual deployment files with template support
"""

import sys
from pathlib import Path

class DeploymentCodeGenerator:
    def __init__(self, feature_dir):
        self.feature_dir = Path(feature_dir)
        self.templates_dir = Path(__file__).parent.parent / "templates"
        
    def generate(self):
        """Generate deployment files"""
        deployment_dir = self.feature_dir / "code" / "deployment"
        deployment_dir.mkdir(parents=True, exist_ok=True)
        
        feature_name = self.feature_dir.name
        db_name = feature_name.replace("-", "_").lower()
        
        self._generate_docker_compose(deployment_dir, feature_name, db_name)
        
        return {
            "status": "SUCCESS",
            "files_generated": 1,
            "output_dir": str(deployment_dir)
        }
    
    def _generate_docker_compose(self, deployment_dir, feature_name, db_name):
        """Generate docker-compose.yml from template"""
        template = (self.templates_dir / "docker-compose.yml.j2").read_text(encoding='utf-8', errors='replace')
        docker_compose = template.replace("{{ feature_name }}", feature_name).replace("{{ db_name }}", db_name)
        (deployment_dir / "docker-compose.yml").write_text(docker_compose, encoding='utf-8')
        
        # Generate CI/CD pipeline
        ci_template = (self.templates_dir / "github-actions.yml.j2").read_text(encoding='utf-8', errors='replace')
        ci_config = ci_template.replace("{{ feature_name }}", feature_name)
        
        github_dir = self.feature_dir / ".github" / "workflows"
        github_dir.mkdir(parents=True, exist_ok=True)
        (github_dir / "ci-cd.yml").write_text(ci_config, encoding='utf-8')

def main():
    feature_dir = sys.argv[1] if len(sys.argv) > 1 else "."
    generator = DeploymentCodeGenerator(feature_dir)
    result = generator.generate()
    
    print(f"Deployment Code Generation Complete")
    print(f"Status: {result['status']}")
    print(f"Files Generated: {result['files_generated']}")
    
    return 0 if result['status'] == 'SUCCESS' else 1

if __name__ == "__main__":
    sys.exit(main())
