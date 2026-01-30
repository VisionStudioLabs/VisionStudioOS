#!/usr/bin/env python3
import json
import os
from datetime import datetime

def generate_checklist(project_type, tech_stack, complexity, security_level):
    """개발 완료 체크리스트 생성"""
    
    # 기본 체크리스트 카테고리
    categories = []
    
    # 코드 품질 체크리스트
    code_quality = {
        "name": "Code Quality",
        "items": [
            "코드 스타일 가이드 준수",
            "린터 규칙 통과",
            "코드 리뷰 완료"
        ]
    }
    
    # 기술 스택별 추가 항목
    if "React" in tech_stack:
        code_quality["items"].extend([
            "React 컴포넌트 최적화",
            "PropTypes 또는 TypeScript 타입 정의"
        ])
    
    if "Node.js" in tech_stack:
        code_quality["items"].extend([
            "Express 미들웨어 검증",
            "비동기 처리 최적화"
        ])
    
    categories.append(code_quality)
    
    # 테스트 체크리스트
    testing = {
        "name": "Testing",
        "items": [
            "단위 테스트 작성",
            "통합 테스트 작성"
        ]
    }
    
    if complexity in ["medium", "complex"]:
        testing["items"].extend([
            "E2E 테스트 작성",
            "성능 테스트 수행"
        ])
    
    categories.append(testing)
    
    # 보안 체크리스트
    if security_level in ["medium", "high"]:
        security = {
            "name": "Security",
            "items": [
                "입력 검증 구현",
                "인증/인가 로직 검토"
            ]
        }
        
        if security_level == "high":
            security["items"].extend([
                "SQL Injection 방어 확인",
                "XSS 방어 확인",
                "CSRF 토큰 구현"
            ])
        
        categories.append(security)
    
    # 문서화 체크리스트
    documentation = {
        "name": "Documentation",
        "items": [
            "README.md 작성",
            "API 문서 작성",
            "배포 가이드 작성"
        ]
    }
    categories.append(documentation)
    
    # 배포 준비 체크리스트
    deployment = {
        "name": "Deployment",
        "items": [
            "환경 변수 설정",
            "빌드 스크립트 검증",
            "헬스체크 엔드포인트 구현"
        ]
    }
    
    if project_type == "web":
        deployment["items"].extend([
            "정적 파일 최적화",
            "CDN 설정 확인"
        ])
    
    categories.append(deployment)
    
    return {
        "project_info": {
            "type": project_type,
            "tech_stack": tech_stack,
            "complexity": complexity,
            "security_level": security_level
        },
        "categories": categories,
        "total_items": sum(len(cat["items"]) for cat in categories),
        "generated_at": datetime.now().isoformat()
    }

def generate_quality_gates(checklist_data):
    """품질 게이트 기준 생성"""
    total_items = checklist_data["total_items"]
    
    return {
        "gates": [
            {
                "name": "Code Quality Gate",
                "required_completion": 100,
                "categories": ["Code Quality", "Testing"]
            },
            {
                "name": "Security Gate", 
                "required_completion": 100,
                "categories": ["Security"]
            },
            {
                "name": "Release Gate",
                "required_completion": 90,
                "categories": ["Documentation", "Deployment"]
            }
        ],
        "overall_threshold": 95,
        "total_items": total_items
    }

def generate_markdown(checklist_data):
    """마크다운 체크리스트 생성"""
    md_content = f"""# Development Checklist

**Project:** {checklist_data['project_info']['type']} 
**Tech Stack:** {', '.join(checklist_data['project_info']['tech_stack'])}
**Complexity:** {checklist_data['project_info']['complexity']}
**Security Level:** {checklist_data['project_info']['security_level']}

**Total Items:** {checklist_data['total_items']}
**Generated:** {checklist_data['generated_at']}

---

"""
    
    for category in checklist_data["categories"]:
        md_content += f"## {category['name']}\n\n"
        for item in category["items"]:
            md_content += f"- [ ] {item}\n"
        md_content += "\n"
    
    return md_content

def main():
    # 입력 파라미터 (실제로는 CLI 또는 환경변수에서 받음)
    project_type = os.getenv('PROJECT_TYPE', 'web')
    tech_stack = os.getenv('TECH_STACK', 'React,Node.js').split(',')
    complexity = os.getenv('COMPLEXITY', 'medium')
    security_level = os.getenv('SECURITY_LEVEL', 'medium')
    
    # 체크리스트 생성
    checklist_data = generate_checklist(project_type, tech_stack, complexity, security_level)
    
    # 품질 게이트 생성
    quality_gates = generate_quality_gates(checklist_data)
    
    # 마크다운 생성
    markdown_content = generate_markdown(checklist_data)
    
    # 출력 디렉토리 확인
    os.makedirs('outputs', exist_ok=True)
    
    # 파일 저장
    with open('outputs/checklist.json', 'w', encoding='utf-8') as f:
        json.dump(checklist_data, f, indent=2, ensure_ascii=False)
    
    with open('outputs/quality_gates.json', 'w', encoding='utf-8') as f:
        json.dump(quality_gates, f, indent=2, ensure_ascii=False)
    
    with open('outputs/checklist.md', 'w', encoding='utf-8') as f:
        f.write(markdown_content)
    
    print(f"Development checklist generated: {checklist_data['total_items']} items")
    print(f"Categories: {len(checklist_data['categories'])}")
    print(f"Quality gates: {len(quality_gates['gates'])}")

if __name__ == "__main__":
    main()