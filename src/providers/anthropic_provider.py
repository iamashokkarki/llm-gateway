import os
from anthropic import Anthropic
from .base import BaseLLMProvider, ProviderError


class AnthropicProvider(BaseLLMProvider):    
    def __init__(self, api_key=None):
        api_key = api_key or os.getenv("ANTHROPIC_API_KEY")
        
        if not api_key:
            raise ProviderError("anthropic", "API key is missing")
        
        super().__init__(api_key)
        self.provider_name = "anthropic"
        
        try:
            self.client = Anthropic(api_key=api_key)
        except Exception as e:
            raise ProviderError("anthropic", f"Failed to initialize: {str(e)}", e)
        
        self.pricing = {
            "claude-3-haiku-20240307": {"input": 0.25, "output": 1.25},
            "claude-3-5-sonnet-20241022": {"input": 3.0, "output": 15.0},
        }
        
        self.default_model = "claude-3-haiku-20240307"
    
    def generate(self, prompt, model=None):
        model = model or self.default_model
        
        if model not in self.pricing:
            raise ProviderError(
                "anthropic",
                f"Model '{model}' not supported. Use: {list(self.pricing.keys())}"
            )
        
        try:
            response = self.client.messages.create(
                model=model,
                max_tokens=1024,
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )
            
            answer = response.content[0].text
            
            input_tokens = response.usage.input_tokens
            output_tokens = response.usage.output_tokens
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
            raise ProviderError("anthropic", f"Generation failed: {str(e)}", e)
    
    def calculate_cost(self, model, input_tokens, output_tokens):
        prices = self.pricing[model]
        
        input_cost = (input_tokens / 1000000) * prices["input"]
        output_cost = (output_tokens / 1000000) * prices["output"]
        
        return input_cost + output_cost