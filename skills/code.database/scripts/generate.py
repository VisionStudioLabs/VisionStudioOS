#!/usr/bin/env python3
"""
Code Database Generator
Generates actual database schema files with template support
"""

import sys
from pathlib import Path

class DatabaseCodeGenerator:
    def __init__(self, feature_dir):
        self.feature_dir = Path(feature_dir)
        self.prd_file = self.feature_dir / "feature.spec.md"
        self.templates_dir = Path(__file__).parent.parent / "templates"
        
    def generate(self):
        """Generate database schema"""
        database_dir = self.feature_dir / "code" / "database"
        database_dir.mkdir(parents=True, exist_ok=True)
        
        # Read PRD for database detection
        prd_content = ""
        if self.prd_file.exists():
            prd_content = self.prd_file.read_text(encoding='utf-8')
        
        db_type = self._detect_database(prd_content)
        feature_name = self.feature_dir.name
        
        if db_type == "postgresql":
            self._generate_postgresql(database_dir, feature_name)
        elif db_type == "mongodb":
            self._generate_mongodb(database_dir, feature_name)
        
        return {
            "status": "SUCCESS",
            "database": db_type,
            "files_generated": 1,
            "output_dir": str(database_dir)
        }
    
    def _detect_database(self, content):
        """Detect database type"""
        content_lower = content.lower()
        if "mongodb" in content_lower or "mongo" in content_lower:
            return "mongodb"
        return "postgresql"
    
    def _generate_postgresql(self, database_dir, feature_name):
        """Generate PostgreSQL schema from template"""
        template = (self.templates_dir / "postgresql.schema.sql.j2").read_text()
        schema_sql = template.replace("{{ feature_name }}", feature_name)
        (database_dir / "schema.sql").write_text(schema_sql)
    
    def _generate_mongodb(self, database_dir, feature_name):
        """Generate MongoDB schema from template"""
        template = (self.templates_dir / "mongodb.schema.js.j2").read_text()
        schema_js = template.replace("{{ feature_name }}", feature_name)
        (database_dir / "schema.js").write_text(schema_js)

def main():
    feature_dir = sys.argv[1] if len(sys.argv) > 1 else "."
    generator = DatabaseCodeGenerator(feature_dir)
    result = generator.generate()
    
    print(f"Database Code Generation Complete")
    print(f"Status: {result['status']}")
    print(f"Database: {result['database']}")
    print(f"Files Generated: {result['files_generated']}")
    
    return 0 if result['status'] == 'SUCCESS' else 1

if __name__ == "__main__":
    sys.exit(main())
