#!/usr/bin/env python3
"""Performance Benchmark Tool for Vision OS"""
import time
import json
import subprocess
from pathlib import Path
from datetime import datetime

class PerformanceBenchmark:
    def __init__(self):
        self.results = {
            'timestamp': datetime.now().isoformat(),
            'features': [],
            'summary': {}
        }
    
    def measure_skill_execution(self, skill_path, feature_path):
        """Measure single skill execution time"""
        start = time.time()
        try:
            result = subprocess.run(
                ['python', f'{skill_path}/scripts/generate.py', feature_path],
                capture_output=True,
                text=True,
                timeout=60
            )
            duration = time.time() - start
            return {
                'success': result.returncode == 0,
                'duration': round(duration, 3),
                'error': result.stderr if result.returncode != 0 else None
            }
        except Exception as e:
            return {
                'success': False,
                'duration': time.time() - start,
                'error': str(e)
            }
    
    def benchmark_feature(self, feature_name):
        """Benchmark all skills for a feature"""
        feature_path = f'features/{feature_name}'
        skills = [
            'skills/design.tokens',
            'skills/design.map',
            'skills/dev.scaffold',
            'skills/test.plan'
        ]
        
        print(f"\n{'='*60}")
        print(f"Benchmarking: {feature_name}")
        print(f"{'='*60}")
        
        feature_result = {
            'name': feature_name,
            'skills': [],
            'total_time': 0
        }
        
        for skill in skills:
            skill_name = skill.split('/')[-1]
            print(f"  Running {skill_name}...", end=' ')
            
            result = self.measure_skill_execution(skill, feature_path)
            feature_result['skills'].append({
                'name': skill_name,
                **result
            })
            feature_result['total_time'] += result['duration']
            
            status = '[PASS]' if result['success'] else '[FAIL]'
            print(f"{status} {result['duration']}s")
        
        print(f"  Total: {round(feature_result['total_time'], 3)}s")
        self.results['features'].append(feature_result)
        return feature_result
    
    def calculate_summary(self):
        """Calculate benchmark summary statistics"""
        total_features = len(self.results['features'])
        total_time = sum(f['total_time'] for f in self.results['features'])
        avg_time = total_time / total_features if total_features > 0 else 0
        
        skill_times = {}
        for feature in self.results['features']:
            for skill in feature['skills']:
                name = skill['name']
                if name not in skill_times:
                    skill_times[name] = []
                skill_times[name].append(skill['duration'])
        
        skill_averages = {
            name: round(sum(times) / len(times), 3)
            for name, times in skill_times.items()
        }
        
        self.results['summary'] = {
            'total_features': total_features,
            'total_time': round(total_time, 3),
            'avg_time_per_feature': round(avg_time, 3),
            'skill_averages': skill_averages,
            'success_rate': sum(
                1 for f in self.results['features']
                if all(s['success'] for s in f['skills'])
            ) / total_features * 100 if total_features > 0 else 0
        }
    
    def print_summary(self):
        """Print benchmark summary"""
        s = self.results['summary']
        
        print(f"\n{'='*60}")
        print("PERFORMANCE BENCHMARK SUMMARY")
        print(f"{'='*60}")
        print(f"Features Tested: {s['total_features']}")
        print(f"Total Time: {s['total_time']}s")
        print(f"Avg Time/Feature: {s['avg_time_per_feature']}s")
        print(f"Success Rate: {s['success_rate']:.1f}%")
        print(f"\nSkill Performance:")
        for skill, avg in s['skill_averages'].items():
            print(f"  {skill}: {avg}s")
        print(f"{'='*60}\n")
    
    def save_results(self, output_path='docs/performance-benchmark-5.0.json'):
        """Save results to JSON file"""
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        with open(output_path, 'w') as f:
            json.dump(self.results, f, indent=2)
        print(f"Results saved to: {output_path}")

def main():
    features = [
        'FEAT-ECOM-001-product-catalog',
        'FEAT-ECOM-002-shopping-cart',
        'FEAT-ECOM-003-payment-system',
        'FEAT-ECOM-004-user-management',
        'FEAT-ECOM-005-order-processing'
    ]
    
    benchmark = PerformanceBenchmark()
    
    print("\n" + "="*60)
    print("Vision OS Performance Benchmark - Phase 5.0.3")
    print("="*60)
    
    for feature in features:
        benchmark.benchmark_feature(feature)
    
    benchmark.calculate_summary()
    benchmark.print_summary()
    benchmark.save_results()
    
    print("\nBenchmark complete!")

if __name__ == '__main__':
    main()
