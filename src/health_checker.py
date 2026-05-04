import time
from typing import Dict


class HealthChecker:
    
    def __init__(self):
        self.provider_health = {}
        
        print("Health checker initialized")
    
    def update_health(
        self,
        provider: str,
        success: bool,
        latency_ms: int = 0,
        error: str = None
    ):
        
        now = time.time()
        
        if provider not in self.provider_health:
            self.provider_health[provider] = {
                "status": "unknown",
                "last_check": 0,
                "last_success": 0,
                "error_count": 0,
                "recent_latencies": [],
                "avg_latency_ms": 0
            }
        
        health = self.provider_health[provider]
        
        health["last_check"] = now
        
        if success:
            health["last_success"] = now
            health["error_count"] = max(0, health["error_count"] - 1)  # Decrease error count
            health["status"] = "healthy"
            
            health["recent_latencies"].append(latency_ms)
            
            health["recent_latencies"] = health["recent_latencies"][-10:]
            
            if health["recent_latencies"]:
                health["avg_latency_ms"] = sum(health["recent_latencies"]) / len(health["recent_latencies"])
        else:
            health["error_count"] += 1
            
            if health["error_count"] >= 5:
                health["status"] = "unhealthy"
            elif health["error_count"] >= 2:
                health["status"] = "degraded"
            
            health["last_error"] = error
    
    def is_healthy(self, provider: str) -> bool:
        
        if provider not in self.provider_health:
            return True
        
        return self.provider_health[provider]["status"] == "healthy"
    
    def get_health_status(self, provider: str = None) -> dict:
        
        if provider:
            return self.provider_health.get(provider, {"status": "unknown"})
        
        return {
            "providers": dict(self.provider_health),
            "overall_status": self._get_overall_status()
        }
    
    def _get_overall_status(self) -> str:
        
        if not self.provider_health:
            return "unknown"
        
        statuses = [p["status"] for p in self.provider_health.values()]
        
        if all(s == "healthy" for s in statuses):
            return "healthy"
        elif any(s == "unhealthy" for s in statuses):
            return "degraded"
        else:
            return "operational"