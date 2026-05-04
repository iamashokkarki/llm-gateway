import os
import sys

project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)

from dotenv import load_dotenv
from src.providers.openai_provider import OpenAIProvider

load_dotenv()

def test_openai():
    print("Testing OpenAI Provider")
    print("-" * 50)
    
    try:
        print("Step 1: Initializing provider")
        provider = OpenAIProvider()
        print("Provider initialized successfully")
        
        print("\nStep 2: Generating response")
        result = provider.generate("Say 'Hello' in one word")
        
        print("\nResponse received!")
        print(f"  Text: {result['text']}")
        print(f"  Model: {result['model']}")
        print(f"  Input tokens: {result['tokens']['input']}")
        print(f"  Output tokens: {result['tokens']['output']}")
        print(f"  Total tokens: {result['tokens']['total']}")
        print(f"  Cost: ${result['cost']}")
        
        print("\n" + "=" * 50)
        print("OpenAI Provider works perfectly")
        print("=" * 50)
        
        return True
        
    except Exception as e:
        print("\n" + "=" * 50)
        print("Error occurred:")
        print("=" * 50)
        print(f"Error type: {type(e).__name__}")
        print(f"Error message: {str(e)}")
        print("\nFull traceback:")
        import traceback
        traceback.print_exc()
        
        print("\n" + "=" * 50)
        print("Troubleshooting tips:")
        print("=" * 50)
        print("1. Check if OPENAI_API_KEY is in your .env file")
        print("2. Verify your API key is valid at https://platform.openai.com/api-keys")
        print("3. Make sure you have credits in your OpenAI account")
        print("4. Run: pip install -r requirements.txt")
        
        return False

if __name__ == "__main__":
    success = test_openai()
    sys.exit(0 if success else 1)