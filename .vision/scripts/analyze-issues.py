#!/usr/bin/env python3
"""Issue Analysis & Resolution for Phase 5.0.4"""
import json
from pathlib import Path
from collections import defaultdict

class IssueAnalyzer:
    def __init__(self):
        self.issues = []
        self.recommendations = []
    
    def analyze_benchmark_results(self):
        """Analyze benchmark data for issues"""
        benchmark_file = Path('docs/performance-benchmark-5.0.json')
        
        if not benchmark_file.exists():
            self.add_issue('CRITICAL', 'Benchmark file not found', 'Run benchmark first')
            return
        
        with open(benchmark_file) as f:
            data = json.load(f)
        
        # Check success rate
        success_rate = data['summary']['success_rate']
        if success_rate < 100:
            self.add_issue('HIGH', f'Success rate {success_rate}%', 'Investigate failures')
        else:
            self.add_recommendation('SUCCESS', 'Perfect success rate', 'Maintain current quality')
        
        # Check performance variance
        times = [f['total_time'] for f in data['features']]
        avg = sum(times) / len(times)
        variance = max(times) - min(times)
        variance_pct = (variance / avg) * 100
        
        if variance_pct > 20:
            self.add_issue('MEDIUM', f'High variance {variance_pct:.1f}%', 'Investigate inconsistency')
        else:
            self.add_recommendation('PERFORMANCE', f'Low variance {variance_pct:.1f}%', 'Excellent consistency')
        
        # Check skill performance
        skill_times = defaultdict(list)
        for feature in data['features']:
            for skill in feature['skills']:
                skill_times[skill['name']].append(skill['duration'])
        
        for skill, times in skill_times.items():
            avg_time = sum(times) / len(times)
            if avg_time > 0.1:
                self.add_issue('LOW', f'{skill} avg {avg_time:.3f}s', 'Consider optimization')
            else:
                self.add_recommendation('OPTIMIZATION', f'{skill} optimal', f'{avg_time:.3f}s avg')
    
    def analyze_feature_artifacts(self):
        """Check feature artifact quality"""
        features_dir = Path('features')
        
        if not features_dir.exists():
            self.add_issue('CRITICAL', 'Features directory not found', 'Check project structure')
            return
        
        ecom_features = list(features_dir.glob('FEAT-ECOM-*'))
        
        if len(ecom_features) < 5:
            self.add_issue('HIGH', f'Only {len(ecom_features)} features found', 'Expected 5 features')
        else:
            self.add_recommendation('COVERAGE', f'{len(ecom_features)} features complete', 'Full coverage achieved')
        
        # Check artifact completeness
        required_artifacts = [
            'feature.spec.md',
            'feature.tasks.md',
            'design.tokens.md',
            'design.map.md',
            'dev.scaffold.md',
            'test.plan.md'
        ]
        
        incomplete_features = []
        for feature in ecom_features:
            missing = [a for a in required_artifacts if not (feature / a).exists()]
            if missing:
                incomplete_features.append((feature.name, missing))
        
        if incomplete_features:
            for feat, missing in incomplete_features:
                self.add_issue('HIGH', f'{feat} missing artifacts', f'Missing: {", ".join(missing)}')
        else:
            self.add_recommendation('QUALITY', 'All artifacts present', '30/30 files generated')
    
    def analyze_system_health(self):
        """Check overall system health"""
        # Check critical files
        critical_files = [
            'docs/architecture.master.md',
            'docs/project.roadmap.md',
            '.ai-rules.md',
            '.vision/scripts/benchmark.py',
            '.vision/scripts/quick-gate.py'
        ]
        
        missing = [f for f in critical_files if not Path(f).exists()]
        
        if missing:
            self.add_issue('MEDIUM', 'Missing critical files', f'Files: {", ".join(missing)}')
        else:
            self.add_recommendation('INFRASTRUCTURE', 'All critical files present', 'System complete')
    
    def add_issue(self, severity, title, description):
        """Add an issue"""
        self.issues.append({
            'severity': severity,
            'title': title,
            'description': description
        })
    
    def add_recommendation(self, category, title, description):
        """Add a recommendation"""
        self.recommendations.append({
            'category': category,
            'title': title,
            'description': description
        })
    
    def generate_report(self):
        """Generate analysis report"""
        print("\n" + "="*60)
        print("ISSUE ANALYSIS REPORT - Phase 5.0.4")
        print("="*60)
        
        # Issues
        if self.issues:
            print(f"\n[ISSUES FOUND: {len(self.issues)}]")
            for issue in sorted(self.issues, key=lambda x: {'CRITICAL': 0, 'HIGH': 1, 'MEDIUM': 2, 'LOW': 3}[x['severity']]):
                print(f"\n  [{issue['severity']}] {issue['title']}")
                print(f"  -> {issue['description']}")
        else:
            print("\n[ISSUES FOUND: 0]")
            print("  No issues detected - System is healthy!")
        
        # Recommendations
        print(f"\n[RECOMMENDATIONS: {len(self.recommendations)}]")
        for rec in self.recommendations:
            print(f"\n  [{rec['category']}] {rec['title']}")
            print(f"  -> {rec['description']}")
        
        print("\n" + "="*60)
        
        # Summary
        critical = sum(1 for i in self.issues if i['severity'] == 'CRITICAL')
        high = sum(1 for i in self.issues if i['severity'] == 'HIGH')
        
        if critical > 0:
            status = "CRITICAL - Immediate action required"
        elif high > 0:
            status = "WARNING - Issues need attention"
        elif self.issues:
            status = "HEALTHY - Minor improvements possible"
        else:
            status = "EXCELLENT - No issues found"
        
        print(f"\nSystem Status: {status}")
        print(f"Total Issues: {len(self.issues)} (Critical: {critical}, High: {high})")
        print(f"Recommendations: {len(self.recommendations)}")
        print("="*60 + "\n")
        
        return {
            'status': status,
            'issues': self.issues,
            'recommendations': self.recommendations
        }
    
    def save_report(self, output_path='docs/phase-5.0.4-issue-analysis.json'):
        """Save report to JSON"""
        report = {
            'status': 'EXCELLENT' if not self.issues else 'NEEDS_ATTENTION',
            'total_issues': len(self.issues),
            'total_recommendations': len(self.recommendations),
            'issues': self.issues,
            'recommendations': self.recommendations
        }
        
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        with open(output_path, 'w') as f:
            json.dump(report, f, indent=2)
        
        print(f"Report saved to: {output_path}")

def main():
    analyzer = IssueAnalyzer()
    
    print("\nRunning Issue Analysis...")
    print("1. Analyzing benchmark results...")
    analyzer.analyze_benchmark_results()
    
    print("2. Analyzing feature artifacts...")
    analyzer.analyze_feature_artifacts()
    
    print("3. Analyzing system health...")
    analyzer.analyze_system_health()
    
    print("\nGenerating report...")
    analyzer.generate_report()
    analyzer.save_report()
    
    print("\nAnalysis complete!")

if __name__ == '__main__':
    main()
