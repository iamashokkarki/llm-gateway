import sys
import os
sys.path.append('.')

from src.cache_manager import CacheManager

def test_cache():
    print("Testing Cache Manager")
    print("-" * 50)
    
    cache = CacheManager()
    
    if not cache.enabled:
        print("Cache not available (Redis not running)")
        print("   Start Redis with: redis-server")
        print("   Or: brew services start redis")
        return
    
    print("\n[1] Clearing cache")
    cache.clear_all()
    
    print("\n[2] Testing cache miss")
    result = cache.get("Hello", "openai", "gpt-3.5-turbo")
    
    if result is None:
        print("Cache miss (expected - cache is empty)")
    else:
        print("Should be cache miss")
    
    print("\n[3] Saving to cache...")
    test_response = {
        "text": "Hello",
        "model": "gpt-3.5-turbo",
        "tokens": {"input": 5, "output": 2, "total": 7},
        "cost": 0.00001
    }
    
    cache.set("Hello", "openai", "gpt-3.5-turbo", test_response)
    
    print("\n[4] Testing cache hit")
    cached = cache.get("Hello", "openai", "gpt-3.5-turbo")
    
    if cached:
        print("Cache hit")
        print(f"  Response: {cached['text']}")
        print(f"  Cached: {cached.get('cached', False)}")
    else:
        print("Should be cache hit")
    
    print("\n[5] Testing different prompt")
    result = cache.get("Hi", "openai", "gpt-3.5-turbo")
    
    if result is None:
        print("Cache miss for different prompt (correct)")
    else:
        print("Different prompts should not share cache")
    
    print("\n[6] Cache stats:")
    stats = cache.get_stats()
    print(f"  {stats}")
    
    print("\nCache tests complete!")

if __name__ == "__main__":
    test_cache()