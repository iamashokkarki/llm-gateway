import os
from openai import OpenAI
from .base import BaseLLMProvider, ProviderError


class OpenAIProvider(BaseLLMProvider):
    
    def __init__(self, api_key=None):
        api_key = api_key or os.getenv("OPENAI_API_KEY")
        
        if not api_key:
            raise ProviderError("openai", "API key is missing")
        
        super().__init__(api_key)
        self.provider_name = "openai"
        
        try:
            self.client = OpenAI(api_key=api_key)
        except Exception as e:
            raise ProviderError("openai", f"Failed to initialize: {str(e)}", e)
        
        self.pricing = {
            "gpt-3.5-turbo": {"input": 0.0015, "output": 0.002},
            "gpt-4": {"input": 0.03, "output": 0.06},
            "gpt-4-turbo": {"input": 0.01, "output": 0.03},
        }
        
        self.default_model = "gpt-3.5-turbo"
    
    def generate(self, prompt, model=None):
        
        model = model or self.default_model
        
        if model not in self.pricing:
            raise ProviderError(
                "openai",
                f"Model '{model}' not supported. Use: {list(self.pricing.keys())}"
            )
        
        try:
            response = self.client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )
            
            answer = response.choices[0].message.content
            
            input_tokens = response.usage.prompt_tokens
            output_tokens = response.usage.completion_tokens
            total_tokens = response.usage.total_tokens
            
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
            raise ProviderError("openai", f"Generation failed: {str(e)}", e)
    
    def calculate_cost(self, model, input_tokens, output_tokens):
        prices = self.pricing[model]
        
        input_cost = (input_tokens / 1000) * prices["input"]
        output_cost = (output_tokens / 1000) * prices["output"]
        
        return input_cost + output_cost