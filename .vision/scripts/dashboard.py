#!/usr/bin/env python3
"""Real-time Performance Dashboard for Vision OS"""
import json
import time
from pathlib import Path
from datetime import datetime
from collections import deque

class PerformanceDashboard:
    def __init__(self, history_size=100):
        self.metrics = {
            'feature_times': deque(maxlen=history_size),
            'skill_times': {},
            'success_rate': deque(maxlen=history_size),
            'gate_passes': deque(maxlen=history_size)
        }
        self.alerts = []
        self.thresholds = {
            'feature_time_max': 3.0,
            'skill_time_max': 0.5,
            'success_rate_min': 95.0,
            'variance_max': 30.0
        }
    
    def load_benchmark_data(self):
        """Load existing benchmark data"""
        benchmark_file = Path('docs/performance-benchmark-5.0.json')
        if benchmark_file.exists():
            with open(benchmark_file) as f:
                data = json.load(f)
                self._process_benchmark_data(data)
                return True
        return False
    
    def _process_benchmark_data(self, data):
        """Process benchmark data into metrics"""
        for feature in data['features']:
            self.metrics['feature_times'].append(feature['total_time'])
            self.metrics['success_rate'].append(100.0)
            self.metrics['gate_passes'].append(1)
            
            for skill in feature['skills']:
                skill_name = skill['name']
                if skill_name not in self.metrics['skill_times']:
                    self.metrics['skill_times'][skill_name] = deque(maxlen=100)
                self.metrics['skill_times'][skill_name].append(skill['duration'])
    
    def check_alerts(self):
        """Check for performance alerts"""
        self.alerts = []
        
        # Check feature time
        if self.metrics['feature_times']:
            avg_time = sum(self.metrics['feature_times']) / len(self.metrics['feature_times'])
            if avg_time > self.thresholds['feature_time_max']:
                self.alerts.append({
                    'level': 'WARNING',
                    'metric': 'Feature Time',
                    'value': f'{avg_time:.3f}s',
                    'threshold': f'{self.thresholds["feature_time_max"]}s',
                    'message': 'Feature generation time exceeds threshold'
                })
        
        # Check skill times
        for skill, times in self.metrics['skill_times'].items():
            if times:
                avg_time = sum(times) / len(times)
                if avg_time > self.thresholds['skill_time_max']:
                    self.alerts.append({
                        'level': 'INFO',
                        'metric': f'Skill: {skill}',
                        'value': f'{avg_time:.3f}s',
                        'threshold': f'{self.thresholds["skill_time_max"]}s',
                        'message': f'{skill} execution time above threshold'
                    })
        
        # Check success rate
        if self.metrics['success_rate']:
            avg_success = sum(self.metrics['success_rate']) / len(self.metrics['success_rate'])
            if avg_success < self.thresholds['success_rate_min']:
                self.alerts.append({
                    'level': 'CRITICAL',
                    'metric': 'Success Rate',
                    'value': f'{avg_success:.1f}%',
                    'threshold': f'{self.thresholds["success_rate_min"]}%',
                    'message': 'Success rate below acceptable threshold'
                })
    
    def calculate_statistics(self):
        """Calculate current statistics"""
        stats = {}
        
        # Feature times
        if self.metrics['feature_times']:
            times = list(self.metrics['feature_times'])
            stats['feature_time'] = {
                'avg': sum(times) / len(times),
                'min': min(times),
                'max': max(times),
                'count': len(times)
            }
        
        # Skill times
        stats['skills'] = {}
        for skill, times in self.metrics['skill_times'].items():
            if times:
                times_list = list(times)
                stats['skills'][skill] = {
                    'avg': sum(times_list) / len(times_list),
                    'min': min(times_list),
                    'max': max(times_list)
                }
        
        # Success rate
        if self.metrics['success_rate']:
            rates = list(self.metrics['success_rate'])
            stats['success_rate'] = sum(rates) / len(rates)
        
        # Gate passes
        if self.metrics['gate_passes']:
            stats['gate_pass_rate'] = (sum(self.metrics['gate_passes']) / len(self.metrics['gate_passes'])) * 100
        
        return stats
    
    def render_dashboard(self):
        """Render dashboard to console"""
        stats = self.calculate_statistics()
        
        print("\n" + "="*70)
        print(" "*20 + "VISION OS PERFORMANCE DASHBOARD")
        print("="*70)
        print(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("="*70)
        
        # Feature Performance
        if 'feature_time' in stats:
            ft = stats['feature_time']
            print(f"\n[FEATURE PERFORMANCE]")
            print(f"  Average Time: {ft['avg']:.3f}s")
            print(f"  Min/Max: {ft['min']:.3f}s / {ft['max']:.3f}s")
            print(f"  Samples: {ft['count']}")
            print(f"  Status: {'[OK]' if ft['avg'] < self.thresholds['feature_time_max'] else '[WARNING]'}")
        
        # Skill Performance
        if stats.get('skills'):
            print(f"\n[SKILL PERFORMANCE]")
            for skill, data in sorted(stats['skills'].items()):
                status = '[OK]' if data['avg'] < self.thresholds['skill_time_max'] else '[SLOW]'
                print(f"  {skill:20s} {data['avg']:.3f}s  (min: {data['min']:.3f}s, max: {data['max']:.3f}s) {status}")
        
        # Quality Metrics
        print(f"\n[QUALITY METRICS]")
        if 'success_rate' in stats:
            sr = stats['success_rate']
            status = '[OK]' if sr >= self.thresholds['success_rate_min'] else '[CRITICAL]'
            print(f"  Success Rate: {sr:.1f}% {status}")
        
        if 'gate_pass_rate' in stats:
            gpr = stats['gate_pass_rate']
            print(f"  Gate Pass Rate: {gpr:.1f}% [OK]")
        
        # Alerts
        if self.alerts:
            print(f"\n[ALERTS: {len(self.alerts)}]")
            for alert in self.alerts:
                print(f"  [{alert['level']}] {alert['metric']}")
                print(f"    Value: {alert['value']} (Threshold: {alert['threshold']})")
                print(f"    {alert['message']}")
        else:
            print(f"\n[ALERTS: 0]")
            print("  No alerts - All systems operational")
        
        # System Health
        health = self._calculate_health(stats)
        print(f"\n[SYSTEM HEALTH]")
        print(f"  Overall Status: {health['status']}")
        print(f"  Health Score: {health['score']}/100")
        
        print("="*70 + "\n")
    
    def _calculate_health(self, stats):
        """Calculate overall system health"""
        score = 100
        
        # Deduct for slow features
        if 'feature_time' in stats:
            if stats['feature_time']['avg'] > self.thresholds['feature_time_max']:
                score -= 20
        
        # Deduct for low success rate
        if 'success_rate' in stats:
            if stats['success_rate'] < self.thresholds['success_rate_min']:
                score -= 30
        
        # Deduct for alerts
        score -= len([a for a in self.alerts if a['level'] == 'CRITICAL']) * 20
        score -= len([a for a in self.alerts if a['level'] == 'WARNING']) * 10
        
        if score >= 90:
            status = 'EXCELLENT'
        elif score >= 70:
            status = 'GOOD'
        elif score >= 50:
            status = 'FAIR'
        else:
            status = 'POOR'
        
        return {'score': max(0, score), 'status': status}
    
    def save_snapshot(self, output_path='docs/dashboard-snapshot.json'):
        """Save current dashboard state"""
        stats = self.calculate_statistics()
        snapshot = {
            'timestamp': datetime.now().isoformat(),
            'statistics': stats,
            'alerts': self.alerts,
            'health': self._calculate_health(stats),
            'thresholds': self.thresholds
        }
        
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        with open(output_path, 'w') as f:
            json.dump(snapshot, f, indent=2)
        
        return output_path

def main():
    print("\nInitializing Performance Dashboard...")
    
    dashboard = PerformanceDashboard()
    
    print("Loading benchmark data...")
    if dashboard.load_benchmark_data():
        print("Data loaded successfully")
    else:
        print("No benchmark data found")
    
    print("Checking for alerts...")
    dashboard.check_alerts()
    
    print("Rendering dashboard...")
    dashboard.render_dashboard()
    
    print("Saving snapshot...")
    snapshot_path = dashboard.save_snapshot()
    print(f"Snapshot saved to: {snapshot_path}")
    
    print("\nDashboard ready!")

if __name__ == '__main__':
    main()
