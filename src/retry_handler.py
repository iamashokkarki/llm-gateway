import time
from typing import Optional, Callable, Any
from src.providers.base import ProviderError


class RetryHandler:
    
    def __init__(self):
        
        self.failure_counts = {}        
        self.max_retries = 3
        self.initial_delay = 1  # Start with 1 second
        self.backoff_multiplier = 2  # Double each time
        
        print("Retry handler initialized")
    
    def execute_with_retry(
        self,
        func: Callable,
        *args,
        provider_name: str = "unknown",
        **kwargs
    ) -> Any:
        
        last_error = None
        delay = self.initial_delay
        
        for attempt in range(self.max_retries):
            try:
                result = func(*args, **kwargs)
                
                if provider_name in self.failure_counts:
                    self.failure_counts[provider_name] = 0
                
                return result
                
            except Exception as e:
                last_error = e
                
                if provider_name not in self.failure_counts:
                    self.failure_counts[provider_name] = 0
                self.failure_counts[provider_name] += 1
                
                print(f"{provider_name} failed (attempt {attempt + 1}/{self.max_retries}): {e}")
                
                if attempt < self.max_retries - 1:
                    print(f"  Retrying in {delay}s...")
                    time.sleep(delay)
                    delay *= self.backoff_multiplier
        
        raise ProviderError(
            provider_name,
            f"Failed after {self.max_retries} attempts",
            last_error
        )
    
    def execute_with_fallback(
        self,
        primary_func: Callable,
        fallback_func: Callable,
        *args,
        primary_name: str = "primary",
        fallback_name: str = "fallback",
        **kwargs
    ) -> tuple[Any, str]:
        try:
            result = self.execute_with_retry(
                primary_func,
                *args,
                provider_name=primary_name,
                **kwargs
            )
            return result, primary_name
            
        except ProviderError as e:
            print(f"Primary provider ({primary_name}) failed, trying fallback ({fallback_name})")
            
            try:
                result = self.execute_with_retry(
                    fallback_func,
                    *args,
                    provider_name=fallback_name,
                    **kwargs
                )
                return result, fallback_name
                
            except ProviderError as fallback_error:
                raise ProviderError(
                    "fallback",
                    f"Both {primary_name} and {fallback_name} failed",
                    fallback_error
                )
    
    def get_failure_stats(self) -> dict:
        return dict(self.failure_counts)
    
    def is_provider_healthy(self, provider_name: str, threshold: int = 5) -> bool:
        failures = self.failure_counts.get(provider_name, 0)
        return failures < threshold