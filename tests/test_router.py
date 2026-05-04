import sys
sys.path.append('.')

from src.smart_router import SmartRouter

def test_router():
    print("Testing Smart Router")
    print("=" * 60)
    
    router = SmartRouter()
    
    test_cases = [
        {
            "prompt": "Hi",
            "budget": "balanced",
            "expected_tier": "ultra_cheap"
        },
        {
            "prompt": "What is Python?",
            "budget": "balanced",
            "expected_tier": "ultra_cheap"
        },
        {
            "prompt": "Explain cloud computing in simple terms",
            "budget": "balanced",
            "expected_tier": "cheap"
        },
        {
            "prompt": "Write a detailed analysis of machine learning algorithms with code examples",
            "budget": "balanced",
            "expected_tier": "premium"
        },
        {
            "prompt": "Hello",
            "budget": "ultra_cheap",
            "expected_tier": "ultra_cheap"
        },
        {
            "prompt": "Complex analysis needed",
            "budget": "premium",
            "expected_tier": "premium"
        }
    ]
    
    for i, test in enumerate(test_cases, 1):
        print(f"\n[Test {i}]")
        print(f"Prompt: '{test['prompt'][:50]}...'")
        print(f"Budget: {test['budget']}")
        
        result = router.route(
            test["prompt"],
            test["budget"],
            available_providers=["openai", "anthropic", "google"]
        )
        
        print(f"\nRouting decision:")
        print(f"  Provider: {result['provider']}")
        print(f"  Model: {result['model']}")
        print(f"  Tier: {result['tier']}")
        print(f"  Complexity: {result['complexity']}")
        print(f"  Reason: {result['reason']}")
        print(f"  Estimated cost: ${result['estimated_cost']}")
        
        if result['tier'] == test['expected_tier']:
            print(f"  Correct tier!")
        else:
            print(f"  Expected {test['expected_tier']}, got {result['tier']}")
    
    print("\n" + "=" * 60)
    print("Router tests complete!")

if __name__ == "__main__":
    test_router()