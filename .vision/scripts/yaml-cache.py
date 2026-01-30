#!/usr/bin/env python3
"""
YAML Cache - Cache parsed YAML files for faster access
"""

import hashlib
import json
import yaml
from pathlib import Path
from datetime import datetime

class YAMLCache:
    def __init__(self, cache_dir=".vision/cache"):
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(parents=True, exist_ok=True)
    
    def load(self, yaml_file):
        """Load YAML with caching"""
        yaml_path = Path(yaml_file)
        
        if not yaml_path.exists():
            return None
        
        # Check cache
        cache_key = self._get_cache_key(yaml_path)
        cache_file = self.cache_dir / f"{cache_key}.json"
        
        # Validate cache
        if cache_file.exists():
            yaml_mtime = yaml_path.stat().st_mtime
            cache_mtime = cache_file.stat().st_mtime
            
            if cache_mtime >= yaml_mtime:
                # Cache is fresh
                return json.loads(cache_file.read_text())
        
        # Parse and cache
        data = yaml.safe_load(yaml_path.read_text())
        cache_file.write_text(json.dumps(data, indent=2))
        
        return data
    
    def _get_cache_key(self, yaml_path):
        """Generate cache key from file path"""
        return hashlib.md5(str(yaml_path).encode()).hexdigest()
    
    def clear(self):
        """Clear all cache"""
        for cache_file in self.cache_dir.glob("*.json"):
            cache_file.unlink()

# Global cache instance
_cache = YAMLCache()

def load_yaml(yaml_file):
    """Load YAML with caching"""
    return _cache.load(yaml_file)

def clear_cache():
    """Clear YAML cache"""
    _cache.clear()

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "clear":
        clear_cache()
        print("Cache cleared")
    else:
        print("Usage: python yaml-cache.py clear")
