#!/usr/bin/env python3
import redis
import json
import time
from functools import wraps

class CacheManager:
    def __init__(self, redis_url='redis://localhost:6379'):
        try:
            self.redis_client = redis.from_url(redis_url)
            self.redis_client.ping()
            self.enabled = True
        except:
            self.enabled = False
            print("[WARNING] Redis not available, caching disabled")
    
    def cache_response(self, key, data, ttl=300):
        """Cache response data"""
        if self.enabled:
            try:
                self.redis_client.setex(key, ttl, json.dumps(data))
                return True
            except:
                return False
        return False
    
    def get_cached_response(self, key):
        """Get cached response"""
        if self.enabled:
            try:
                cached = self.redis_client.get(key)
                if cached:
                    return json.loads(cached)
            except:
                pass
        return None
    
    def invalidate_cache(self, pattern):
        """Invalidate cache by pattern"""
        if self.enabled:
            try:
                keys = self.redis_client.keys(pattern)
                if keys:
                    self.redis_client.delete(*keys)
                return True
            except:
                return False
        return False

# Cache decorator
def cached(ttl=300, key_prefix="api"):
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            cache = CacheManager()
            
            # Generate cache key
            cache_key = f"{key_prefix}:{f.__name__}:{hash(str(args) + str(kwargs))}"
            
            # Try to get from cache
            cached_result = cache.get_cached_response(cache_key)
            if cached_result:
                return cached_result
            
            # Execute function and cache result
            result = f(*args, **kwargs)
            cache.cache_response(cache_key, result, ttl)
            
            return result
        return decorated_function
    return decorator
