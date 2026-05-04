import hashlib
import json
import redis
from typing import Optional


class CacheManager:
    
    def __init__(self, redis_url="redis://localhost:6379", enabled=True):
        self.enabled = enabled
        
        if not enabled:
            print("Cache disabled")
            self.redis_client = None
            return
        
        try:
            self.redis_client = redis.from_url(
                redis_url,
                decode_responses=True 
            )
            
            self.redis_client.ping()
            print("Cache connected to Redis")
            
        except Exception as e:
            print(f"Cache disabled - Redis connection failed: {e}")
            print("  Tip: Make sure Redis is running (redis-cli ping)")
            self.enabled = False
            self.redis_client = None
    
    def _make_cache_key(self, prompt, provider, model):
        
        key_string = f"{prompt}|{provider}|{model}"
        
        hash_value = hashlib.md5(key_string.encode()).hexdigest()
        
        return f"cache:{hash_value}"
    
    def get(self, prompt, provider, model):
        
        if not self.enabled:
            return None
        
        try:
            key = self._make_cache_key(prompt, provider, model)
            
            cached_data = self.redis_client.get(key)
            
            if cached_data:
                result = json.loads(cached_data)
                print(f"Cache hit! Saved ${result.get('cost', 0)}")
                
                result['cached'] = True
                return result
            
            return None
            
        except Exception as e:
            print(f"Cache read error: {e}")
            return None
    
    def set(self, prompt, provider, model, response_data, ttl=3600):
        
        if not self.enabled:
            return
        
        try:
            key = self._make_cache_key(prompt, provider, model)
            
            cache_value = json.dumps(response_data)
            
            self.redis_client.setex(
                key,
                ttl,
                cache_value
            )
            
            print(f"Cached response (expires in {ttl}s)")
            
        except Exception as e:
            print(f"Cache write error: {e}")
    
    def clear_all(self):
        if not self.enabled:
            return
        
        try:
            keys = self.redis_client.keys("cache:*")
            
            if keys:
                self.redis_client.delete(*keys)
                print(f"Cleared {len(keys)} cached responses")
            else:
                print("Cache already empty")
                
        except Exception as e:
            print(f"Cache clear error: {e}")
    
    def get_stats(self):
        if not self.enabled:
            return {"enabled": False}
        
        try:
            keys = self.redis_client.keys("cache:*")
            
            return {
                "enabled": True,
                "cached_responses": len(keys),
                "memory_used": self.redis_client.info()["used_memory_human"]
            }
            
        except Exception as e:
            print(f"Stats error: {e}")
            return {"enabled": True, "error": str(e)}