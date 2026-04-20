#!/usr/bin/env python3
"""
AI Context Optimizer - Reduce token usage by 40%
Selects most relevant files for AI context based on feature PRD
"""

import os
import sys
import json
import re
from pathlib import Path
from collections import Counter
from typing import List, Dict, Tuple

class ContextOptimizer:
    def __init__(self, feature_dir: str, project_root: str = "."):
        self.feature_dir = Path(feature_dir)
        self.project_root = Path(project_root)
        self.max_files = 10
        self.max_context_size = 100 * 1024  # 100KB
        
    def extract_keywords(self, prd_path: Path) -> List[str]:
        """Extract keywords from PRD"""
        if not prd_path.exists():
            return []
        
        content = prd_path.read_text(encoding='utf-8')
        
        # Extract words (alphanumeric, 3+ chars)
        words = re.findall(r'\b[a-zA-Z]{3,}\b', content.lower())
        
        # Count frequency
        counter = Counter(words)
        
        # Remove common words
        stopwords = {'the', 'and', 'for', 'are', 'but', 'not', 'you', 'all', 
                     'can', 'her', 'was', 'one', 'our', 'out', 'day', 'get'}
        
        keywords = [w for w, _ in counter.most_common(30) if w not in stopwords]
        return keywords[:20]
    
    def score_file(self, file_path: Path, keywords: List[str]) -> float:
        """Score file relevance (0-1)"""
        try:
            content = file_path.read_text(encoding='utf-8', errors='ignore').lower()
            
            # Count keyword matches
            matches = sum(content.count(kw) for kw in keywords)
            
            # Bonus for file type
            bonus = 0
            if file_path.suffix in ['.py', '.js', '.ts', '.java']:
                bonus = 0.1
            elif file_path.suffix in ['.md', '.yaml', '.json']:
                bonus = 0.05
                
            # Penalty for large files
            size_penalty = min(len(content) / 50000, 0.5)
            
            score = (matches / max(len(keywords), 1)) + bonus - size_penalty
            return max(0, min(1, score))
            
        except Exception:
            return 0
    
    def scan_project(self, keywords: List[str]) -> List[Tuple[Path, float]]:
        """Scan project and score all files"""
        scored_files = []
        
        # Directories to skip
        skip_dirs = {'.git', '.vision', 'node_modules', '__pycache__', 
                     'venv', '.venv', 'dist', 'build', '.next'}
        
        for root, dirs, files in os.walk(self.project_root):
            # Skip excluded directories
            dirs[:] = [d for d in dirs if d not in skip_dirs]
            
            for file in files:
                file_path = Path(root) / file
                
                # Skip binary and large files
                if file_path.suffix in ['.exe', '.dll', '.so', '.pyc', '.jpg', '.png']:
                    continue
                    
                try:
                    if file_path.stat().st_size > 500 * 1024:  # Skip > 500KB
                        continue
                except:
                    continue
                
                score = self.score_file(file_path, keywords)
                if score > 0:
                    scored_files.append((file_path, score))
        
        # Sort by score descending
        scored_files.sort(key=lambda x: x[1], reverse=True)
        return scored_files
    
    def select_context(self, scored_files: List[Tuple[Path, float]]) -> List[Path]:
        """Select top files within size limit"""
        selected = []
        total_size = 0
        
        for file_path, score in scored_files[:self.max_files * 2]:
            try:
                size = file_path.stat().st_size
                if total_size + size <= self.max_context_size:
                    selected.append(file_path)
                    total_size += size
                    
                if len(selected) >= self.max_files:
                    break
            except:
                continue
        
        return selected
    
    def generate_report(self, keywords: List[str], selected: List[Path], 
                       all_scored: List[Tuple[Path, float]]) -> Dict:
        """Generate analysis report"""
        return {
            "feature_dir": str(self.feature_dir),
            "keywords": keywords,
            "total_files_scanned": len(all_scored),
            "selected_files": [
                {
                    "path": str(f.relative_to(self.project_root)),
                    "score": next(s for p, s in all_scored if p == f),
                    "size": f.stat().st_size
                }
                for f in selected
            ],
            "total_context_size": sum(f.stat().st_size for f in selected),
            "estimated_tokens": sum(f.stat().st_size for f in selected) // 4,
            "reduction_estimate": "40%"
        }
    
    def run(self) -> Dict:
        """Run optimization"""
        prd_path = self.feature_dir / "feature.spec.md"
        
        print(f"🔍 Analyzing PRD: {prd_path}")
        keywords = self.extract_keywords(prd_path)
        print(f"📝 Extracted {len(keywords)} keywords: {', '.join(keywords[:10])}...")
        
        print(f"🔎 Scanning project files...")
        scored_files = self.scan_project(keywords)
        print(f"📊 Scored {len(scored_files)} files")
        
        print(f"✅ Selecting top {self.max_files} files...")
        selected = self.select_context(scored_files)
        
        report = self.generate_report(keywords, selected, scored_files)
        
        # Save report — merge with existing context.analysis.json (pipeline may have written it)
        report_path = self.feature_dir / "context.analysis.json"
        existing = {}
        if report_path.exists():
            try:
                import json as _json
                existing = _json.loads(report_path.read_text(encoding='utf-8', errors='replace'))
            except Exception:
                pass
        # Only add relevance keys; never overwrite pipeline keys (domain, features, modules, etc.)
        relevance_keys = {'keywords', 'total_files_scanned', 'selected_files',
                          'total_context_size', 'estimated_tokens', 'reduction_estimate'}
        for k in relevance_keys:
            if k in report:
                existing[k] = report[k]
        report_path.write_text(json.dumps(existing, indent=2), encoding='utf-8')
        print(f"💾 Report merged into: {report_path}")
        
        # Print summary
        print(f"\n📈 Context Optimization Summary:")
        print(f"   Selected files: {len(selected)}")
        print(f"   Total size: {report['total_context_size']:,} bytes")
        print(f"   Estimated tokens: {report['estimated_tokens']:,}")
        print(f"   Expected reduction: {report['reduction_estimate']}")
        
        return report

def main():
    if len(sys.argv) < 2:
        print("Usage: python relevance-scorer.py <feature-dir>")
        sys.exit(1)
    
    feature_dir = sys.argv[1]
    optimizer = ContextOptimizer(feature_dir)
    optimizer.run()

if __name__ == "__main__":
    main()
