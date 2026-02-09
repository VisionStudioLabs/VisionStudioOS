
import time
import hashlib
from typing import Any, Optional

class IntelligentCache:
    def __init__(self, max_size=1000, ttl=300):
        self.cache = {}
        self.access_times = {}
        self.max_size = max_size
        self.ttl = ttl
        
    def _generate_key(self, func_name: str, args: tuple, kwargs: dict) -> str:
        """Generate cache key"""
        key_data = f"{func_name}:{str(args)}:{str(sorted(kwargs.items()))}"
        return hashlib.md5(key_data.encode()).hexdigest()
    
    def get(self, key: str) -> Optional[Any]:
        """Get cached value"""
        if key in self.cache:
            value, timestamp = self.cache[key]
            if time.time() - timestamp < self.ttl:
                self.access_times[key] = time.time()
                return value
            else:
                del self.cache[key]
                if key in self.access_times:
                    del self.access_times[key]
        return None
    
    def set(self, key: str, value: Any):
        """Set cached value with LRU eviction"""
        if len(self.cache) >= self.max_size:
            # Remove least recently used
            lru_key = min(self.access_times.keys(), key=lambda k: self.access_times[k])
            del self.cache[lru_key]
            del self.access_times[lru_key]
        
        self.cache[key] = (value, time.time())
        self.access_times[key] = time.time()
    
    def cached_call(self, func, *args, **kwargs):
        """Execute function with caching"""
        key = self._generate_key(func.__name__, args, kwargs)
        result = self.get(key)
        if result is None:
            result = func(*args, **kwargs)
            self.set(key, result)
        return result

# Global intelligent cache
intelligent_cache = IntelligentCache()
