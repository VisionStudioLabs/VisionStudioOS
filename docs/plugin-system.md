# Vision OS Plugin System

**Version:** v1.0  
**Status:** Production Ready  
**Location:** `.vision/plugins/`

---

## 🎯 Overview

Vision OS 플러그인 시스템은 외부 도구를 쉽게 통합할 수 있는 확장 가능한 아키텍처입니다.

### 핵심 기능
- ✅ YAML 기반 플러그인 설정
- ✅ 카테고리별 플러그인 관리
- ✅ 자동 도구 감지 및 실행
- ✅ 결과 파싱 및 점수 계산

---

## 📦 기존 플러그인 (5개)

### Code Quality (2개)
```
.vision/plugins/code-quality/
├── pylint.plugin.yaml    # Python 코드 품질
└── mypy.plugin.yaml      # Python 타입 체크
```

### Security (2개)
```
.vision/plugins/security/
├── bandit.plugin.yaml    # Python 보안 스캔
└── safety.plugin.yaml    # 의존성 취약점 스캔
```

### Design (1개)
```
.vision/plugins/design/
└── lighthouse.plugin.yaml # 웹 성능/접근성
```

---

## 🚀 사용법

### 1. 플러그인 목록 확인
```bash
python .vision/scripts/plugin_system.py
```

### 2. 단일 플러그인 실행
```bash
python .vision/scripts/plugin_system.py code-quality.pylint code/backend/
```

### 3. 카테고리 전체 실행
```bash
python .vision/scripts/plugin_system.py security code/
```

---

## 🔧 새 플러그인 추가

### Step 1: 플러그인 파일 생성

``.vision/plugins/{category}/{tool}.plugin.yaml``

```yaml
name: "Tool Name"
description: "Tool description"
category: "code-quality"
tool: "tool-command"
version: "1.0"

args:
  - "--option"
  - "{target}"

parser:
  type: "returncode"  # returncode, json, regex, count
  
timeout: 60
```

### Step 2: Parser 타입

**returncode** (가장 간단)
```yaml
parser:
  type: "returncode"
# 0 = 100점, 그 외 = 0점
```

**json** (JSON 출력)
```yaml
parser:
  type: "json"
  score_path: "summary.score"
# JSON에서 점수 추출
```

**regex** (정규식)
```yaml
parser:
  type: "regex"
  pattern: "Score: (\\d+)"
# 정규식으로 점수 추출
```

**count** (에러 개수)
```yaml
parser:
  type: "count"
  keyword: "error"
  max_count: 10
# 에러 개수로 점수 계산
```

---

## 📝 예제: ESLint 플러그인

`.vision/plugins/code-quality/eslint.plugin.yaml`

```yaml
name: "ESLint"
description: "JavaScript/TypeScript linter"
category: "code-quality"
tool: "eslint"
version: "1.0"

args:
  - "{target}"
  - "--format"
  - "json"

parser:
  type: "json"
  score_path: "summary.errorCount"

timeout: 60
```

### 사용
```bash
python .vision/scripts/plugin_system.py code-quality.eslint code/frontend/
```

---

## 🎨 예제: Prettier 플러그인

`.vision/plugins/code-quality/prettier.plugin.yaml`

```yaml
name: "Prettier"
description: "Code formatter"
category: "code-quality"
tool: "prettier"
version: "1.0"

args:
  - "--check"
  - "{target}"

parser:
  type: "returncode"

timeout: 30
```

---

## 🔒 예제: OWASP Dependency Check

`.vision/plugins/security/owasp.plugin.yaml`

```yaml
name: "OWASP Dependency Check"
description: "Dependency vulnerability scanner"
category: "security"
tool: "dependency-check"
version: "1.0"

args:
  - "--scan"
  - "{target}"
  - "--format"
  - "JSON"

parser:
  type: "json"
  score_path: "vulnerabilities.count"

timeout: 300
```

---

## 🏗️ 플러그인 아키텍처

```python
class PluginSystem:
    def load_plugins()        # YAML 파일 로드
    def execute_plugin()      # 플러그인 실행
    def check_tool_available() # 도구 설치 확인
    def build_command()       # 명령어 생성
    def run_command()         # 명령어 실행
    def parse_result()        # 결과 파싱
```

---

## 📊 결과 포맷

```json
{
  "plugin": "code-quality.pylint",
  "tool": "pylint",
  "score": 85.5,
  "raw_output": "..."
}
```

---

## 🎯 커뮤니티 기여

### 플러그인 제출
1. `.vision/plugins/{category}/` 에 YAML 파일 생성
2. 테스트 실행
3. Pull Request 제출

### 요구사항
- ✅ 도구가 공개적으로 사용 가능
- ✅ 명확한 설명 및 예제
- ✅ Parser 타입 명시
- ✅ 테스트 통과

---

## 🔍 트러블슈팅

### 도구가 설치되지 않음
```bash
# 도구 설치 확인
tool-name --version

# 설치
pip install tool-name  # Python
npm install -g tool-name  # Node.js
```

### 플러그인이 로드되지 않음
- YAML 문법 확인
- 파일명이 `.plugin.yaml`로 끝나는지 확인
- 카테고리 디렉토리 존재 확인

### 점수가 0점
- Parser 타입 확인
- 도구 출력 포맷 확인
- `raw_output` 확인

---

## 📚 참고

- Plugin System: `.vision/scripts/plugin_system.py`
- 기존 플러그인: `.vision/plugins/`
- 테스트: `python .vision/scripts/plugin_system.py`

---

**Vision OS Plugin System - Extensible & Community-Driven** 🚀
