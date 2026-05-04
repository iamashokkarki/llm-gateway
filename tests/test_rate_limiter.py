import sys
import time
sys.path.append('.')

from src.rate_limiter import RateLimiter

def test_rate_limiter():
    print("Testing Rate Limiter")
    print("=" * 60)
    
    limiter = RateLimiter()
    
    print("\n[1] Testing normal usage")
    
    for i in range(3):
        result = limiter.check_rate_limit("test_user", "free")
        print(f"  Request {i+1}: {result['allowed']} - {result['reason']}")
        assert result["allowed"], "Should be allowed"
    
    print("\n[2] Testing per-minute limit (free tier = 5/min)")
    
    for i in range(5):
        result = limiter.check_rate_limit("heavy_user", "free")
    
    result = limiter.check_rate_limit("heavy_user", "free")
    print(f"  Request 6: {result['allowed']} - {result['reason']}")
    
    if not result["allowed"]:
        print(f"  Correctly blocked! Retry after: {result['retry_after']}s")
    else:
        print("  Should have been blocked")
    
    print("\n[3] Testing premium tier (60/min)")
    
    for i in range(10):
        result = limiter.check_rate_limit("premium_user", "premium")
    
    print(f"  10 requests: {result['allowed']} - {result['reason']}")
    print(f"  Remaining this minute: {result['remaining_minute']}")
    
    print("\n[4] Testing user stats")
    
    stats = limiter.get_user_stats("premium_user")
    print(f"  Total requests: {stats['total_requests']}")
    print(f"  Last minute: {stats['requests_last_minute']}")
    print(f"  Last hour: {stats['requests_last_hour']}")
    
    print("\n[5] Testing user reset")
    
    limiter.reset_user("heavy_user")
    result = limiter.check_rate_limit("heavy_user", "free")
    print(f"  After reset: {result['allowed']}")
    
    if result["allowed"]:
        print("  Reset worked")
    
    print("\n" + "=" * 60)
    print("Rate limiter tests complete")

if __name__ == "__main__":
    test_rate_limiter()