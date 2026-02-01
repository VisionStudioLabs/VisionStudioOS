#!/usr/bin/env bash
# Multi-Agent Workflow Commands - Vision OS v4.2
# 역할 간 자동 전환 및 협업 시스템

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
WORKFLOW_ORCHESTRATOR="$SCRIPT_DIR/workflow-orchestrator.py"

# 색상 정의
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# 도움말 출력
show_help() {
    echo "Vision OS Multi-Agent Workflow Commands"
    echo ""
    echo "Usage: vision workflow <command> [options]"
    echo ""
    echo "Commands:"
    echo "  run <feature_dir>        Start multi-agent workflow"
    echo "  status <feature_dir>     Show workflow status"
    echo "  watch <feature_dir>      Watch workflow progress"
    echo "  stop <feature_dir>       Stop running workflow"
    echo ""
    echo "Examples:"
    echo "  vision workflow run features/FEAT-0001"
    echo "  vision workflow status features/FEAT-0001"
    echo "  vision workflow watch features/FEAT-0001"
}

# 워크플로우 실행
workflow_run() {
    if [[ $# -lt 1 ]]; then
        echo -e "${RED}Error: Missing feature directory${NC}"
        echo "Usage: vision workflow run <feature_dir>"
        exit 1
    fi
    
    local feature_dir="$1"
    
    if [[ ! -d "$feature_dir" ]]; then
        echo -e "${RED}Error: Feature directory not found: $feature_dir${NC}"
        exit 1
    fi
    
    echo -e "${BLUE}Starting multi-agent workflow...${NC}"
    echo "Feature: $(basename "$feature_dir")"
    echo ""
    
    # 실행 계획 확인
    if [[ ! -f "$feature_dir/feature.execution.plan.json" ]]; then
        echo -e "${YELLOW}No execution plan found. Generating...${NC}"
        
        # Task 의존성 해결
        if ! python3 "$SCRIPT_DIR/task-dependency-resolver.py" "$feature_dir"; then
            echo -e "${RED}Failed to generate execution plan${NC}"
            exit 1
        fi
    fi
    
    # 워크플로우 실행
    python3 "$WORKFLOW_ORCHESTRATOR" run "$feature_dir"
}

# 워크플로우 상태 조회
workflow_status() {
    if [[ $# -lt 1 ]]; then
        echo -e "${RED}Error: Missing feature directory${NC}"
        echo "Usage: vision workflow status <feature_dir>"
        exit 1
    fi
    
    local feature_dir="$1"
    
    if [[ ! -d "$feature_dir" ]]; then
        echo -e "${RED}Error: Feature directory not found: $feature_dir${NC}"
        exit 1
    fi
    
    echo -e "${BLUE}Workflow Status:${NC}"
    python3 "$WORKFLOW_ORCHESTRATOR" status "$feature_dir"
}

# 워크플로우 진행 상황 실시간 모니터링
workflow_watch() {
    if [[ $# -lt 1 ]]; then
        echo -e "${RED}Error: Missing feature directory${NC}"
        echo "Usage: vision workflow watch <feature_dir>"
        exit 1
    fi
    
    local feature_dir="$1"
    
    if [[ ! -d "$feature_dir" ]]; then
        echo -e "${RED}Error: Feature directory not found: $feature_dir${NC}"
        exit 1
    fi
    
    echo -e "${BLUE}Watching workflow progress...${NC}"
    echo "Press Ctrl+C to stop watching"
    echo ""
    
    while true; do
        clear
        echo "=== Multi-Agent Workflow Monitor ==="
        echo "Feature: $(basename "$feature_dir")"
        echo "Time: $(date)"
        echo ""
        
        python3 "$WORKFLOW_ORCHESTRATOR" status "$feature_dir"
        
        # 상태 파일에서 완료 여부 확인
        local status_file="$feature_dir/feature.workflow.status.json"
        if [[ -f "$status_file" ]]; then
            local status=$(python3 -c "
import json
try:
    with open('$status_file', 'r') as f:
        data = json.load(f)
    print(data.get('status', 'unknown'))
except:
    print('unknown')
")
            
            if [[ "$status" == "completed" || "$status" == "failed" || "$status" == "error" ]]; then
                echo ""
                echo -e "${GREEN}Workflow finished with status: $status${NC}"
                break
            fi
        fi
        
        sleep 2
    done
}

# 워크플로우 중지
workflow_stop() {
    if [[ $# -lt 1 ]]; then
        echo -e "${RED}Error: Missing feature directory${NC}"
        echo "Usage: vision workflow stop <feature_dir>"
        exit 1
    fi
    
    local feature_dir="$1"
    
    echo -e "${YELLOW}Stopping workflow...${NC}"
    
    # 상태 파일 업데이트
    local status_file="$feature_dir/feature.workflow.status.json"
    if [[ -f "$status_file" ]]; then
        python3 -c "
import json
from datetime import datetime

try:
    with open('$status_file', 'r') as f:
        data = json.load(f)
    
    data['status'] = 'stopped'
    data['stopped_at'] = datetime.now().isoformat()
    
    with open('$status_file', 'w') as f:
        json.dump(data, f, indent=2)
    
    print('Workflow stopped')
except Exception as e:
    print(f'Error: {e}')
"
    else
        echo "No running workflow found"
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
        "run")
            workflow_run "$@"
            ;;
        "status")
            workflow_status "$@"
            ;;
        "watch")
            workflow_watch "$@"
            ;;
        "stop")
            workflow_stop "$@"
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