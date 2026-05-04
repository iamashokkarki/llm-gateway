import sys
sys.path.append('.')

from dotenv import load_dotenv
from src.provider_manager import ProviderManager
from src.analytics import CostAnalytics

load_dotenv()


def test_analytics():
    print("Testing Cost Analytics")
    print("=" * 60)
    
    manager = ProviderManager(cache_enabled=True)
    
    print("\n[Setup] Generating test data")
    
    test_scenarios = [
        ("Hi", "openai", "user1"),
        ("What is Python?", "openai", "user1"),
        ("Explain AI", "anthropic", "user2"),
        ("Tell me about ML", "google", "user3"),
        ("Hi", "openai", "user1"),  # Duplicate - should be cached
    ]
    
    for prompt, provider, user in test_scenarios:
        try:
            manager.generate(
                prompt=prompt,
                provider_name=provider,
                user_id=user,
                user_tier="premium"
            )
        except:
            pass
    
    analytics = CostAnalytics(manager.tracker)
    
    print("\n[Test 1] Spending by Provider:")
    by_provider = analytics.get_spending_by_provider()
    
    for provider, stats in by_provider.items():
        print(f"\n  {provider.upper()}:")
        print(f"    Cost: ${stats['total_cost']}")
        print(f"    Requests: {stats['requests']}")
        print(f"    Avg: ${stats['avg_cost']}")
        print(f"    Share: {stats['percentage']}%")
    
    print("\n[Test 2] Top Users:")
    top_users = analytics.get_spending_by_user(top_n=5)
    
    for user in top_users:
        print(f"  {user['user_id']}: ${user['total_cost']} ({user['requests']} requests)")
    
    print("\n[Test 3] Cache Impact:")
    cache_impact = analytics.get_cache_impact()
    
    print(f"  Total requests: {cache_impact['total_requests']}")
    print(f"  Cached: {cache_impact['cached_requests']}")
    print(f"  Hit rate: {cache_impact['cache_hit_rate']}%")
    print(f"  Savings: ${cache_impact['savings']}")
    print(f"  Without cache: ${cache_impact['cost_without_cache']}")
    
    print("\n[Test 4] Optimization Recommendations:")
    recommendations = analytics.get_recommendations()
    
    for rec in recommendations:
        priority_icon = "🔴" if rec["priority"] == "high" else "🟡" if rec["priority"] == "medium" else "🟢"
        print(f"\n  {priority_icon} {rec['type'].upper()}")
        print(f"    {rec['message']}")
        print(f"    Potential savings: {rec['potential_savings']}")
    
    print("\n[Test 5] Complete Report:")
    report = analytics.get_comprehensive_report()
    
    print(f"\n  Summary:")
    print(f"    Total cost: ${report['summary']['total_cost']}")
    print(f"    Total requests: {report['summary']['total_requests']}")
    print(f"    Cache savings: ${report['summary']['cache_savings']}")
    
    print("\nAnalytics tests complete!")


if __name__ == "__main__":
    test_analytics()