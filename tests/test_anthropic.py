import sys
sys.path.append('.')

from dotenv import load_dotenv
from src.providers.anthropic_provider import AnthropicProvider

load_dotenv()

def test_anthropic():
    print("Testing Anthropic Provider")
    
    try:
        provider = AnthropicProvider()
        print("Provider initialized")
        
        result = provider.generate("Say 'Hello' in one word")
        
        print(f"Response: {result['text']}")
        print(f"Model: {result['model']}")
        print(f"Tokens: {result['tokens']['total']}")
        print(f"Cost: ${result['cost']}")
        
        print("\nAnthropic Provider works!")
        
    except Exception as e:
        print(f"\nError: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_anthropic()