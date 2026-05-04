import sys
import time
sys.path.append('.')

from src.request_logger import RequestLogger

def test_logger():
    print("Testing Request Logger")
    print("=" * 60)
    
    logger = RequestLogger(log_dir="logs/test")
    
    print("\n[1] Logging successful request")
    
    logger.log_request(
        user_id="test_user",
        prompt="What is Python?",
        provider="openai",
        model="gpt-3.5-turbo",
        response="Python is a programming language",
        tokens={"input": 5, "output": 20, "total": 25},
        cost=0.0001,
        cached=False,
        latency_ms=1234
    )
    
    print("Request logged")
    
    print("\n[2] Logging error")
    
    logger.log_error(
        user_id="test_user",
        prompt="Test prompt",
        provider="openai",
        error_type="RateLimitError",
        error_message="Rate limit exceeded"
    )
    
    print(" Error logged")
    
    print("\n[3] Reading recent logs")
    
    recent_requests = logger.get_recent_logs("request", limit=5)
    print(f"  Recent requests: {len(recent_requests)}")
    
    if recent_requests:
        latest = recent_requests[0]
        print(f"  Latest: {latest['provider']} - {latest['prompt_preview']}")
    
    recent_errors = logger.get_recent_logs("error", limit=5)
    print(f"  Recent errors: {len(recent_errors)}")
    
    print("\n[4] Getting stats")
    
    stats = logger.get_stats()
    print(f"  Total requests: {stats['total_requests']}")
    print(f"  Total errors: {stats['total_errors']}")
    
    print("\n" + "=" * 60)
    print("Logger tests complete!")
    print(f"\nLogs saved to: logs/test/")

if __name__ == "__main__":
    test_logger()