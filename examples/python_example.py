import sys
sys.path.append('.')

from clients.python_client import LLMGatewayClient, chat


def example_basic():
    print("=" * 60)
    print("Example 1: Basic Usage")
    print("=" * 60)
    
    client = LLMGatewayClient("http://localhost:8000")
    
    response = client.chat("What is LLM?")
    
    print(f"\nPrompt: What is LLM?")
    print(f"Response: {response.text[:100]}...")
    print(f"Provider: {response.provider}")
    print(f"Model: {response.model}")
    print(f"Cost: ${response.cost}")
    print(f"Cached: {response.cached}")


def example_with_options():
    print("\n" + "=" * 60)
    print("Example 2: With Options")
    print("=" * 60)
    
    client = LLMGatewayClient("http://localhost:8000")
    
    response = client.chat(
        "Explain machine learning",
        provider="anthropic",
        budget="balanced",
        user_id="demo_user"
    )
    
    print(f"\nPrompt: Explain machine learning")
    print(f"Response: {response.text[:100]}...")
    print(f"Provider: {response.provider}")
    print(f"Cost: ${response.cost}")
    
    if response.routing:
        print(f"Routing: {response.routing}")


def example_cost_tracking():
    print("\n" + "=" * 60)
    print("Example 3: Cost Tracking")
    print("=" * 60)
    
    client = LLMGatewayClient("http://localhost:8000")
    
    total_cost = 0
    prompts = [
        "Hi",
        "What is AI?",
        "Explain cloud computing"
    ]
    
    for prompt in prompts:
        response = client.chat(prompt, user_id="cost_demo")
        total_cost += response.cost
        print(f"\nPrompt: {prompt}")
        print(f"  Cost: ${response.cost}")
    
    print(f"\nTotal cost: ${total_cost:.4f}")
    
    status = client.get_user_status("cost_demo")
    print(f"\nUser status:")
    print(f"  Requests: {status['cost']['requests']}")
    print(f"  Total spent: ${status['cost']['total']}")


def example_convenience_function():
    print("\n" + "=" * 60)
    print("Example 4: Convenience Function")
    print("=" * 60)
    
    response = chat("Hello")
    
    print(f"\nResponse: {response}")
    print(f"Cost: ${response.cost}")


def example_error_handling():
    print("\n" + "=" * 60)
    print("Example 5: Error Handling")
    print("=" * 60)
    
    client = LLMGatewayClient("http://localhost:8000")
    
    try:
        for i in range(10):
            response = client.chat(f"Test {i}", user_id="rate_test")
            print(f"Request {i+1}: OK")
            
    except requests.exceptions.HTTPError as e:
        if e.response.status_code == 429:
            print(f"\nRate limit exceeded!")
            print(f"Response: {e.response.json()}")
        else:
            print(f"\nError: {e}")


if __name__ == "__main__":
    import requests
    
    print("\nLLM Gateway LLM Client Examples\n")
    print("Make sure the API is running on http://localhost:8000\n")
    
    try:
        example_basic()
        example_with_options()
        example_cost_tracking()
        example_convenience_function()
        example_error_handling()
        
        print("\n" + "=" * 60)
        print("All examples completed!")
        print("=" * 60)
        
    except Exception as e:
        print(f"\nError: {e}")
        print("\nMake sure:")
        print("1. API is running: uvicorn src.main:app --reload")
        print("2. You have valid API keys in .env")