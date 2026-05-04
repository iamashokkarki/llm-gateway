import sys
sys.path.append('.')

from dotenv import load_dotenv
from src.provider_manager import ProviderManager

load_dotenv()

def test_manager():
    print("Testing Provider Manager\n")
    
    try:
        manager = ProviderManager()
        
        print(f"\nAvailable providers: {manager.get_available_providers()}\n")
        
        for provider_name in manager.get_available_providers():
            print(f"Testing {provider_name}...")
            result = manager.generate("Say hello", provider_name)
            print(f"  Response: {result['text'][:50]}...")
            print(f"  Cost: ${result['cost']}\n")
        
        print("Manager works!")
        
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_manager()