class BaseLLMProvider:
    
    def __init__(self, api_key):
        self.api_key = api_key
        self.provider_name = "base"
    
    def generate(self, prompt, model=None):
       
        raise NotImplementedError("Each provider must implement generate()")
    
    def calculate_cost(self, model, input_tokens, output_tokens):
        raise NotImplementedError("Each provider must implement calculate_cost()")


class ProviderError(Exception):
    
    def __init__(self, provider_name, message, original_error=None):
        self.provider_name = provider_name
        self.message = message
        self.original_error = original_error
        super().__init__(f"[{provider_name}] {message}")