#!/usr/bin/env python3
import json
import os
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
        "gen.tasks": ["prd.normalize"],
        "design.tokens": ["gen.tasks"],
        "design.map": ["design.tokens"],
        "dev.scaffold": ["design.map"],
        "dev.checklist": ["dev.scaffold"],
        "test.plan": ["dev.checklist"]
    }

def calculate_priority_scores(available_skills, current_state, quality_report):
    """우선순위 점수 계산"""
    scores = {}
    dependencies = get_skill_dependencies()
    
    for skill in available_skills:
        score = 50  # 기본 점수
        
        # 상태 기반 점수 조정
        if current_state == "prd_complete" and skill == "gen.tasks":
            score += 30
        elif current_state == "tasks_complete" and skill.startswith("design"):
            score += 25
        elif current_state == "design_complete" and skill.startswith("dev"):
            score += 25
        elif current_state == "dev_complete" and skill.startswith("test"):
            score += 25
        
        # 품질 점수 기반 조정
        if quality_report and quality_report.get("decision") == "PROCEED":
            score += 10
        elif quality_report and quality_report.get("decision") == "REVISE":
            score -= 20
        
        # 의존성 확인
        deps = dependencies.get(skill, [])
        if deps:
            score -= len(deps) * 5  # 의존성이 많을수록 점수 감소
        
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
            "prd.normalize": 60,
            "gen.tasks": 120,
            "design.tokens": 90,
            "design.map": 100,
            "dev.scaffold": 180,
            "dev.checklist": 80,
            "test.plan": 150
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
    available_skills = os.getenv('AVAILABLE_SKILLS', 'gen.tasks,design.tokens,dev.scaffold').split(',')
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
    
    # 출력 디렉토리 확인
    os.makedirs('outputs', exist_ok=True)
    
    # 파일 저장
    with open('outputs/next_action.json', 'w', encoding='utf-8') as f:
        json.dump(next_action, f, indent=2, ensure_ascii=False)
    
    with open('outputs/workflow_plan.md', 'w', encoding='utf-8') as f:
        f.write(workflow_plan)
    
    with open('outputs/priority_matrix.json', 'w', encoding='utf-8') as f:
        json.dump(priority_matrix, f, indent=2, ensure_ascii=False)
    
    print(f"Next skill decided: {selected_skill['skill'] if selected_skill else 'None'}")
    print(f"Confidence: {selected_skill['confidence']:.2f}" if selected_skill else "No suitable skill")
    print(f"Skills evaluated: {len(available_skills)}")

if __name__ == "__main__":
    main()