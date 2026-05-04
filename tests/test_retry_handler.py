import sys
sys.path.append('.')

from src.retry_handler import RetryHandler
from src.providers.base import ProviderError

def test_retry_handler():
    print("Testing Retry Handler")
    print("=" * 60)
    
    handler = RetryHandler()
    
    print("\n[1] Testing successful execution")
    
    def success_func(x):
        return x * 2
    
    result = handler.execute_with_retry(success_func, 5, provider_name="test")
    print(f"  Result: {result}")
    assert result == 10, "Should return 10"
    print("  Success without retry")
    
    print("\n[2] Testing retry logic")
    
    class FailTwice:
        def __init__(self):
            self.calls = 0
        
        def call(self):
            self.calls += 1
            if self.calls < 3:
                raise Exception("Temporary failure")
            return "Success"
    
    fail_twice = FailTwice()
    result = handler.execute_with_retry(
        fail_twice.call,
        provider_name="fail_twice"
    )
    print(f"  Result after retries: {result}")
    print(f"  Took {fail_twice.calls} attempts")
    assert result == "Success", "Should succeed on 3rd try"
    print("  Retry logic works")
    
    print("\n[3] Testing complete failure")
    
    def always_fail():
        raise Exception("Always fails")
    
    try:
        handler.execute_with_retry(always_fail, provider_name="always_fail")
        print("  Should have raised error")
    except ProviderError as e:
        print(f"  Correctly failed after retries: {e.message}")
    
    print("\n[4] Testing fallback")
    
    def primary_fails():
        raise Exception("Primary down")
    
    def fallback_works():
        return "Fallback success"
    
    result, used = handler.execute_with_fallback(
        primary_fails,
        fallback_works,
        primary_name="primary",
        fallback_name="fallback"
    )
    
    print(f"  Result: {result}")
    print(f"  Provider used: {used}")
    assert used == "fallback", "Should use fallback"
    print("  Fallback works")
    
    print("\n[5] Failure statistics")
    stats = handler.get_failure_stats()
    for provider, count in stats.items():
        print(f"  {provider}: {count} failures")
    
    print("\n" + "=" * 60)
    print("Retry handler tests complete")

if __name__ == "__main__":
    test_retry_handler()