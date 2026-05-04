import os
import google.generativeai as genai
from .base import BaseLLMProvider, ProviderError


class GoogleProvider(BaseLLMProvider):
    
    def __init__(self, api_key=None):
        api_key = api_key or os.getenv("GOOGLE_API_KEY")
        
        if not api_key:
            raise ProviderError("google", "API key is missing")
        
        super().__init__(api_key)
        self.provider_name = "google"
        
        try:
            genai.configure(api_key=api_key)
        except Exception as e:
            raise ProviderError("google", f"Failed to initialize: {str(e)}", e)
        
        self.pricing = {
            "gemini-1.5-flash": {"input": 0.075, "output": 0.30},
            "gemini-1.5-pro": {"input": 1.25, "output": 5.0},
        }
        
        self.default_model = "gemini-1.5-flash"
    
    def generate(self, prompt, model=None):
        model = model or self.default_model
        
        if model not in self.pricing:
            raise ProviderError(
                "google",
                f"Model '{model}' not supported. Use: {list(self.pricing.keys())}"
            )
        
        try:
            gemini_model = genai.GenerativeModel(model)
            
            response = gemini_model.generate_content(prompt)
            answer = response.text
            
            try:
                input_tokens = response.usage_metadata.prompt_token_count
                output_tokens = response.usage_metadata.candidates_token_count
            except:
                input_tokens = len(prompt) // 4
                output_tokens = len(answer) // 4
            
            total_tokens = input_tokens + output_tokens
            
            cost = self.calculate_cost(model, input_tokens, output_tokens)
            
            return {
                "text": answer,
                "model": model,
                "tokens": {
                    "input": input_tokens,
                    "output": output_tokens,
                    "total": total_tokens
                },
                "cost": round(cost, 6)
            }
            
        except Exception as e:
            raise ProviderError("google", f"Generation failed: {str(e)}", e)
    
    def calculate_cost(self, model, input_tokens, output_tokens):
        prices = self.pricing[model]
        
        input_cost = (input_tokens / 1000000) * prices["input"]
        output_cost = (output_tokens / 1000000) * prices["output"]
        
        return input_cost + output_cost