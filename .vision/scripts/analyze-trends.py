#!/usr/bin/env python3
"""Performance Trend Analyzer for Vision OS"""
import json
from pathlib import Path
from datetime import datetime

class TrendAnalyzer:
    def __init__(self):
        self.trends = {}
    
    def analyze_benchmark_history(self):
        """Analyze benchmark data for trends"""
        benchmark_file = Path('docs/performance-benchmark-5.0.json')
        
        if not benchmark_file.exists():
            return None
        
        with open(benchmark_file) as f:
            data = json.load(f)
        
        # Feature time trends
        feature_times = [f['total_time'] for f in data['features']]
        self.trends['feature_time'] = {
            'values': feature_times,
            'trend': self._calculate_trend(feature_times),
            'avg': sum(feature_times) / len(feature_times),
            'improvement': self._calculate_improvement(feature_times)
        }
        
        # Skill time trends
        skill_data = {}
        for feature in data['features']:
            for skill in feature['skills']:
                name = skill['name']
                if name not in skill_data:
                    skill_data[name] = []
                skill_data[name].append(skill['duration'])
        
        self.trends['skills'] = {}
        for skill, times in skill_data.items():
            self.trends['skills'][skill] = {
                'values': times,
                'trend': self._calculate_trend(times),
                'avg': sum(times) / len(times)
            }
        
        return self.trends
    
    def _calculate_trend(self, values):
        """Calculate trend direction"""
        if len(values) < 2:
            return 'STABLE'
        
        first_half = sum(values[:len(values)//2]) / (len(values)//2)
        second_half = sum(values[len(values)//2:]) / (len(values) - len(values)//2)
        
        diff_pct = ((second_half - first_half) / first_half) * 100
        
        if diff_pct > 10:
            return 'DEGRADING'
        elif diff_pct < -10:
            return 'IMPROVING'
        else:
            return 'STABLE'
    
    def _calculate_improvement(self, values):
        """Calculate improvement percentage"""
        if len(values) < 2:
            return 0.0
        
        first = values[0]
        last = values[-1]
        
        return ((first - last) / first) * 100
    
    def generate_report(self):
        """Generate trend analysis report"""
        print("\n" + "="*60)
        print("PERFORMANCE TREND ANALYSIS")
        print("="*60)
        
        if not self.trends:
            print("\nNo trend data available")
            return
        
        # Feature time trends
        if 'feature_time' in self.trends:
            ft = self.trends['feature_time']
            print(f"\n[FEATURE TIME TRENDS]")
            print(f"  Average: {ft['avg']:.3f}s")
            print(f"  Trend: {ft['trend']}")
            print(f"  Improvement: {ft['improvement']:.1f}%")
            
            # Visual trend
            self._print_sparkline(ft['values'], "Feature Times")
        
        # Skill trends
        if 'skills' in self.trends:
            print(f"\n[SKILL TRENDS]")
            for skill, data in sorted(self.trends['skills'].items()):
                trend_symbol = {
                    'IMPROVING': 'DOWN',
                    'DEGRADING': 'UP',
                    'STABLE': 'FLAT'
                }.get(data['trend'], '?')
                
                print(f"  {skill:20s} {data['avg']:.3f}s  {trend_symbol} {data['trend']}")
        
        print("="*60 + "\n")
    
    def _print_sparkline(self, values, label):
        """Print simple ASCII sparkline"""
        if not values:
            return
        
        min_val = min(values)
        max_val = max(values)
        range_val = max_val - min_val
        
        if range_val == 0:
            normalized = [0.5] * len(values)
        else:
            normalized = [(v - min_val) / range_val for v in values]
        
        # Use ASCII characters for Windows compatibility
        chars = ' .-=+*#'
        sparkline = ''.join(chars[int(n * (len(chars) - 1))] for n in normalized)
        
        print(f"  {label}: [{sparkline}]")
        print(f"  Range: {min_val:.3f}s - {max_val:.3f}s")
    
    def save_trends(self, output_path='docs/performance-trends.json'):
        """Save trend analysis"""
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        with open(output_path, 'w') as f:
            json.dump({
                'timestamp': datetime.now().isoformat(),
                'trends': self.trends
            }, f, indent=2)
        
        return output_path

def main():
    print("\nAnalyzing performance trends...")
    
    analyzer = TrendAnalyzer()
    trends = analyzer.analyze_benchmark_history()
    
    if trends:
        analyzer.generate_report()
        
        output = analyzer.save_trends()
        print(f"Trends saved to: {output}")
    else:
        print("No benchmark data found")
    
    print("\nTrend analysis complete!")

if __name__ == '__main__':
    main()
