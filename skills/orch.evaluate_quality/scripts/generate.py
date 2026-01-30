#!/usr/bin/env python3
import json
import os
from datetime import datetime

def evaluate_artifact_quality(artifact_path, criteria):
    """개별 아티팩트 품질 평가"""
    if not os.path.exists(artifact_path):
        return {"score": 0, "issues": ["File not found"]}
    
    with open(artifact_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    scores = {}
    issues = []
    
    # 완성도 평가
    if 'completeness' in criteria:
        if len(content) < 100:
            scores['completeness'] = 30
            issues.append("Content too short")
        elif len(content) < 500:
            scores['completeness'] = 60
        else:
            scores['completeness'] = 90
    
    # 일관성 평가
    if 'consistency' in criteria:
        if content.count('\n#') > 0:  # 헤더 구조
            scores['consistency'] = 85
        else:
            scores['consistency'] = 50
            issues.append("Missing structured headers")
    
    # 명확성 평가
    if 'clarity' in criteria:
        if any(word in content.lower() for word in ['todo', 'fixme', 'tbd']):
            scores['clarity'] = 40
            issues.append("Contains placeholder text")
        else:
            scores['clarity'] = 80
    
    overall = sum(scores.values()) / len(scores) if scores else 0
    return {"score": overall, "scores": scores, "issues": issues}

def generate_recommendations(quality_results, threshold):
    """품질 결과 기반 권장사항 생성"""
    recommendations = []
    
    for artifact, result in quality_results.items():
        if result['score'] < threshold:
            recommendations.append(f"Improve {artifact}: {', '.join(result['issues'])}")
        
        for criterion, score in result.get('scores', {}).items():
            if score < threshold:
                recommendations.append(f"Enhance {criterion} in {artifact}")
    
    if not recommendations:
        recommendations.append("Quality standards met - ready to proceed")
    
    return recommendations

def make_decision(overall_score, threshold):
    """다음 단계 진행 결정"""
    if overall_score >= threshold:
        return {
            "decision": "PROCEED",
            "confidence": "HIGH" if overall_score >= threshold + 10 else "MEDIUM",
            "reason": f"Quality score {overall_score} meets threshold {threshold}"
        }
    else:
        return {
            "decision": "REVISE",
            "confidence": "HIGH",
            "reason": f"Quality score {overall_score} below threshold {threshold}"
        }

def main():
    # 입력 파라미터
    artifacts = os.getenv('ARTIFACTS', 'features/FEAT-0001-feature-pack-generator/prd.md,features/FEAT-0001-feature-pack-generator/tasks.json').split(',')
    threshold = int(os.getenv('THRESHOLD', '75'))
    context = os.getenv('CONTEXT', 'feature development')
    
    # 품질 기준
    quality_criteria = {
        'completeness': 80,
        'consistency': 90,
        'clarity': 85
    }
    
    # 각 아티팩트 평가
    quality_results = {}
    for artifact in artifacts:
        artifact = artifact.strip()
        quality_results[artifact] = evaluate_artifact_quality(artifact, quality_criteria)
    
    # 전체 점수 계산
    all_scores = [result['score'] for result in quality_results.values()]
    overall_score = sum(all_scores) / len(all_scores) if all_scores else 0
    
    # 권장사항 생성
    recommendations = generate_recommendations(quality_results, threshold)
    
    # 결정 생성
    decision = make_decision(overall_score, threshold)
    
    # 결과 구조화
    quality_report = {
        "evaluation_id": f"eval_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
        "context": context,
        "threshold": threshold,
        "overall_score": round(overall_score, 1),
        "artifacts_evaluated": len(artifacts),
        "artifact_results": quality_results,
        "criteria": quality_criteria,
        "evaluated_at": datetime.now().isoformat()
    }
    
    recommendations_content = f"""# Quality Evaluation Recommendations

**Context:** {context}
**Overall Score:** {overall_score:.1f}/100
**Threshold:** {threshold}
**Decision:** {decision['decision']}

## Recommendations

"""
    for i, rec in enumerate(recommendations, 1):
        recommendations_content += f"{i}. {rec}\n"
    
    recommendations_content += f"""
## Artifact Details

"""
    for artifact, result in quality_results.items():
        recommendations_content += f"### {artifact}\n"
        recommendations_content += f"- Score: {result['score']:.1f}/100\n"
        if result['issues']:
            recommendations_content += f"- Issues: {', '.join(result['issues'])}\n"
        recommendations_content += "\n"
    
    # 출력 디렉토리 확인
    os.makedirs('outputs', exist_ok=True)
    
    # 파일 저장
    with open('outputs/quality_report.json', 'w', encoding='utf-8') as f:
        json.dump(quality_report, f, indent=2, ensure_ascii=False)
    
    with open('outputs/recommendations.md', 'w', encoding='utf-8') as f:
        f.write(recommendations_content)
    
    with open('outputs/decision.json', 'w', encoding='utf-8') as f:
        json.dump(decision, f, indent=2, ensure_ascii=False)
    
    print(f"Quality evaluation complete: {overall_score:.1f}/100")
    print(f"Decision: {decision['decision']}")
    print(f"Artifacts evaluated: {len(artifacts)}")

if __name__ == "__main__":
    main()