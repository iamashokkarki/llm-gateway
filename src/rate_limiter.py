import time
from collections import defaultdict
from typing import Optional


class RateLimiter:
    
    def __init__(self):
        self.requests = defaultdict(list)
        
        self.limits = {
            "free": {
                "requests_per_minute": 5,
                "requests_per_hour": 20,
                "requests_per_day": 100
            },
            "basic": {
                "requests_per_minute": 20,
                "requests_per_hour": 100,
                "requests_per_day": 1000
            },
            "premium": {
                "requests_per_minute": 60,
                "requests_per_hour": 500,
                "requests_per_day": 10000
            }
        }
        
        print("Rate limiter initialized")
    
    def check_rate_limit(self, user_id: str, tier: str = "free") -> dict:
        
        limits = self.limits.get(tier, self.limits["free"])
        
        now = time.time()
        
        user_requests = self.requests[user_id]
        
        one_day_ago = now - 86400  # 86400 seconds = 1 day
        user_requests = [ts for ts in user_requests if ts > one_day_ago]
        self.requests[user_id] = user_requests
        
        one_minute_ago = now - 60
        recent_minute = [ts for ts in user_requests if ts > one_minute_ago]
        
        if len(recent_minute) >= limits["requests_per_minute"]:
            return {
                "allowed": False,
                "reason": f"Rate limit exceeded: {limits['requests_per_minute']} requests per minute",
                "retry_after": 60,
                "current_count": len(recent_minute),
                "limit": limits["requests_per_minute"]
            }
        
        one_hour_ago = now - 3600
        recent_hour = [ts for ts in user_requests if ts > one_hour_ago]
        
        if len(recent_hour) >= limits["requests_per_hour"]:
            return {
                "allowed": False,
                "reason": f"Rate limit exceeded: {limits['requests_per_hour']} requests per hour",
                "retry_after": 3600,
                "current_count": len(recent_hour),
                "limit": limits["requests_per_hour"]
            }
        
        if len(user_requests) >= limits["requests_per_day"]:
            return {
                "allowed": False,
                "reason": f"Rate limit exceeded: {limits['requests_per_day']} requests per day",
                "retry_after": 86400,
                "current_count": len(user_requests),
                "limit": limits["requests_per_day"]
            }
        
        self.requests[user_id].append(now)
        
        return {
            "allowed": True,
            "reason": "OK",
            "remaining_minute": limits["requests_per_minute"] - len(recent_minute) - 1,
            "remaining_hour": limits["requests_per_hour"] - len(recent_hour) - 1,
            "remaining_day": limits["requests_per_day"] - len(user_requests) - 1
        }
    
    def get_user_stats(self, user_id: str) -> dict:        
        now = time.time()
        user_requests = self.requests.get(user_id, [])
        
        one_minute_ago = now - 60
        one_hour_ago = now - 3600
        
        return {
            "total_requests": len(user_requests),
            "requests_last_minute": len([ts for ts in user_requests if ts > one_minute_ago]),
            "requests_last_hour": len([ts for ts in user_requests if ts > one_hour_ago]),
            "requests_last_day": len(user_requests)
        }
    
    def reset_user(self, user_id: str):
        if user_id in self.requests:
            del self.requests[user_id]
            return True
        return False