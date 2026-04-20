#!/usr/bin/env python3
import json
import os
import sys
from pathlib import Path
from datetime import datetime

def analyze_project_state(current_state):
    """프로젝트 상태 분석"""
    state_map = {
        "initial": {"phase": "planning", "progress": 0},
        "prd_complete": {"phase": "planning", "progress": 20},
        "tasks_complete": {"phase": "design", "progress": 40},
        "design_complete": {"phase": "development", "progress": 60},
        "dev_complete": {"phase": "testing", "progress": 80},
        "test_complete": {"phase": "deployment", "progress": 100}
    }
    return state_map.get(current_state, {"phase": "unknown", "progress": 0})

def get_skill_dependencies():
    """스킬 의존성 매트릭스"""
    return {
        "prd.normalize": [],
        "prd.generate": [],
        "tasks.generate": ["prd.normalize"],
        "design.tokens": ["tasks.generate"],
        "design.generator": ["design.tokens"],
        "design.map": ["design.tokens"],
        "design.i18n": ["design.tokens"],
        "design.validator": ["design.tokens"],
        "dev.scaffold": ["design.map"],
        "dev.scaffold.advanced": ["dev.scaffold"],
        "dev.checklist": ["dev.scaffold"],
        "code.backend": ["dev.scaffold"],
        "code.frontend": ["dev.scaffold"],
        "code.database": ["dev.scaffold"],
        "code.deployment": ["dev.scaffold"],
        "test.plan": ["dev.checklist"],
        "test.unit": ["test.plan"],
        "test.integration": ["test.unit"],
        "security.scan": ["code.backend"],
        "ops.build": ["code.deployment"],
        "ops.health": ["ops.build"],
        "fixups.generate": ["prd.normalize"],
    }

def calculate_priority_scores(available_skills, current_state, quality_report):
    """우선순위 점수 계산"""
    scores = {}
    dependencies = get_skill_dependencies()

    state_skill_boost = {
        "prd_complete":    lambda s: s == "tasks.generate",
        "tasks_complete":  lambda s: s.startswith("design"),
        "design_complete": lambda s: s.startswith("dev") or s.startswith("code"),
        "dev_complete":    lambda s: s.startswith("test") or s == "security.scan",
        "test_complete":   lambda s: s.startswith("ops") or s == "code.deployment",
    }

    for skill in available_skills:
        score = 50  # 기본 점수

        # 상태 기반 점수 조정
        boost_fn = state_skill_boost.get(current_state)
        if boost_fn and boost_fn(skill):
            score += 30

        # 품질 점수 기반 조정
        if quality_report and quality_report.get("decision") == "PROCEED":
            score += 10
        elif quality_report and quality_report.get("decision") == "REVISE":
            score -= 20

        # 의존성 확인 (의존성이 많을수록 점수 감소)
        deps = dependencies.get(skill, [])
        if deps:
            score -= len(deps) * 5

        scores[skill] = max(0, min(100, score))

    return scores

def select_next_skill(priority_scores, constraints):
    """다음 스킬 선택"""
    if not priority_scores:
        return None
    
    # 점수 순으로 정렬
    sorted_skills = sorted(priority_scores.items(), key=lambda x: x[1], reverse=True)
    
    # 제약 조건 확인
    time_limit = constraints.get("time_limit", 600)
    
    for skill, score in sorted_skills:
        # 예상 실행 시간 (스킬별 추정)
        estimated_time = {
            "prd.normalize": 30,
            "prd.generate": 45,
            "tasks.generate": 60,
            "design.tokens": 60,
            "design.generator": 90,
            "design.map": 60,
            "design.i18n": 30,
            "design.validator": 30,
            "dev.scaffold": 120,
            "dev.scaffold.advanced": 150,
            "dev.checklist": 45,
            "code.backend": 180,
            "code.frontend": 120,
            "code.database": 90,
            "code.deployment": 60,
            "test.plan": 90,
            "test.unit": 120,
            "test.integration": 150,
            "security.scan": 60,
            "ops.build": 120,
            "ops.health": 30,
            "fixups.generate": 45,
        }.get(skill, 120)
        
        if estimated_time <= time_limit:
            return {
                "skill": skill,
                "score": score,
                "estimated_time": estimated_time,
                "confidence": min(0.95, score / 100)
            }
    
    return None

def generate_workflow_plan(selected_skill, available_skills, priority_scores):
    """워크플로우 계획 생성"""
    if not selected_skill:
        return "No suitable skill found for current state"
    
    plan = f"""# Workflow Plan

## Next Action
**Selected Skill:** {selected_skill['skill']}
**Confidence:** {selected_skill['confidence']:.2f}
**Estimated Time:** {selected_skill['estimated_time']}s

## Reasoning
- Priority Score: {selected_skill['score']}/100
- Best match for current project state
- Meets time and resource constraints

## Alternative Options
"""
    
    # 대안 옵션 추가
    sorted_skills = sorted(priority_scores.items(), key=lambda x: x[1], reverse=True)
    for skill, score in sorted_skills[1:4]:  # 상위 3개 대안
        plan += f"- {skill}: {score}/100\n"
    
    return plan

def main():
    # 입력 파라미터
    current_state = os.getenv('CURRENT_STATE', 'prd_complete')
    available_skills = os.getenv('AVAILABLE_SKILLS', 'tasks.generate,design.tokens,dev.scaffold').split(',')
    quality_score = int(os.getenv('QUALITY_SCORE', '85'))
    time_limit = int(os.getenv('TIME_LIMIT', '300'))
    
    # 품질 리포트 시뮬레이션
    quality_report = {
        "score": quality_score,
        "decision": "PROCEED" if quality_score >= 75 else "REVISE"
    }
    
    # 제약 조건
    constraints = {
        "time_limit": time_limit,
        "parallel": False
    }
    
    # 프로젝트 상태 분석
    state_info = analyze_project_state(current_state)
    
    # 우선순위 점수 계산
    priority_scores = calculate_priority_scores(available_skills, current_state, quality_report)
    
    # 다음 스킬 선택
    selected_skill = select_next_skill(priority_scores, constraints)
    
    # 워크플로우 계획 생성
    workflow_plan = generate_workflow_plan(selected_skill, available_skills, priority_scores)
    
    # 결과 구조화
    next_action = {
        "decision_id": f"decision_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
        "current_state": current_state,
        "state_info": state_info,
        "selected_skill": selected_skill['skill'] if selected_skill else None,
        "confidence": selected_skill['confidence'] if selected_skill else 0,
        "estimated_time": selected_skill['estimated_time'] if selected_skill else 0,
        "reason": f"State: {current_state}, Quality: {quality_score}",
        "constraints_applied": constraints,
        "decided_at": datetime.now().isoformat()
    }
    
    priority_matrix = {
        "skills_evaluated": len(available_skills),
        "priority_scores": priority_scores,
        "selection_criteria": {
            "state_weight": 0.4,
            "quality_weight": 0.3,
            "dependency_weight": 0.2,
            "time_weight": 0.1
        },
        "generated_at": datetime.now().isoformat()
    }
    
    feature_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd()

    # 출력 파일 저장
    (feature_dir / 'next_action.json').write_text(
        json.dumps(next_action, indent=2, ensure_ascii=False), encoding='utf-8')
    (feature_dir / 'workflow_plan.md').write_text(workflow_plan, encoding='utf-8')
    (feature_dir / 'priority_matrix.json').write_text(
        json.dumps(priority_matrix, indent=2, ensure_ascii=False), encoding='utf-8')
    
    print(f"Next skill decided: {selected_skill['skill'] if selected_skill else 'None'}")
    print(f"Confidence: {selected_skill['confidence']:.2f}" if selected_skill else "No suitable skill")
    print(f"Skills evaluated: {len(available_skills)}")

if __name__ == "__main__":
    main()