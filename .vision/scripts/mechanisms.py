#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Core Mechanisms for World-Class Pipeline
5가지 핵심 메커니즘
"""

import json
from pathlib import Path
from typing import Dict, List, Any
from datetime import datetime


class QualityGate:
    """실시간 품질 게이트"""
    
    def __init__(self):
        self.checks = []
    
    def check_realtime(self, content: str, content_type: str) -> List[Dict]:
        """실시간 품질 체크"""
        issues = []
        
        if content_type == 'code':
            issues.extend(self._check_code(content))
        elif content_type == 'prd':
            issues.extend(self._check_prd(content))
        
        return issues
    
    def _check_code(self, code: str) -> List[Dict]:
        """코드 실시간 체크"""
        issues = []
        
        if 'eval(' in code:
            issues.append({'type': 'security', 'severity': 'high', 'msg': 'eval() detected'})
        
        if 'password = "' in code:
            issues.append({'type': 'security', 'severity': 'high', 'msg': 'hardcoded password'})
        
        if code.count('\n') > 1000:
            issues.append({'type': 'quality', 'severity': 'medium', 'msg': 'file too long'})
        
        return issues
    
    def _check_prd(self, prd: str) -> List[Dict]:
        """PRD 실시간 체크"""
        issues = []
        
        if 'ROI' not in prd:
            issues.append({'type': 'business', 'severity': 'high', 'msg': 'missing ROI'})
        
        if len(prd) < 500:
            issues.append({'type': 'completeness', 'severity': 'medium', 'msg': 'PRD too short'})
        
        return issues


class SmartRollback:
    """스마트 롤백 시스템"""
    
    def __init__(self, feature_dir: Path):
        self.feature_dir = feature_dir
        self.snapshots_dir = feature_dir / '.snapshots'
        self.snapshots_dir.mkdir(exist_ok=True)
        self.snapshots = []
    
    def create_snapshot(self, stage: str) -> str:
        """스냅샷 생성 (파일 내용 포함)"""
        snapshot_id = f"{stage}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        snapshot_path = self.snapshots_dir / snapshot_id
        snapshot_path.mkdir(exist_ok=True)
        
        snapshot_data = {
            'id': snapshot_id,
            'stage': stage,
            'timestamp': datetime.now().isoformat(),
            'files': self._collect_files()
        }
        
        (snapshot_path / 'snapshot.json').write_text(json.dumps(snapshot_data, indent=2), encoding='utf-8')
        self.snapshots.append(snapshot_id)
        
        return snapshot_id
    
    def rollback(self, snapshot_id: str) -> bool:
        """롤백 실행 — 파일 내용 실제 복원"""
        snapshot_path = self.snapshots_dir / snapshot_id
        
        if not snapshot_path.exists():
            return False
        
        snapshot_data = json.loads((snapshot_path / 'snapshot.json').read_text(encoding='utf-8', errors='replace'))
        
        for file_info in snapshot_data['files']:
            target = self.feature_dir / file_info['path']
            content = file_info.get('content')
            if content is not None:
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text(content, encoding='utf-8', errors='replace')
        
        print(f"  [ROLLBACK] Restored to {snapshot_id}")
        return True
    
    def _collect_files(self) -> List[Dict]:
        """현재 파일 상태 수집 (내용 포함, 바이너리 제외)"""
        files = []
        skip_exts = {'.pyc', '.db', '.sqlite', '.png', '.jpg', '.mp4', '.zip'}
        
        for file_path in self.feature_dir.rglob('*'):
            if not file_path.is_file():
                continue
            if '.snapshots' in str(file_path):
                continue
            if file_path.suffix in skip_exts:
                continue
            if file_path.stat().st_size > 500_000:  # 500KB 초과 스킵
                continue
            try:
                content = file_path.read_text(encoding='utf-8', errors='ignore')
                files.append({
                    'path': str(file_path.relative_to(self.feature_dir)),
                    'content': content
                })
            except Exception:
                pass
        
        return files


class ProgressiveImprovement:
    """점진적 개선 시스템"""
    
    def __init__(self):
        self.milestones = [60, 70, 80, 90, 95, 100]
        self.current_milestone = 0
    
    def get_next_target(self, current_score: float) -> int:
        """다음 목표 점수"""
        for milestone in self.milestones:
            if current_score < milestone:
                return milestone
        return 100
    
    def is_milestone_reached(self, score: float, target: int) -> bool:
        """마일스톤 달성 여부"""
        return score >= target
    
    def celebrate_milestone(self, milestone: int):
        """마일스톤 축하"""
        print(f"\n  [SUCCESS] Milestone {milestone} achieved!")
        
        if milestone == 100:
            print("  [WORLD-CLASS] 100 points complete!")


class ExplainableAI:
    """설명 가능한 AI"""
    
    def __init__(self):
        self.explanations = {
            'missing_roi': {
                'issue': 'ROI 정보 없음',
                'impact': 9,
                'fix': 'Business Value 섹션에 ROI 추가',
                'rationale': '투자 대비 수익을 명확히 해야 의사결정 가능',
                'best_practice': '5-year ROI 450% 이상 목표'
            },
            'hardcoded_password': {
                'issue': '비밀번호 하드코딩',
                'impact': 10,
                'fix': 'os.getenv()로 환경변수 사용',
                'rationale': '보안 취약점, 코드 노출 시 위험',
                'best_practice': '모든 비밀 정보는 환경변수 또는 Vault 사용'
            },
            'no_tests': {
                'issue': '테스트 코드 없음',
                'impact': 8,
                'fix': 'pytest 기반 테스트 작성',
                'rationale': '버그 조기 발견, 리팩토링 안전성',
                'best_practice': '100% 커버리지 목표'
            }
        }
    
    def explain(self, issue_type: str) -> Dict:
        """이슈 설명"""
        return self.explanations.get(issue_type, {
            'issue': issue_type,
            'impact': 5,
            'fix': 'Manual fix required',
            'rationale': 'Unknown issue',
            'best_practice': 'Follow best practices'
        })
    
    def print_explanation(self, issue_type: str):
        """설명 출력"""
        exp = self.explain(issue_type)
        
        print(f"""
  [INFO] Issue: {exp['issue']}
  [IMPACT] {exp['impact']}/10
  [FIX] {exp['fix']}
  [WHY] {exp['rationale']}
  [BEST PRACTICE] {exp['best_practice']}
        """)


class BenchmarkSystem:
    """벤치마크 시스템 — 실측 기준"""
    
    def __init__(self):
        # 실측 기준: test=pass율%, performance=응답ms, security=취약점수, deployment=기동여부
        self.benchmarks = {
            'startup':     {'test': 50,  'performance': 200, 'security': 70,  'deployment': False},
            'scale_up':    {'test': 70,  'performance': 100, 'security': 80,  'deployment': False},
            'enterprise':  {'test': 85,  'performance': 100, 'security': 90,  'deployment': True},
            'faang':       {'test': 95,  'performance': 50,  'security': 95,  'deployment': True},
            'world_class': {'test': 100, 'performance': 50,  'security': 100, 'deployment': True},
        }
    
    def print_comparison(self, my_scores: Dict):
        """비교 결과 출력"""
        print("\n  [BENCHMARK] Comparison (evidence-based):")
        for level, data in self.compare(my_scores).items():
            status = "[PASS]" if data['meets'] else "[PENDING]"
            print(f"  {status} {level.upper()}: {data['status']}")

    def compare(self, my_scores: Dict) -> Dict:
        """벤치마크 비교 — 실측값 기반"""
        result = {}
        for level, targets in self.benchmarks.items():
            gaps = []
            for key, target in targets.items():
                if key == 'deployment':
                    if target and not my_scores.get('deployment', False):
                        gaps.append(1)
                elif key == 'performance':
                    # response_ms: lower is better
                    actual = my_scores.get('response_ms')
                    if actual is None or not isinstance(actual, (int, float)) or actual > target:
                        gaps.append(1)
                else:
                    actual = my_scores.get(key, 0)
                    if actual < target:
                        gaps.append(target - actual)
            meets = len(gaps) == 0
            result[level] = {
                'meets': meets,
                'gap': sum(gaps),
                'status': 'PASSED' if meets else f'{sum(gaps):.1f} gap'
            }
        return result

    def _meets_level(self, my_scores: dict, target_scores: dict) -> bool:
        """Check if scores meet target level."""
        for key, target in target_scores.items():
            if key == 'deployment':
                if target and not my_scores.get('deployment', False):
                    return False
            elif key == 'performance':
                actual = my_scores.get('response_ms')
                if actual is None or not isinstance(actual, (int, float)) or actual > target:
                    return False
            else:
                if my_scores.get(key, 0) < target:
                    return False
        return True

    def _calculate_gap(self, my_scores: dict, target_scores: dict) -> float:
        """Calculate total gap from target."""
        gaps = []
        for key, target in target_scores.items():
            if key == 'deployment':
                if target and not my_scores.get('deployment', False):
                    gaps.append(1)
            elif key == 'performance':
                actual = my_scores.get('response_ms')
                if actual is None or not isinstance(actual, (int, float)) or actual > target:
                    gaps.append(1)
            else:
                diff = target - my_scores.get(key, 0)
                if diff > 0:
                    gaps.append(diff)
        return sum(gaps) / len(gaps) if gaps else 0
