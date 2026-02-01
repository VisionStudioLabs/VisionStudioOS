#!/usr/bin/env python3
"""
Context Manager
Vision OS v4.1 - Week 1 Implementation

Session state preservation, context optimization, and recovery mechanisms
"""

import os
import sys
import json
import hashlib
import shutil
from pathlib import Path
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any

class ContextManager:
    def __init__(self, feature_dir: str):
        self.feature_dir = Path(feature_dir)
        self.root_dir = Path(__file__).parent.parent.parent
        self.sessions_dir = self.root_dir / ".vision" / "sessions"
        self.sessions_dir.mkdir(exist_ok=True)
        
        # Context limits
        self.max_context_size_kb = 100
        self.max_session_files = 10
        
        # Current session
        self.session_id = self._generate_session_id()
        self.session_file = self.sessions_dir / f"{self.session_id}.json"
        
        # Context cache
        self.context_cache = {}
        
    def _generate_session_id(self) -> str:
        """Generate unique session ID"""
        timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        feature_hash = hashlib.md5(str(self.feature_dir).encode()).hexdigest()[:8]
        return f"{timestamp}-{feature_hash}"
        
    def save_session(self, context: Dict) -> str:
        """Save session context"""
        session_data = {
            "session_id": self.session_id,
            "feature_dir": str(self.feature_dir),
            "timestamp": datetime.now().isoformat(),
            "context": context,
            "metadata": {
                "context_size_kb": self._calculate_context_size(context),
                "file_count": len(context.get('files', {})),
                "task_count": len(context.get('tasks', []))
            }
        }
        
        try:
            with open(self.session_file, 'w', encoding='utf-8') as f:
                json.dump(session_data, f, indent=2, ensure_ascii=False)
            
            print(f"💾 Session saved: {self.session_id}")
            return self.session_id
            
        except Exception as e:
            print(f"❌ Failed to save session: {e}")
            return ""
            
    def restore_session(self, session_id: str = None) -> Optional[Dict]:
        """Restore session context"""
        if not session_id:
            session_id = self._find_latest_session()
            
        if not session_id:
            print("No sessions found to restore")
            return None
            
        session_file = self.sessions_dir / f"{session_id}.json"
        
        if not session_file.exists():
            print(f"Session file not found: {session_id}")
            return None
            
        try:
            with open(session_file, 'r', encoding='utf-8') as f:
                session_data = json.load(f)
                
            context = session_data.get('context', {})
            metadata = session_data.get('metadata', {})
            
            print(f"🔄 Session restored: {session_id}")
            print(f"   Context size: {metadata.get('context_size_kb', 0)} KB")
            print(f"   Files: {metadata.get('file_count', 0)}")
            print(f"   Tasks: {metadata.get('task_count', 0)}")
            
            return context
            
        except Exception as e:
            print(f"❌ Failed to restore session: {e}")
            return None
            
    def optimize_context(self, context: Dict) -> Dict:
        """Optimize context size by removing redundant information"""
        optimized = context.copy()
        
        # Priority-based optimization
        # P0: Keep essential files (feature.spec.md, feature.tasks.md)
        # P1: Keep current work artifacts
        # P2: Summarize completed artifacts
        # P3: Remove old logs and temporary files
        
        if 'files' in optimized:
            optimized['files'] = self._optimize_files(optimized['files'])
            
        if 'logs' in optimized:
            optimized['logs'] = self._optimize_logs(optimized['logs'])
            
        if 'artifacts' in optimized:
            optimized['artifacts'] = self._optimize_artifacts(optimized['artifacts'])
            
        # Calculate size reduction
        original_size = self._calculate_context_size(context)
        optimized_size = self._calculate_context_size(optimized)
        reduction_pct = ((original_size - optimized_size) / original_size * 100) if original_size > 0 else 0
        
        print(f"🗜️  Context optimized: {original_size} KB → {optimized_size} KB ({reduction_pct:.1f}% reduction)")
        
        return optimized
        
    def _optimize_files(self, files: Dict) -> Dict:
        """Optimize file content based on priority"""
        optimized_files = {}
        
        # P0: Essential files (keep full content)
        essential_files = ['feature.spec.md', 'feature.tasks.md', 'feature.approval.md']
        
        # P1: Current work files (keep full content)
        current_work_patterns = ['design.tokens', 'dev.scaffold', 'test.plan']
        
        for file_path, content in files.items():
            file_name = Path(file_path).name.lower()
            
            # P0: Keep essential files unchanged
            if any(essential in file_name for essential in essential_files):
                optimized_files[file_path] = content
                continue
                
            # P1: Keep current work files unchanged
            if any(pattern in file_name for pattern in current_work_patterns):
                optimized_files[file_path] = content
                continue
                
            # P2: Summarize completed artifacts
            if file_name.endswith('.md'):
                optimized_files[file_path] = self._summarize_markdown(content)
            elif file_name.endswith('.json'):
                optimized_files[file_path] = self._summarize_json(content)
            else:
                # P3: Remove or heavily compress other files
                if len(content) > 1000:  # Only keep if small
                    optimized_files[file_path] = content[:500] + "\n... (truncated)"
                else:
                    optimized_files[file_path] = content
                    
        return optimized_files
        
    def _optimize_logs(self, logs: List) -> List:
        """Keep only recent and important logs"""
        if not logs:
            return logs
            
        # Keep last 10 logs and any error logs
        recent_logs = logs[-10:]
        error_logs = [log for log in logs[:-10] if 'error' in str(log).lower() or 'fail' in str(log).lower()]
        
        return error_logs + recent_logs
        
    def _optimize_artifacts(self, artifacts: Dict) -> Dict:
        """Optimize artifact storage"""
        optimized = {}
        
        for key, value in artifacts.items():
            if isinstance(value, str) and len(value) > 2000:
                # Keep first and last parts of large text
                lines = value.split('\n')
                if len(lines) > 20:
                    optimized[key] = '\n'.join(lines[:10]) + '\n... (content truncated) ...\n' + '\n'.join(lines[-5:])
                else:
                    optimized[key] = value[:1000] + '\n... (truncated)'
            else:
                optimized[key] = value
                
        return optimized
        
    def _summarize_markdown(self, content: str) -> str:
        """Summarize markdown content"""
        lines = content.split('\n')
        
        # Keep headers and first paragraph of each section
        summary_lines = []
        current_section = []
        
        for line in lines:
            if line.startswith('#'):  # Header
                if current_section:
                    # Add first non-empty line of previous section
                    for section_line in current_section:
                        if section_line.strip():
                            summary_lines.append(section_line)
                            break
                    current_section = []
                summary_lines.append(line)
            else:
                current_section.append(line)
                
        # Handle last section
        if current_section:
            for section_line in current_section:
                if section_line.strip():
                    summary_lines.append(section_line)
                    break
                    
        return '\n'.join(summary_lines)
        
    def _summarize_json(self, content: str) -> str:
        """Summarize JSON content"""
        try:
            data = json.loads(content)
            
            # Create summary with key information
            summary = {}
            
            if isinstance(data, dict):
                # Keep structure but limit content
                for key, value in data.items():
                    if isinstance(value, list):
                        summary[key] = f"[{len(value)} items]"
                    elif isinstance(value, dict):
                        summary[key] = f"{{object with {len(value)} keys}}"
                    elif isinstance(value, str) and len(value) > 100:
                        summary[key] = value[:100] + "..."
                    else:
                        summary[key] = value
            else:
                summary = {"summary": f"Data type: {type(data).__name__}"}
                
            return json.dumps(summary, indent=2)
            
        except:
            # If not valid JSON, treat as text
            return content[:200] + "..." if len(content) > 200 else content
            
    def _calculate_context_size(self, context: Dict) -> float:
        """Calculate context size in KB"""
        try:
            context_str = json.dumps(context, ensure_ascii=False)
            return len(context_str.encode('utf-8')) / 1024
        except:
            return 0.0
            
    def _find_latest_session(self) -> Optional[str]:
        """Find the latest session for current feature"""
        feature_hash = hashlib.md5(str(self.feature_dir).encode()).hexdigest()[:8]
        
        matching_sessions = []
        for session_file in self.sessions_dir.glob("*.json"):
            if feature_hash in session_file.stem:
                matching_sessions.append(session_file.stem)
                
        if matching_sessions:
            # Sort by timestamp (newest first)
            matching_sessions.sort(reverse=True)
            return matching_sessions[0]
            
        return None
        
    def list_sessions(self) -> List[Dict]:
        """List all available sessions"""
        sessions = []
        
        for session_file in self.sessions_dir.glob("*.json"):
            try:
                with open(session_file, 'r', encoding='utf-8') as f:
                    session_data = json.load(f)
                    
                sessions.append({
                    "session_id": session_data.get('session_id'),
                    "feature_dir": session_data.get('feature_dir'),
                    "timestamp": session_data.get('timestamp'),
                    "metadata": session_data.get('metadata', {})
                })
            except:
                continue
                
        # Sort by timestamp (newest first)
        sessions.sort(key=lambda x: x.get('timestamp', ''), reverse=True)
        return sessions
        
    def prune_sessions(self):
        """Remove old sessions to maintain storage limits"""
        sessions = self.list_sessions()
        
        if len(sessions) <= self.max_session_files:
            return
            
        # Keep newest sessions, remove oldest
        sessions_to_remove = sessions[self.max_session_files:]
        
        for session in sessions_to_remove:
            session_file = self.sessions_dir / f"{session['session_id']}.json"
            try:
                session_file.unlink()
                print(f"🗑️  Removed old session: {session['session_id']}")
            except Exception as e:
                print(f"Warning: Could not remove session {session['session_id']}: {e}")
                
    def recover_from_interruption(self) -> Optional[Dict]:
        """Recover from interrupted execution"""
        print("🔄 Checking for interrupted execution...")
        
        # Look for recent session
        latest_session = self._find_latest_session()
        if not latest_session:
            print("No previous session found")
            return None
            
        # Check if session is recent (within last hour)
        try:
            timestamp_str = latest_session.split('-')[0] + '-' + latest_session.split('-')[1]
            session_time = datetime.strptime(timestamp_str, "%Y%m%d-%H%M%S")
            
            if datetime.now() - session_time > timedelta(hours=1):
                print("Previous session too old, starting fresh")
                return None
                
        except:
            print("Could not parse session timestamp")
            return None
            
        # Restore session
        context = self.restore_session(latest_session)
        if context:
            print("✅ Recovered from previous session")
            return context
        else:
            print("❌ Could not recover session")
            return None
            
    def create_checkpoint(self, context: Dict, checkpoint_name: str = "auto"):
        """Create a checkpoint of current state"""
        checkpoint_id = f"{self.session_id}-{checkpoint_name}"
        checkpoint_file = self.sessions_dir / f"{checkpoint_id}.json"
        
        checkpoint_data = {
            "checkpoint_id": checkpoint_id,
            "session_id": self.session_id,
            "feature_dir": str(self.feature_dir),
            "timestamp": datetime.now().isoformat(),
            "checkpoint_name": checkpoint_name,
            "context": context
        }
        
        try:
            with open(checkpoint_file, 'w', encoding='utf-8') as f:
                json.dump(checkpoint_data, f, indent=2, ensure_ascii=False)
            
            print(f"📍 Checkpoint created: {checkpoint_name}")
            return checkpoint_id
            
        except Exception as e:
            print(f"❌ Failed to create checkpoint: {e}")
            return None

def main():
    """CLI entry point for testing"""
    if len(sys.argv) < 2:
        print("Usage: python context-manager.py <feature_dir> [command]")
        print("Commands: save, restore, list, prune, optimize")
        sys.exit(1)
        
    feature_dir = sys.argv[1]
    command = sys.argv[2] if len(sys.argv) > 2 else "list"
    
    manager = ContextManager(feature_dir)
    
    if command == "save":
        # Test save with sample context
        test_context = {
            "files": {
                "feature.spec.md": "# Test Feature\n\nThis is a test feature...",
                "feature.tasks.md": "## Tasks\n\n1. Task 1\n2. Task 2"
            },
            "tasks": [
                {"id": "TASK-001", "status": "completed"},
                {"id": "TASK-002", "status": "in_progress"}
            ],
            "logs": ["Started execution", "Completed task 1"]
        }
        
        session_id = manager.save_session(test_context)
        print(f"Session saved: {session_id}")
        
    elif command == "restore":
        context = manager.restore_session()
        if context:
            print(f"Restored context with {len(context)} keys")
        else:
            print("No context to restore")
            
    elif command == "list":
        sessions = manager.list_sessions()
        print(f"\n📋 Available Sessions ({len(sessions)})")
        print("="*60)
        
        for session in sessions:
            metadata = session.get('metadata', {})
            print(f"ID: {session['session_id']}")
            print(f"Feature: {Path(session['feature_dir']).name}")
            print(f"Time: {session['timestamp']}")
            print(f"Size: {metadata.get('context_size_kb', 0)} KB")
            print(f"Files: {metadata.get('file_count', 0)}")
            print("-" * 40)
            
    elif command == "prune":
        manager.prune_sessions()
        print("Session pruning completed")
        
    elif command == "optimize":
        # Test optimization with sample context
        test_context = {
            "files": {
                "feature.spec.md": "# Test Feature\n\n" + "Long content " * 100,
                "old_log.txt": "Debug info " * 200
            }
        }
        
        optimized = manager.optimize_context(test_context)
        print("Context optimization completed")
        
    else:
        print(f"Unknown command: {command}")

if __name__ == "__main__":
    main()