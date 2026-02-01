#!/usr/bin/env bash
# Vision Task Commands - Vision OS v4.2
# Task 관리 명령어 래퍼

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TASK_MANAGER="$SCRIPT_DIR/task-manager.py"
DEPENDENCY_RESOLVER="$SCRIPT_DIR/task-dependency-resolver.py"

# 색상 정의
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# 도움말 출력
show_help() {
    echo "Vision OS Task Management Commands"
    echo ""
    echo "Usage: vision task <command> [options]"
    echo ""
    echo "Commands:"
    echo "  create <feature_dir> <title>     Create new task"
    echo "  status <task_id>                 Show task status"
    echo "  complete <task_id> [artifacts]   Mark task as completed"
    echo "  block <task_id> <reason>         Block task with reason"
    echo "  list [status]                    List tasks (optional status filter)"
    echo "  next <feature_dir>               Show next executable tasks"
    echo "  plan <feature_dir>               Show execution plan"
    echo "  resolve <feature_dir>            Resolve dependencies and create plan"
    echo ""
    echo "Examples:"
    echo "  vision task create features/FEAT-0001 \"Implement authentication\""
    echo "  vision task status TASK-001-001"
    echo "  vision task complete TASK-001-001 auth.service.js auth.test.js"
    echo "  vision task next features/FEAT-0001"
    echo "  vision task plan features/FEAT-0001"
}

# Task 생성
task_create() {
    if [[ $# -lt 2 ]]; then
        echo -e "${RED}Error: Missing arguments${NC}"
        echo "Usage: vision task create <feature_dir> <title>"
        exit 1
    fi
    
    local feature_dir="$1"
    local title="$2"
    
    if [[ ! -d "$feature_dir" ]]; then
        echo -e "${RED}Error: Feature directory not found: $feature_dir${NC}"
        exit 1
    fi
    
    echo -e "${BLUE}Creating task...${NC}"
    python3 "$TASK_MANAGER" create "$feature_dir" "$title"
}

# Task 상태 조회
task_status() {
    if [[ $# -lt 1 ]]; then
        echo -e "${RED}Error: Missing task ID${NC}"
        echo "Usage: vision task status <task_id>"
        exit 1
    fi
    
    local task_id="$1"
    
    echo -e "${BLUE}Task Status:${NC}"
    python3 "$TASK_MANAGER" status "$task_id"
}

# Task 완료
task_complete() {
    if [[ $# -lt 1 ]]; then
        echo -e "${RED}Error: Missing task ID${NC}"
        echo "Usage: vision task complete <task_id> [artifacts...]"
        exit 1
    fi
    
    local task_id="$1"
    shift
    local artifacts=("$@")
    
    echo -e "${BLUE}Completing task...${NC}"
    python3 "$TASK_MANAGER" complete "$task_id" "${artifacts[@]}"
    
    echo -e "${GREEN}Task completed successfully${NC}"
}

# Task 차단
task_block() {
    if [[ $# -lt 2 ]]; then
        echo -e "${RED}Error: Missing arguments${NC}"
        echo "Usage: vision task block <task_id> <reason>"
        exit 1
    fi
    
    local task_id="$1"
    local reason="$2"
    
    echo -e "${YELLOW}Blocking task...${NC}"
    python3 "$TASK_MANAGER" block "$task_id" "$reason"
    
    echo -e "${YELLOW}Task blocked${NC}"
}

# Task 목록
task_list() {
    local status_filter="${1:-}"
    
    echo -e "${BLUE}Task List:${NC}"
    python3 "$TASK_MANAGER" list "$status_filter"
}

# 다음 실행 가능한 task들
task_next() {
    if [[ $# -lt 1 ]]; then
        echo -e "${RED}Error: Missing feature directory${NC}"
        echo "Usage: vision task next <feature_dir>"
        exit 1
    fi
    
    local feature_dir="$1"
    
    if [[ ! -d "$feature_dir" ]]; then
        echo -e "${RED}Error: Feature directory not found: $feature_dir${NC}"
        exit 1
    fi
    
    echo -e "${BLUE}Next Executable Tasks:${NC}"
    
    # 의존성 해결기 실행
    if python3 "$DEPENDENCY_RESOLVER" "$feature_dir" > /tmp/task_plan.json 2>/dev/null; then
        # 첫 번째 그룹의 task들 출력
        python3 -c "
import json
try:
    with open('/tmp/task_plan.json', 'r') as f:
        plan = json.load(f)
    
    if plan['execution_order']:
        first_group = plan['execution_order'][0]
        tasks = first_group['tasks']
        
        if first_group['parallel']:
            print(f'Parallel execution possible: {len(tasks)} tasks')
            for task in tasks:
                print(f'  • {task}')
        else:
            print(f'Next task: {tasks[0]}')
    else:
        print('No executable tasks found')
except:
    print('No dependency information available')
"
    else
        echo -e "${YELLOW}No dependency information available${NC}"
    fi
}

# 실행 계획 표시
task_plan() {
    if [[ $# -lt 1 ]]; then
        echo -e "${RED}Error: Missing feature directory${NC}"
        echo "Usage: vision task plan <feature_dir>"
        exit 1
    fi
    
    local feature_dir="$1"
    
    if [[ ! -d "$feature_dir" ]]; then
        echo -e "${RED}Error: Feature directory not found: $feature_dir${NC}"
        exit 1
    fi
    
    echo -e "${BLUE}Execution Plan:${NC}"
    python3 "$DEPENDENCY_RESOLVER" "$feature_dir"
}

# 의존성 해결
task_resolve() {
    if [[ $# -lt 1 ]]; then
        echo -e "${RED}Error: Missing feature directory${NC}"
        echo "Usage: vision task resolve <feature_dir>"
        exit 1
    fi
    
    local feature_dir="$1"
    
    if [[ ! -d "$feature_dir" ]]; then
        echo -e "${RED}Error: Feature directory not found: $feature_dir${NC}"
        exit 1
    fi
    
    echo -e "${BLUE}Resolving dependencies...${NC}"
    
    if python3 "$DEPENDENCY_RESOLVER" "$feature_dir"; then
        echo -e "${GREEN}Dependencies resolved successfully${NC}"
        echo "Execution plan saved to: $feature_dir/feature.execution.plan.json"
    else
        echo -e "${RED}Failed to resolve dependencies${NC}"
        exit 1
    fi
}

# 메인 함수
main() {
    if [[ $# -eq 0 ]]; then
        show_help
        exit 0
    fi
    
    local command="$1"
    shift
    
    case "$command" in
        "create")
            task_create "$@"
            ;;
        "status")
            task_status "$@"
            ;;
        "complete")
            task_complete "$@"
            ;;
        "block")
            task_block "$@"
            ;;
        "list")
            task_list "$@"
            ;;
        "next")
            task_next "$@"
            ;;
        "plan")
            task_plan "$@"
            ;;
        "resolve")
            task_resolve "$@"
            ;;
        "help"|"-h"|"--help")
            show_help
            ;;
        *)
            echo -e "${RED}Error: Unknown command: $command${NC}"
            echo ""
            show_help
            exit 1
            ;;
    esac
}

main "$@"