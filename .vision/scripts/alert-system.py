#!/usr/bin/env python3
"""Performance Alert System for Vision OS"""
import json
from pathlib import Path
from datetime import datetime
from dataclasses import dataclass
from typing import List, Dict

@dataclass
class Alert:
    level: str  # CRITICAL, WARNING, INFO
    category: str
    metric: str
    current_value: float
    threshold: float
    message: str
    remediation: List[str]
    timestamp: str = None
    
    def __post_init__(self):
        if not self.timestamp:
            self.timestamp = datetime.now().isoformat()

class AlertSystem:
    def __init__(self):
        self.alerts = []
        self.thresholds = {
            'feature_time_critical': 5.0,
            'feature_time_warning': 3.0,
            'skill_time_critical': 1.0,
            'skill_time_warning': 0.5,
            'success_rate_critical': 90.0,
            'success_rate_warning': 95.0,
            'variance_critical': 50.0,
            'variance_warning': 30.0
        }
        self.remediation_db = self._build_remediation_db()
    
    def _build_remediation_db(self):
        """Build remediation suggestions database"""
        return {
            'feature_time_slow': [
                'Check for resource contention',
                'Review skill execution order',
                'Consider parallel execution',
                'Profile slow skills',
                'Check disk I/O performance'
            ],
            'skill_time_slow': [
                'Optimize skill implementation',
                'Review file I/O operations',
                'Check for unnecessary processing',
                'Consider caching strategies',
                'Profile skill execution'
            ],
            'success_rate_low': [
                'Review recent failures',
                'Check input data quality',
                'Verify skill dependencies',
                'Review error logs',
                'Run diagnostic tests'
            ],
            'variance_high': [
                'Investigate inconsistent inputs',
                'Check system resource availability',
                'Review skill stability',
                'Monitor external dependencies',
                'Analyze outlier cases'
            ]
        }
    
    def check_performance_metrics(self, metrics: Dict):
        """Check metrics and generate alerts"""
        self.alerts = []
        
        # Check feature time
        if 'feature_time' in metrics:
            avg_time = metrics['feature_time']['avg']
            
            if avg_time > self.thresholds['feature_time_critical']:
                self.alerts.append(Alert(
                    level='CRITICAL',
                    category='Performance',
                    metric='Feature Generation Time',
                    current_value=avg_time,
                    threshold=self.thresholds['feature_time_critical'],
                    message=f'Feature generation critically slow: {avg_time:.3f}s',
                    remediation=self.remediation_db['feature_time_slow']
                ))
            elif avg_time > self.thresholds['feature_time_warning']:
                self.alerts.append(Alert(
                    level='WARNING',
                    category='Performance',
                    metric='Feature Generation Time',
                    current_value=avg_time,
                    threshold=self.thresholds['feature_time_warning'],
                    message=f'Feature generation slower than expected: {avg_time:.3f}s',
                    remediation=self.remediation_db['feature_time_slow'][:3]
                ))
        
        # Check skill times
        if 'skills' in metrics:
            for skill, data in metrics['skills'].items():
                avg_time = data['avg']
                
                if avg_time > self.thresholds['skill_time_critical']:
                    self.alerts.append(Alert(
                        level='CRITICAL',
                        category='Performance',
                        metric=f'Skill: {skill}',
                        current_value=avg_time,
                        threshold=self.thresholds['skill_time_critical'],
                        message=f'{skill} critically slow: {avg_time:.3f}s',
                        remediation=self.remediation_db['skill_time_slow']
                    ))
                elif avg_time > self.thresholds['skill_time_warning']:
                    self.alerts.append(Alert(
                        level='INFO',
                        category='Performance',
                        metric=f'Skill: {skill}',
                        current_value=avg_time,
                        threshold=self.thresholds['skill_time_warning'],
                        message=f'{skill} slower than optimal: {avg_time:.3f}s',
                        remediation=self.remediation_db['skill_time_slow'][:2]
                    ))
        
        # Check success rate
        if 'success_rate' in metrics:
            success_rate = metrics['success_rate']
            
            if success_rate < self.thresholds['success_rate_critical']:
                self.alerts.append(Alert(
                    level='CRITICAL',
                    category='Quality',
                    metric='Success Rate',
                    current_value=success_rate,
                    threshold=self.thresholds['success_rate_critical'],
                    message=f'Success rate critically low: {success_rate:.1f}%',
                    remediation=self.remediation_db['success_rate_low']
                ))
            elif success_rate < self.thresholds['success_rate_warning']:
                self.alerts.append(Alert(
                    level='WARNING',
                    category='Quality',
                    metric='Success Rate',
                    current_value=success_rate,
                    threshold=self.thresholds['success_rate_warning'],
                    message=f'Success rate below target: {success_rate:.1f}%',
                    remediation=self.remediation_db['success_rate_low'][:3]
                ))
        
        return self.alerts
    
    def generate_alert_report(self):
        """Generate alert report"""
        print("\n" + "="*70)
        print(" "*20 + "PERFORMANCE ALERT REPORT")
        print("="*70)
        print(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"Total Alerts: {len(self.alerts)}")
        print("="*70)
        
        if not self.alerts:
            print("\n[STATUS: ALL CLEAR]")
            print("  No alerts detected - System operating normally")
            print("  All metrics within acceptable thresholds")
        else:
            # Group by level
            critical = [a for a in self.alerts if a.level == 'CRITICAL']
            warning = [a for a in self.alerts if a.level == 'WARNING']
            info = [a for a in self.alerts if a.level == 'INFO']
            
            if critical:
                print(f"\n[CRITICAL ALERTS: {len(critical)}]")
                for alert in critical:
                    self._print_alert(alert)
            
            if warning:
                print(f"\n[WARNING ALERTS: {len(warning)}]")
                for alert in warning:
                    self._print_alert(alert)
            
            if info:
                print(f"\n[INFO ALERTS: {len(info)}]")
                for alert in info:
                    self._print_alert(alert)
        
        print("="*70 + "\n")
    
    def _print_alert(self, alert: Alert):
        """Print single alert"""
        print(f"\n  [{alert.level}] {alert.metric}")
        print(f"  Category: {alert.category}")
        print(f"  Current: {alert.current_value:.3f} | Threshold: {alert.threshold:.3f}")
        print(f"  Message: {alert.message}")
        print(f"  Remediation Steps:")
        for i, step in enumerate(alert.remediation, 1):
            print(f"    {i}. {step}")
    
    def save_alerts(self, output_path='docs/performance-alerts.json'):
        """Save alerts to JSON"""
        alerts_data = {
            'timestamp': datetime.now().isoformat(),
            'total_alerts': len(self.alerts),
            'critical': len([a for a in self.alerts if a.level == 'CRITICAL']),
            'warning': len([a for a in self.alerts if a.level == 'WARNING']),
            'info': len([a for a in self.alerts if a.level == 'INFO']),
            'alerts': [
                {
                    'level': a.level,
                    'category': a.category,
                    'metric': a.metric,
                    'current_value': a.current_value,
                    'threshold': a.threshold,
                    'message': a.message,
                    'remediation': a.remediation,
                    'timestamp': a.timestamp
                }
                for a in self.alerts
            ]
        }
        
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        with open(output_path, 'w') as f:
            json.dump(alerts_data, f, indent=2)
        
        return output_path
    
    def get_alert_summary(self):
        """Get alert summary"""
        return {
            'total': len(self.alerts),
            'critical': len([a for a in self.alerts if a.level == 'CRITICAL']),
            'warning': len([a for a in self.alerts if a.level == 'WARNING']),
            'info': len([a for a in self.alerts if a.level == 'INFO']),
            'status': 'CRITICAL' if any(a.level == 'CRITICAL' for a in self.alerts) else
                     'WARNING' if any(a.level == 'WARNING' for a in self.alerts) else
                     'INFO' if self.alerts else 'ALL_CLEAR'
        }

def load_dashboard_metrics():
    """Load metrics from dashboard snapshot"""
    snapshot_file = Path('docs/dashboard-snapshot.json')
    
    if not snapshot_file.exists():
        return None
    
    with open(snapshot_file) as f:
        data = json.load(f)
        return data.get('statistics', {})

def main():
    print("\nInitializing Alert System...")
    
    alert_system = AlertSystem()
    
    print("Loading performance metrics...")
    metrics = load_dashboard_metrics()
    
    if not metrics:
        print("No metrics found. Run dashboard first.")
        return
    
    print("Checking for alerts...")
    alerts = alert_system.check_performance_metrics(metrics)
    
    print(f"Found {len(alerts)} alert(s)")
    
    alert_system.generate_alert_report()
    
    output = alert_system.save_alerts()
    print(f"Alerts saved to: {output}")
    
    summary = alert_system.get_alert_summary()
    print(f"\nAlert Summary: {summary['status']}")
    print(f"  Critical: {summary['critical']}")
    print(f"  Warning: {summary['warning']}")
    print(f"  Info: {summary['info']}")
    
    print("\nAlert system check complete!")

if __name__ == '__main__':
    main()
