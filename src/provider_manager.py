import time
from typing import Optional
from src.providers.openai_provider import OpenAIProvider
from src.providers.anthropic_provider import AnthropicProvider
from src.providers.google_provider import GoogleProvider
from src.providers.base import ProviderError
from src.cache_manager import CacheManager
from src.smart_router import SmartRouter
from src.cost_tracker import CostTracker
from src.rate_limiter import RateLimiter
from src.retry_handler import RetryHandler
from src.request_logger import RequestLogger
from src.health_checker import HealthChecker


class ProviderManager:    
    def __init__(self, cache_enabled=True):
        
        print("Initializing Provider Manager")
        print("=" * 60)
        
        self.providers = {}
        
        try:
            self.providers["openai"] = OpenAIProvider()
        except ProviderError as e:
            print(f"OpenAI not available: {e.message}")
        
        try:
            self.providers["anthropic"] = AnthropicProvider()
        except ProviderError as e:
            print(f"Anthropic not available: {e.message}")
        
        try:
            self.providers["google"] = GoogleProvider()
        except ProviderError as e:
            print(f"Google not available: {e.message}")
        
        if not self.providers:
            raise ProviderError("manager", "No providers available")
        
        self.cache = CacheManager(enabled=cache_enabled)
        self.router = SmartRouter()
        self.tracker = CostTracker()
        
        self.rate_limiter = RateLimiter()
        self.retry_handler = RetryHandler()
        self.logger = RequestLogger()
        self.health_checker = HealthChecker()
        
        print("=" * 60)
        print(f"Manager ready with {len(self.providers)} providers")
        print()
    
    def generate(
        self,
        prompt: str,
        provider_name: Optional[str] = None,
        model: Optional[str] = None,
        budget: str = "balanced",
        user_id: str = "anonymous",
        user_tier: str = "free"
    ) -> dict:        
        start_time = time.time()
        
        rate_check = self.rate_limiter.check_rate_limit(user_id, user_tier)
        
        if not rate_check["allowed"]:
            # Log rate limit error
            self.logger.log_error(
                user_id=user_id,
                prompt=prompt,
                provider="rate_limiter",
                error_type="RateLimitExceeded",
                error_message=rate_check["reason"]
            )
            
            raise ProviderError(
                "rate_limiter",
                rate_check["reason"],
                metadata={"retry_after": rate_check["retry_after"]}
            )
        
        if provider_name is None:
            healthy_providers = [
                p for p in self.providers.keys()
                if self.health_checker.is_healthy(p)
            ]
            
            if not healthy_providers:
                healthy_providers = list(self.providers.keys())
            
            routing = self.router.route(prompt, budget, healthy_providers)
            provider_name = routing["provider"]
            
            if model is None:
                model = routing["model"]
            
            routing_used = True
        else:
            routing = None
            routing_used = False
        
        if provider_name not in self.providers:
            error_msg = f"Provider '{provider_name}' not available"
            
            self.logger.log_error(
                user_id=user_id,
                prompt=prompt,
                provider=provider_name,
                error_type="ProviderNotFound",
                error_message=error_msg
            )
            
            raise ProviderError("manager", error_msg)
        
        cached_result = self.cache.get(prompt, provider_name, model or "default")
        
        if cached_result:
            latency_ms = int((time.time() - start_time) * 1000)
            self.health_checker.update_health(provider_name, True, latency_ms)
            
            self.tracker.track_request(
                provider=provider_name,
                model=cached_result["model"],
                cost=cached_result["cost"],
                tokens=cached_result["tokens"],
                user_id=user_id,
                cached=True
            )
            
            self.logger.log_request(
                user_id=user_id,
                prompt=prompt,
                provider=provider_name,
                model=cached_result["model"],
                response=cached_result["text"],
                tokens=cached_result["tokens"],
                cost=cached_result["cost"],
                cached=True,
                latency_ms=latency_ms
            )
            
            if routing_used:
                cached_result["routing"] = routing
            
            return cached_result
        
        provider = self.providers[provider_name]
        
        fallback_providers = [
            p for p in self.providers.keys()
            if p != provider_name and self.health_checker.is_healthy(p)
        ]
        
        try:
            # Try primary with retries
            result = self.retry_handler.execute_with_retry(
                provider.generate,
                prompt,
                model,
                provider_name=provider_name
            )
            
            provider_used = provider_name
            
        except ProviderError as e:
            if fallback_providers:
                print(f"{provider_name} failed, trying fallback...")
                
                fallback_name = fallback_providers[0]
                fallback_provider = self.providers[fallback_name]
                
                try:
                    result = self.retry_handler.execute_with_retry(
                        fallback_provider.generate,
                        prompt,
                        None,  # Use fallback's default model
                        provider_name=fallback_name
                    )
                    
                    provider_used = fallback_name
                    result["fallback_used"] = True
                    
                except ProviderError as fallback_error:
                    latency_ms = int((time.time() - start_time) * 1000)
                    
                    self.health_checker.update_health(provider_name, False, 0, str(e))
                    self.health_checker.update_health(fallback_name, False, 0, str(fallback_error))
                    
                    self.logger.log_error(
                        user_id=user_id,
                        prompt=prompt,
                        provider=f"{provider_name}+{fallback_name}",
                        error_type="AllProvidersFailed",
                        error_message=str(fallback_error)
                    )
                    
                    raise
            else:
                latency_ms = int((time.time() - start_time) * 1000)
                
                self.health_checker.update_health(provider_name, False, 0, str(e))
                
                self.logger.log_error(
                    user_id=user_id,
                    prompt=prompt,
                    provider=provider_name,
                    error_type=type(e).__name__,
                    error_message=str(e)
                )
                
                raise
        
        latency_ms = int((time.time() - start_time) * 1000)
        self.health_checker.update_health(provider_used, True, latency_ms)
        
        self.cache.set(prompt, provider_used, result["model"], result)
        
        self.tracker.track_request(
            provider=provider_used,
            model=result["model"],
            cost=result["cost"],
            tokens=result["tokens"],
            user_id=user_id,
            cached=False
        )
        
        self.logger.log_request(
            user_id=user_id,
            prompt=prompt,
            provider=provider_used,
            model=result["model"],
            response=result["text"],
            tokens=result["tokens"],
            cost=result["cost"],
            cached=False,
            latency_ms=latency_ms
        )
        
        if routing_used:
            result["routing"] = routing
        
        result["cached"] = False
        result["latency_ms"] = latency_ms
        
        return result
    
    def get_available_providers(self):
        return list(self.providers.keys())
    
    def get_stats(self):
        return {
            "cost_tracking": self.tracker.get_summary(),
            "cache": self.cache.get_stats(),
            "providers": self.get_available_providers(),
            "health": self.health_checker.get_health_status(),
            "retry_failures": self.retry_handler.get_failure_stats(),
            "logs": self.logger.get_stats()
        }
    
    def get_user_status(self, user_id: str):
        return {
            "rate_limit": self.rate_limiter.get_user_stats(user_id),
            "cost": self.tracker.get_user_stats(user_id)
        }