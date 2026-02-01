#!/usr/bin/env python3
"""
Task Failure Recovery - Vision OS v4.2
Task 실패 시 자동 복구 시스템

Purpose: 일시적 오류 자동 재시도, 부분 롤백, 실패 분석
"""

import json
import os
import sys
import time
import shutil
from datetime import datetime
from typing import Dict, List, Optional

class TaskRecoveryManager:
    def __init__(self, feature_dir: str):
        self.feature_dir = feature_dir
        self.recovery_dir = os.path.join(".vision", "recovery")
        self.max_retries = 3
        self.backoff_delays = [1, 2, 4]  # 지수 백오프
        self.ensure_recovery_dir()
    
    def ensure_recovery_dir(self):
        """복구 디렉토리 생성"""
        os.makedirs(self.recovery_dir, exist_ok=True)
    
    def create_checkpoint(self, task_id: str) -> str:
        """Task 실행 전 체크포인트 생성"""
        checkpoint_id = f"{task_id}_{int(time.time())}"
        checkpoint_dir = os.path.join(self.recovery_dir, checkpoint_id)
        
        try:
            # feature 디렉토리 백업
            shutil.copytree(self.feature_dir, checkpoint_dir)
            
            # 체크포인트 메타데이터
            metadata = {
                "checkpoint_id": checkpoint_id,
                "task_id": task_id,
                "created_at": datetime.now().isoformat(),
                "feature_dir": self.feature_dir,
                "backup_path": checkpoint_dir
            }
            
            metadata_file = os.path.join(checkpoint_dir, "checkpoint.json")
            with open(metadata_file, 'w', encoding='utf-8') as f:
                json.dump(metadata, f, indent=2, ensure_ascii=False)
            
            return checkpoint_id
            
        except Exception as e:
            print(f"Failed to create checkpoint: {e}")
            return ""
    
    def restore_checkpoint(self, checkpoint_id: str) -> bool:
        """체크포인트에서 복원"""
        checkpoint_dir = os.path.join(self.recovery_dir, checkpoint_id)
        
        if not os.path.exists(checkpoint_dir):
            return False
        
        try:
            # 현재 상태 임시 백업
            temp_backup = f"{self.feature_dir}_temp_{int(time.time())}"
            if os.path.exists(self.feature_dir):
                shutil.move(self.feature_dir, temp_backup)
            
            # 체크포인트에서 복원
            shutil.copytree(checkpoint_dir, self.feature_dir)
            
            # 임시 백업 제거
            if os.path.exists(temp_backup):
                shutil.rmtree(temp_backup)
            
            return True
            
        except Exception as e:
            print(f"Failed to restore checkpoint: {e}")
            return False
    
    def analyze_failure(self, error: str, task_id: str) -> Dict:
        """실패 원인 분석"""
        analysis = {
            "task_id": task_id,
            "error": error,
            "analyzed_at": datetime.now().isoformat(),
            "error_type": "unknown",
            "is_retryable": False,
            "suggested_fix": "Manual intervention required"
        }
        
        error_lower = error.lower()
        
        # 일시적 오류 패턴
        if any(pattern in error_lower for pattern in [
            "timeout", "connection", "network", "temporary", "busy"
        ]):
            analysis.update({
                "error_type": "temporary",
                "is_retryable": True,
                "suggested_fix": "Automatic retry with backoff"
            })
        
        # 파일 시스템 오류
        elif any(pattern in error_lower for pattern in [
            "permission", "access", "file not found", "directory"
        ]):
            analysis.update({
                "error_type": "filesystem",
                "is_retryable": True,
                "suggested_fix": "Check file permissions and paths"
            })
        
        # 구성 오류
        elif any(pattern in error_lower for pattern in [
            "config", "setting", "parameter", "argument"
        ]):
            analysis.update({
                "error_type": "configuration",
                "is_retryable": False,
                "suggested_fix": "Review configuration and parameters"
            })
        
        # 의존성 오류
        elif any(pattern in error_lower for pattern in [
            "dependency", "import", "module", "package"
        ]):
            analysis.update({
                "error_type": "dependency",
                "is_retryable": True,
                "suggested_fix": "Install missing dependencies"
            })
        
        return analysis
    
    def execute_with_recovery(self, task_id: str, execute_func, *args, **kwargs) -> Dict:
        """복구 기능이 있는 Task 실행"""
        recovery_log = {
            "task_id": task_id,
            "started_at": datetime.now().isoformat(),
            "attempts": [],
            "final_status": "unknown",
            "checkpoint_id": None
        }
        
        # 체크포인트 생성
        checkpoint_id = self.create_checkpoint(task_id)
        recovery_log["checkpoint_id"] = checkpoint_id
        
        for attempt in range(self.max_retries):
            attempt_log = {
                "attempt": attempt + 1,
                "started_at": datetime.now().isoformat(),
                "status": "running"
            }
            
            try:
                # Task 실행
                result = execute_func(*args, **kwargs)
                
                attempt_log.update({
                    "status": "success",
                    "completed_at": datetime.now().isoformat(),
                    "result": result
                })
                
                recovery_log["attempts"].append(attempt_log)
                recovery_log["final_status"] = "success"
                
                # 성공 시 체크포인트 정리
                self.cleanup_checkpoint(checkpoint_id)
                
                return recovery_log
                
            except Exception as e:
                error_msg = str(e)
                
                # 실패 분석
                analysis = self.analyze_failure(error_msg, task_id)
                
                attempt_log.update({
                    "status": "failed",
                    "failed_at": datetime.now().isoformat(),
                    "error": error_msg,
                    "analysis": analysis
                })
                
                recovery_log["attempts"].append(attempt_log)
                
                # 재시도 가능한 오류인지 확인
                if not analysis["is_retryable"]:
                    recovery_log["final_status"] = "failed_permanent"
                    break
                
                # 마지막 시도가 아니면 재시도
                if attempt < self.max_retries - 1:
                    # 체크포인트에서 복원
                    if checkpoint_id:
                        self.restore_checkpoint(checkpoint_id)
                    
                    # 백오프 대기
                    delay = self.backoff_delays[min(attempt, len(self.backoff_delays) - 1)]
                    time.sleep(delay)
                else:
                    recovery_log["final_status"] = "failed_exhausted"
        
        # 실패 시 복구 로그 저장
        self.save_recovery_log(recovery_log)
        
        return recovery_log
    
    def save_recovery_log(self, recovery_log: Dict):
        """복구 로그 저장"""
        log_file = os.path.join(
            self.recovery_dir, 
            f"recovery_{recovery_log['task_id']}_{int(time.time())}.json"
        )
        
        try:
            with open(log_file, 'w', encoding='utf-8') as f:
                json.dump(recovery_log, f, indent=2, ensure_ascii=False)
        except:
            pass
    
    def cleanup_checkpoint(self, checkpoint_id: str):
        """체크포인트 정리"""
        if not checkpoint_id:
            return
        
        checkpoint_dir = os.path.join(self.recovery_dir, checkpoint_id)
        
        try:
            if os.path.exists(checkpoint_dir):
                shutil.rmtree(checkpoint_dir)
        except:
            pass
    
    def get_recovery_history(self, task_id: str = None) -> List[Dict]:
        """복구 이력 조회"""
        history = []
        
        if not os.path.exists(self.recovery_dir):
            return history
        
        for filename in os.listdir(self.recovery_dir):
            if filename.startswith("recovery_") and filename.endswith(".json"):
                try:
                    filepath = os.path.join(self.recovery_dir, filename)
                    with open(filepath, 'r', encoding='utf-8') as f:
                        log_data = json.load(f)
                    
                    if task_id is None or log_data.get("task_id") == task_id:
                        history.append(log_data)
                        
                except:
                    continue
        
        return sorted(history, key=lambda x: x.get("started_at", ""))

# 테스트용 실행 함수들
def mock_successful_task():
    """성공하는 테스트 Task"""
    return {"status": "success", "result": "Task completed"}

def mock_failing_task(fail_count=2):
    """처음 몇 번 실패하는 테스트 Task"""
    if not hasattr(mock_failing_task, 'attempts'):
        mock_failing_task.attempts = 0
    
    mock_failing_task.attempts += 1
    
    if mock_failing_task.attempts <= fail_count:
        raise Exception("Temporary network timeout")
    
    return {"status": "success", "result": "Task completed after retries"}

def mock_permanent_failure():
    """영구적으로 실패하는 테스트 Task"""
    raise Exception("Configuration error: invalid parameter")

def main():
    if len(sys.argv) < 3:
        print("Usage: python task-recovery.py <command> <feature_dir> [task_id]")
        print("Commands: test-success, test-retry, test-failure, history")
        sys.exit(1)
    
    command = sys.argv[1]
    feature_dir = sys.argv[2]
    task_id = sys.argv[3] if len(sys.argv) > 3 else "TEST-001"
    
    recovery_manager = TaskRecoveryManager(feature_dir)
    
    if command == "test-success":
        print("Testing successful task execution...")
        result = recovery_manager.execute_with_recovery(task_id, mock_successful_task)
        print(f"Result: {result['final_status']}")
        print(f"Attempts: {len(result['attempts'])}")
    
    elif command == "test-retry":
        print("Testing task with retries...")
        # 함수 상태 초기화
        if hasattr(mock_failing_task, 'attempts'):
            delattr(mock_failing_task, 'attempts')
        
        result = recovery_manager.execute_with_recovery(task_id, mock_failing_task, 2)
        print(f"Result: {result['final_status']}")
        print(f"Attempts: {len(result['attempts'])}")
        
        for i, attempt in enumerate(result['attempts']):
            print(f"  Attempt {i+1}: {attempt['status']}")
    
    elif command == "test-failure":
        print("Testing permanent failure...")
        result = recovery_manager.execute_with_recovery(task_id, mock_permanent_failure)
        print(f"Result: {result['final_status']}")
        print(f"Attempts: {len(result['attempts'])}")
    
    elif command == "history":
        print("Recovery history:")
        history = recovery_manager.get_recovery_history(task_id if task_id != "TEST-001" else None)
        
        for log in history:
            print(f"Task: {log['task_id']}")
            print(f"Status: {log['final_status']}")
            print(f"Attempts: {len(log['attempts'])}")
            print(f"Started: {log['started_at']}")
            print()
    
    else:
        print(f"Unknown command: {command}")
        sys.exit(1)

if __name__ == "__main__":
    main()