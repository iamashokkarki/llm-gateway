import sys
sys.path.append('.')

from src.cost_tracker import CostTracker

def test_tracker():
    print("Testing Cost Tracker")
    print("=" * 60)
    
    tracker = CostTracker()
    
    print("\n[1] Simulating requests")
    
    tracker.track_request(
        provider="openai",
        model="gpt-3.5-turbo",
        cost=0.0015,
        tokens={"input": 10, "output": 50, "total": 60},
        user_id="user1",
        cached=False
    )
    print("Tracked OpenAI request")
    
    tracker.track_request(
        provider="anthropic",
        model="claude-3-haiku",
        cost=0.0008,
        tokens={"input": 15, "output": 40, "total": 55},
        user_id="user1",
        cached=False
    )
    print("Tracked Anthropic request")
    
    tracker.track_request(
        provider="openai",
        model="gpt-3.5-turbo",
        cost=0.0015,
        tokens={"input": 10, "output": 50, "total": 60},
        user_id="user2",
        cached=True
    )
    print("Tracked cached request")
    
    tracker.track_request(
        provider="google",
        model="gemini-1.5-flash",
        cost=0.0005,
        tokens={"input": 20, "output": 30, "total": 50},
        user_id="user2",
        cached=False
    )
    print("Tracked Google request")
    
    print("\n[2] Summary:")
    summary = tracker.get_summary()
    
    print(f"  Total cost: ${summary['total_cost']}")
    print(f"  Total paid requests: {summary['total_requests']}")
    print(f"  Total all requests: {summary['total_all_requests']}")
    print(f"  Cache hit rate: {summary['cache_hit_rate']}%")
    print(f"  Cache savings: ${summary['cache_savings']}")
    print(f"  Avg cost/request: ${summary['average_cost_per_request']}")
    
    print("\n[3] By provider:")
    for provider, stats in summary['providers'].items():
        print(f"  {provider}: ${stats['total']} ({stats['requests']} requests)")
    
    print("\n[4] By user:")
    for user_id in ["user1", "user2"]:
        stats = tracker.get_user_stats(user_id)
        print(f"  {user_id}: ${stats['total']} ({stats['requests']} paid requests)")
    
    print("\n[5] Recent requests:")
    recent = tracker.get_recent_requests(limit=3)
    for req in recent:
        cached_str = " [CACHED]" if req['cached'] else ""
        print(f"  {req['provider']}/{req['model']}: ${req['cost']}{cached_str}")
    
    print("\n" + "=" * 60)
    print("Cost tracker tests complete!")

if __name__ == "__main__":
    test_tracker()