#!/usr/bin/env python3
"""
Context Window Optimizer - Vision OS v4.2
컨텍스트 창 효율 극대화

Purpose: 토큰 비용 절감, 응답 속도 향상, 컨텍스트 크기 최적화
"""

import json
import os
import sys
import hashlib
from typing import Dict, List, Optional
from datetime import datetime

class ContextOptimizer:
    def __init__(self, feature_dir: str):
        self.feature_dir = feature_dir
        self.cache_dir = os.path.join(".vision", "context_cache")
        self.max_context_size = 50 * 1024  # 50KB
        self.ensure_cache_dir()
    
    def ensure_cache_dir(self):
        """캐시 디렉토리 생성"""
        os.makedirs(self.cache_dir, exist_ok=True)
    
    def get_file_hash(self, filepath: str) -> str:
        """파일 해시 계산"""
        try:
            with open(filepath, 'rb') as f:
                return hashlib.md5(f.read()).hexdigest()
        except:
            return ""
    
    def is_cached(self, filepath: str) -> bool:
        """파일이 캐시되어 있는지 확인"""
        file_hash = self.get_file_hash(filepath)
        cache_file = os.path.join(self.cache_dir, f"{file_hash}.json")
        return os.path.exists(cache_file)
    
    def get_cached_summary(self, filepath: str) -> Optional[str]:
        """캐시된 요약 조회"""
        file_hash = self.get_file_hash(filepath)
        cache_file = os.path.join(self.cache_dir, f"{file_hash}.json")
        
        if not os.path.exists(cache_file):
            return None
        
        try:
            with open(cache_file, 'r', encoding='utf-8') as f:
                cache_data = json.load(f)
            return cache_data.get("summary", "")
        except:
            return None
    
    def cache_summary(self, filepath: str, summary: str):
        """요약을 캐시에 저장"""
        file_hash = self.get_file_hash(filepath)
        cache_file = os.path.join(self.cache_dir, f"{file_hash}.json")
        
        cache_data = {
            "filepath": filepath,
            "summary": summary,
            "cached_at": datetime.now().isoformat(),
            "file_hash": file_hash
        }
        
        try:
            with open(cache_file, 'w', encoding='utf-8') as f:
                json.dump(cache_data, f, indent=2, ensure_ascii=False)
        except:
            pass
    
    def summarize_content(self, content: str, max_lines: int = 10) -> str:
        """컨텐츠 요약"""
        lines = content.split('\n')
        
        if len(lines) <= max_lines:
            return content
        
        # 첫 5줄 + 마지막 5줄
        summary_lines = lines[:5] + ["...", f"[{len(lines) - 10} lines omitted]", "..."] + lines[-5:]
        return '\n'.join(summary_lines)
    
    def get_file_priority(self, filepath: str, current_task: str = None) -> int:
        """파일 우선순위 계산"""
        filename = os.path.basename(filepath)
        
        # P0: 핵심 파일 (항상 유지)
        if filename in ["feature.spec.md", "feature.tasks.md"]:
            return 0
        
        # P1: 현재 작업 관련 (유지)
        if current_task and current_task.lower() in filename.lower():
            return 1
        
        # P2: 완료된 artifact (요약)
        if filename.endswith('.md') and any(x in filename for x in ['design', 'dev', 'test']):
            return 2
        
        # P3: 로그 및 기타 (제거 대상)
        if filename.endswith('.log') or filename.startswith('temp'):
            return 3
        
        return 2  # 기본값
    
    def optimize_context(self, current_task: str = None) -> Dict:
        """컨텍스트 최적화"""
        context_data = {
            "optimized_at": datetime.now().isoformat(),
            "current_task": current_task,
            "files": [],
            "total_size": 0,
            "original_size": 0,
            "compression_ratio": 0
        }
        
        # feature 디렉토리의 모든 파일 스캔
        for root, dirs, files in os.walk(self.feature_dir):
            for file in files:
                filepath = os.path.join(root, file)
                
                try:
                    with open(filepath, 'r', encoding='utf-8') as f:
                        content = f.read()
                    
                    original_size = len(content)
                    context_data["original_size"] += original_size
                    
                    priority = self.get_file_priority(filepath, current_task)
                    
                    # 우선순위에 따른 처리
                    if priority == 0:
                        # P0: 전체 유지
                        processed_content = content
                    elif priority == 1:
                        # P1: 전체 유지
                        processed_content = content
                    elif priority == 2:
                        # P2: 요약 또는 캐시 사용
                        cached_summary = self.get_cached_summary(filepath)
                        if cached_summary:
                            processed_content = cached_summary
                        else:
                            processed_content = self.summarize_content(content)
                            self.cache_summary(filepath, processed_content)
                    else:
                        # P3: 제외
                        continue
                    
                    file_info = {
                        "path": filepath,
                        "priority": priority,
                        "original_size": original_size,
                        "processed_size": len(processed_content),
                        "content": processed_content
                    }
                    
                    context_data["files"].append(file_info)
                    context_data["total_size"] += len(processed_content)
                    
                except:
                    continue
        
        # 압축률 계산
        if context_data["original_size"] > 0:
            context_data["compression_ratio"] = (
                1 - context_data["total_size"] / context_data["original_size"]
            ) * 100
        
        # 크기 제한 적용
        if context_data["total_size"] > self.max_context_size:
            context_data = self._apply_size_limit(context_data)
        
        return context_data
    
    def _apply_size_limit(self, context_data: Dict) -> Dict:
        """크기 제한 적용"""
        # 우선순위 순으로 정렬
        files = sorted(context_data["files"], key=lambda x: x["priority"])
        
        limited_files = []
        current_size = 0
        
        for file_info in files:
            if current_size + file_info["processed_size"] <= self.max_context_size:
                limited_files.append(file_info)
                current_size += file_info["processed_size"]
            elif file_info["priority"] == 0:
                # P0 파일은 강제 포함 (추가 요약)
                content = file_info["content"]
                if len(content) > 1000:
                    content = self.summarize_content(content, 5)
                
                file_info["content"] = content
                file_info["processed_size"] = len(content)
                limited_files.append(file_info)
                current_size += file_info["processed_size"]
        
        context_data["files"] = limited_files
        context_data["total_size"] = current_size
        context_data["size_limited"] = True
        
        return context_data
    
    def generate_context_report(self, context_data: Dict) -> str:
        """컨텍스트 최적화 리포트 생성"""
        report = f"""# Context Optimization Report

## Summary
- Optimization Time: {context_data['optimized_at']}
- Current Task: {context_data.get('current_task', 'N/A')}
- Files Processed: {len(context_data['files'])}
- Original Size: {context_data['original_size']:,} bytes
- Optimized Size: {context_data['total_size']:,} bytes
- Compression Ratio: {context_data['compression_ratio']:.1f}%

## File Breakdown
"""
        
        for file_info in context_data["files"]:
            priority_name = ["P0-Critical", "P1-Current", "P2-Summary", "P3-Excluded"][file_info["priority"]]
            compression = (1 - file_info["processed_size"] / file_info["original_size"]) * 100 if file_info["original_size"] > 0 else 0
            
            report += f"- {file_info['path']}\n"
            report += f"  - Priority: {priority_name}\n"
            report += f"  - Size: {file_info['original_size']:,} → {file_info['processed_size']:,} bytes ({compression:.1f}% compressed)\n\n"
        
        return report
    
    def save_optimized_context(self, context_data: Dict) -> str:
        """최적화된 컨텍스트 저장"""
        output_file = os.path.join(self.feature_dir, "feature.context.optimized.json")
        
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(context_data, f, indent=2, ensure_ascii=False)
        
        # 리포트도 저장
        report = self.generate_context_report(context_data)
        report_file = os.path.join(self.feature_dir, "feature.context.report.md")
        
        with open(report_file, 'w', encoding='utf-8') as f:
            f.write(report)
        
        return output_file

def main():
    if len(sys.argv) < 2:
        print("Usage: python context-optimizer.py <feature_dir> [current_task]")
        sys.exit(1)
    
    feature_dir = sys.argv[1]
    current_task = sys.argv[2] if len(sys.argv) > 2 else None
    
    if not os.path.exists(feature_dir):
        print(f"Error: Feature directory not found: {feature_dir}")
        sys.exit(1)
    
    optimizer = ContextOptimizer(feature_dir)
    
    print("Optimizing context...")
    context_data = optimizer.optimize_context(current_task)
    
    # 결과 저장
    output_file = optimizer.save_optimized_context(context_data)
    
    # 결과 출력
    print("Context Optimization Complete")
    print(f"Original Size: {context_data['original_size']:,} bytes")
    print(f"Optimized Size: {context_data['total_size']:,} bytes")
    print(f"Compression Ratio: {context_data['compression_ratio']:.1f}%")
    print(f"Files Processed: {len(context_data['files'])}")
    print(f"Output: {output_file}")

if __name__ == "__main__":
    main()