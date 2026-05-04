from datetime import datetime, date
from collections import defaultdict
from typing import Dict, List


class CostTracker:
    
    def __init__(self):
        
        self.daily_costs = defaultdict(lambda: {"total": 0.0, "requests": 0})
        
        self.provider_costs = defaultdict(lambda: {"total": 0.0, "requests": 0})
        
        self.user_costs = defaultdict(lambda: {"total": 0.0, "requests": 0})
        
        self.all_requests = []
        
        print("Cost tracker initialized")
    
    def track_request(self, provider, model, cost, tokens, user_id=None, cached=False):
        
        today = date.today().isoformat()
        
        if not cached:
            self.daily_costs[today]["total"] += cost
            self.daily_costs[today]["requests"] += 1
            
            self.provider_costs[provider]["total"] += cost
            self.provider_costs[provider]["requests"] += 1
            
            if user_id:
                self.user_costs[user_id]["total"] += cost
                self.user_costs[user_id]["requests"] += 1
        
        request_record = {
            "timestamp": datetime.now().isoformat(),
            "provider": provider,
            "model": model,
            "cost": cost,
            "tokens": tokens,
            "user_id": user_id,
            "cached": cached,
            "date": today
        }
        
        self.all_requests.append(request_record)
    
    def get_today_cost(self):
        today = date.today().isoformat()
        return self.daily_costs[today]["total"]
    
    def get_provider_stats(self):
        return dict(self.provider_costs)
    
    def get_user_stats(self, user_id):
        return dict(self.user_costs.get(user_id, {"total": 0.0, "requests": 0}))
    
    def get_summary(self):
        total_cost = sum(day["total"] for day in self.daily_costs.values())
        total_requests = sum(day["requests"] for day in self.daily_costs.values())
        
        total_all = len(self.all_requests)
        cached_count = sum(1 for r in self.all_requests if r["cached"])
        cache_hit_rate = (cached_count / total_all * 100) if total_all > 0 else 0
        
        cached_costs = [r["cost"] for r in self.all_requests if r["cached"]]
        savings = sum(cached_costs)
        
        return {
            "total_cost": round(total_cost, 4),
            "total_requests": total_requests,
            "total_all_requests": total_all, 
            "cache_hit_rate": round(cache_hit_rate, 2),
            "cache_savings": round(savings, 4),
            "average_cost_per_request": round(total_cost / total_requests, 6) if total_requests > 0 else 0,
            "providers": dict(self.provider_costs),
            "days_tracked": len(self.daily_costs)
        }
    
    def get_recent_requests(self, limit=10):
        return self.all_requests[-limit:][::-1]