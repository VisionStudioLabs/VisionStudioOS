#!/usr/bin/env python3
"""
Vision OS Plugin System - Zero-to-One Strategy
Extensible validation system with plugin architecture
"""

import yaml
import subprocess
import json
from pathlib import Path
from typing import Dict, Any, List

class PluginSystem:
    def __init__(self):
        self.plugins_dir = Path(__file__).parent.parent / 'plugins'
        self.plugins = {}
        self.load_plugins()
    
    def load_plugins(self):
        """Load all plugins from plugins directory"""
        if not self.plugins_dir.exists():
            return
        
        for category_dir in self.plugins_dir.iterdir():
            if category_dir.is_dir():
                for plugin_file in category_dir.glob('*.plugin.yaml'):
                    plugin = self.load_plugin(plugin_file)
                    if plugin:
                        plugin_id = f"{category_dir.name}.{plugin_file.stem}"
                        self.plugins[plugin_id] = plugin
    
    def load_plugin(self, plugin_file: Path) -> Dict[str, Any]:
        """Load single plugin configuration"""
        try:
            with open(plugin_file, 'r', encoding='utf-8') as f:
                return yaml.safe_load(f)
        except Exception:
            return None
    
    def execute_plugin(self, plugin_id: str, target: Path) -> Dict[str, Any]:
        """Execute a plugin and return results"""
        if plugin_id not in self.plugins:
            return {'error': 'Plugin not found', 'score': 0}
        
        plugin = self.plugins[plugin_id]
        
        # Check if tool is available
        tool = plugin.get('tool')
        if not self.check_tool_available(tool):
            return {'error': f'Tool {tool} not installed', 'score': 0}
        
        # Execute command
        command = self.build_command(plugin, target)
        result = self.run_command(command, plugin.get('timeout', 60))
        
        # Parse result
        score = self.parse_result(result, plugin)
        
        return {
            'plugin': plugin_id,
            'tool': tool,
            'score': score,
            'raw_output': result.get('stdout', '')[:500]
        }
    
    def check_tool_available(self, tool: str) -> bool:
        """Check if tool is installed (Windows-safe via python -m)"""
        import sys as _sys
        try:
            result = subprocess.run(
                [_sys.executable, '-m', tool, '--version'],
                capture_output=True, timeout=5
            )
            return result.returncode == 0
        except Exception:
            # Fallback: try direct invocation
            try:
                subprocess.run([tool, '--version'], capture_output=True, timeout=5)
                return True
            except Exception:
                return False
    
    def build_command(self, plugin: Dict, target: Path) -> List[str]:
        """Build command from plugin config — use sys.executable for Python tools"""
        import sys as _sys
        tool = plugin['tool']
        # Python-based tools: invoke via sys.executable -m <tool>
        python_tools = {'pylint', 'mypy', 'bandit', 'black', 'isort', 'autopep8', 'autoflake', 'safety', 'pip_audit'}
        if tool in python_tools:
            cmd = [_sys.executable, '-m', tool]
        else:
            cmd = [tool]
        
        for arg in plugin.get('args', []):
            if '{target}' in arg:
                cmd.append(arg.replace('{target}', str(target)))
            else:
                cmd.append(arg)
        
        return cmd
    
    def run_command(self, command: List[str], timeout: int) -> Dict[str, Any]:
        """Run command and capture output"""
        try:
            result = subprocess.run(
                command,
                capture_output=True,
                text=True,
                timeout=timeout
            )
            return {
                'returncode': result.returncode,
                'stdout': result.stdout,
                'stderr': result.stderr
            }
        except subprocess.TimeoutExpired:
            return {'returncode': -1, 'stdout': '', 'stderr': 'Timeout'}
        except Exception as e:
            return {'returncode': -1, 'stdout': '', 'stderr': str(e)}
    
    def parse_result(self, result: Dict, plugin: Dict) -> float:
        """Parse result based on plugin config"""
        parser = plugin.get('parser', {})
        parser_type = parser.get('type', 'returncode')
        
        if parser_type == 'returncode':
            return 100 if result['returncode'] == 0 else 0
        
        elif parser_type == 'json':
            try:
                data = json.loads(result['stdout'])
                score_path = parser.get('score_path', 'score')
                score = self.get_nested_value(data, score_path)
                return float(score) if score else 0
            except:
                return 0
        
        elif parser_type == 'regex':
            import re
            pattern = parser.get('pattern', '')
            match = re.search(pattern, result['stdout'])
            if match:
                return float(match.group(1))
            return 0
        
        elif parser_type == 'count':
            keyword = parser.get('keyword', 'error')
            count = result['stdout'].count(keyword)
            max_count = parser.get('max_count', 10)
            score = max(0, 100 - (count * 100 / max_count))
            return score
        
        return 0
    
    def get_nested_value(self, data: Dict, path: str) -> Any:
        """Get nested value from dict using dot notation"""
        keys = path.split('.')
        value = data
        for key in keys:
            if isinstance(value, dict):
                value = value.get(key)
            else:
                return None
        return value
    
    def execute_category(self, category: str, target: Path) -> Dict[str, Any]:
        """Execute all plugins in a category"""
        results = {}
        
        for plugin_id, plugin in self.plugins.items():
            if plugin_id.startswith(f"{category}."):
                result = self.execute_plugin(plugin_id, target)
                results[plugin_id] = result
        
        if results:
            avg_score = sum(r['score'] for r in results.values()) / len(results)
            return {
                'category': category,
                'plugins': results,
                'average_score': avg_score
            }
        
        return {'category': category, 'plugins': {}, 'average_score': 0}
    
    def list_plugins(self) -> List[str]:
        """List all available plugins"""
        return list(self.plugins.keys())

def main():
    import sys
    
    system = PluginSystem()
    
    if len(sys.argv) < 2:
        print("Available plugins:")
        for plugin_id in system.list_plugins():
            print(f"  - {plugin_id}")
        sys.exit(0)
    
    if len(sys.argv) < 3:
        print("Usage: python plugin_system.py <plugin_id|category> <target>")
        sys.exit(1)
    
    plugin_or_category = sys.argv[1]
    target = Path(sys.argv[2])
    
    if '.' in plugin_or_category:
        # Execute single plugin
        result = system.execute_plugin(plugin_or_category, target)
        print(json.dumps(result, indent=2))
    else:
        # Execute category
        result = system.execute_category(plugin_or_category, target)
        print(json.dumps(result, indent=2))

if __name__ == "__main__":
    main()
