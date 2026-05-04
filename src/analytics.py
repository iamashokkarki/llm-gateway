from datetime import datetime, timedelta
from typing import Dict, List, Optional
from collections import defaultdict


class CostAnalytics:
    
    def __init__(self, cost_tracker):
        
        self.tracker = cost_tracker
    
    def get_spending_by_provider(self) -> Dict[str, Dict]:
        
        provider_stats = self.tracker.get_provider_stats()
        total_cost = sum(p["total"] for p in provider_stats.values())
        
        result = {}
        
        for provider, stats in provider_stats.items():
            result[provider] = {
                "total_cost": round(stats["total"], 4),
                "requests": stats["requests"],
                "avg_cost": round(stats["total"] / stats["requests"], 6) if stats["requests"] > 0 else 0,
                "percentage": round((stats["total"] / total_cost * 100), 2) if total_cost > 0 else 0
            }
        
        return result
    
    def get_spending_by_user(self, top_n: int = 10) -> List[Dict]:
        
        user_stats = []
        
        for user_id, stats in self.tracker.user_costs.items():
            user_stats.append({
                "user_id": user_id,
                "total_cost": round(stats["total"], 4),
                "requests": stats["requests"],
                "avg_cost_per_request": round(stats["total"] / stats["requests"], 6) if stats["requests"] > 0 else 0
            })
        
        user_stats.sort(key=lambda x: x["total_cost"], reverse=True)
        
        return user_stats[:top_n]
    
    def get_daily_spending(self, days: int = 7) -> List[Dict]:
        
        daily_data = []
        
        sorted_dates = sorted(self.tracker.daily_costs.keys(), reverse=True)
        
        for date_str in sorted_dates[:days]:
            stats = self.tracker.daily_costs[date_str]
            
            daily_data.append({
                "date": date_str,
                "cost": round(stats["total"], 4),
                "requests": stats["requests"],
                "avg_cost": round(stats["total"] / stats["requests"], 6) if stats["requests"] > 0 else 0
            })
        
        return daily_data[::-1]
    
    def get_cost_by_model(self) -> Dict[str, Dict]:
        
        model_costs = defaultdict(lambda: {"cost": 0.0, "requests": 0})
        
        for request in self.tracker.all_requests:
            if not request["cached"]:  # Only count non-cached
                model = request["model"]
                model_costs[model]["cost"] += request["cost"]
                model_costs[model]["requests"] += 1
        
        result = {}
        for model, stats in model_costs.items():
            result[model] = {
                "total_cost": round(stats["cost"], 4),
                "requests": stats["requests"],
                "avg_cost": round(stats["cost"] / stats["requests"], 6) if stats["requests"] > 0 else 0
            }
        
        return result
    
    def get_cache_impact(self) -> Dict:
        
        total_requests = len(self.tracker.all_requests)
        cached_requests = sum(1 for r in self.tracker.all_requests if r["cached"])
        
        # Calculate what cached requests would have cost
        cached_costs = [r["cost"] for r in self.tracker.all_requests if r["cached"]]
        total_cached_cost = sum(cached_costs)
        
        # Calculate actual costs (non-cached only)
        actual_costs = [r["cost"] for r in self.tracker.all_requests if not r["cached"]]
        total_actual_cost = sum(actual_costs)
        
        # What we would have paid without cache
        total_without_cache = total_actual_cost + total_cached_cost
        
        return {
            "total_requests": total_requests,
            "cached_requests": cached_requests,
            "cache_hit_rate": round((cached_requests / total_requests * 100), 2) if total_requests > 0 else 0,
            "cost_with_cache": round(total_actual_cost, 4),
            "cost_without_cache": round(total_without_cache, 4),
            "savings": round(total_cached_cost, 4),
            "savings_percentage": round((total_cached_cost / total_without_cache * 100), 2) if total_without_cache > 0 else 0
        }
    
    def get_recommendations(self) -> List[Dict]:
        
        recommendations = []
        
        cache_stats = self.get_cache_impact()
        if cache_stats["cache_hit_rate"] < 20:
            recommendations.append({
                "type": "cache",
                "priority": "high",
                "message": f"Low cache hit rate ({cache_stats['cache_hit_rate']}%). Consider increasing cache TTL.",
                "potential_savings": "20-30%"
            })
        
        model_costs = self.get_cost_by_model()
        
        expensive_models = ["gpt-4", "gpt-4-turbo", "claude-3-opus-20240229"]
        expensive_usage = sum(
            stats["requests"] 
            for model, stats in model_costs.items() 
            if any(exp in model for exp in expensive_models)
        )
        
        total_requests = sum(stats["requests"] for stats in model_costs.values())
        
        if total_requests > 0 and (expensive_usage / total_requests) > 0.5:
            recommendations.append({
                "type": "model_selection",
                "priority": "high",
                "message": f"{(expensive_usage/total_requests*100):.0f}% of requests use expensive models. Consider smart routing.",
                "potential_savings": "40-60%"
            })
        
        provider_costs = self.get_spending_by_provider()
        
        if len(provider_costs) == 1:
            recommendations.append({
                "type": "provider_diversity",
                "priority": "medium",
                "message": "Using only one provider. Consider enabling fallback providers for reliability.",
                "potential_savings": "Improved uptime"
            })
        
        top_users = self.get_spending_by_user(top_n=5)
        
        if top_users and top_users[0]["total_cost"] > 1.0:
            recommendations.append({
                "type": "user_monitoring",
                "priority": "medium",
                "message": f"Top user ({top_users[0]['user_id']}) has spent ${top_users[0]['total_cost']}. Consider user-specific rate limits.",
                "potential_savings": "Cost control"
            })
        
        if not recommendations:
            recommendations.append({
                "type": "optimization",
                "priority": "low",
                "message": "System is well optimized! Keep monitoring for changes.",
                "potential_savings": "Minimal"
            })
        
        return recommendations
    
    def get_comprehensive_report(self) -> Dict:
        
        return {
            "summary": self.tracker.get_summary(),
            "by_provider": self.get_spending_by_provider(),
            "by_model": self.get_cost_by_model(),
            "top_users": self.get_spending_by_user(top_n=10),
            "daily_spending": self.get_daily_spending(days=7),
            "cache_impact": self.get_cache_impact(),
            "recommendations": self.get_recommendations()
        }