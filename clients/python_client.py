import requests
from typing import Optional, Dict, Any


class LLMGatewayClient:
        
    def __init__(self, base_url: str = "http://localhost:8000", api_key: Optional[str] = None):
        
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key
        self.session = requests.Session()
        
        if api_key:
            self.session.headers["Authorization"] = f"Bearer {api_key}"
    
    def chat(
        self,
        prompt: str,
        provider: Optional[str] = None,
        model: Optional[str] = None,
        budget: str = "balanced",
        user_id: Optional[str] = None
    ) -> 'ChatResponse':
        
        payload = {
            "prompt": prompt,
            "budget": budget
        }
        
        if provider:
            payload["provider"] = provider
        if model:
            payload["model"] = model
        if user_id:
            payload["user_id"] = user_id
        
        response = self.session.post(
            f"{self.base_url}/chat",
            json=payload
        )
        
        response.raise_for_status()
        
        return ChatResponse(response.json())
    
    def get_stats(self) -> Dict[str, Any]:
        response = self.session.get(f"{self.base_url}/stats")
        response.raise_for_status()
        return response.json()
    
    def get_user_status(self, user_id: str) -> Dict[str, Any]:
        response = self.session.get(f"{self.base_url}/user/{user_id}/status")
        response.raise_for_status()
        return response.json()
    
    def get_health(self) -> Dict[str, Any]:
        response = self.session.get(f"{self.base_url}/health")
        response.raise_for_status()
        return response.json()
    
    def clear_cache(self, admin_key: str):
        response = self.session.post(
            f"{self.base_url}/cache/clear",
            headers={"X-Admin-Key": admin_key}
        )
        response.raise_for_status()
        return response.json()


class ChatResponse:
    
    def __init__(self, data: Dict[str, Any]):
        self._data = data
        self.text = data.get("response", "")
        self.provider = data.get("provider", "")
        self.model = data.get("model", "")
        self.cost = data.get("cost_usd", 0.0)
        self.tokens = data.get("tokens", {})
        self.cached = data.get("cached", False)
        self.latency_ms = data.get("latency_ms", 0)
        self.routing = data.get("routing")
    
    def __str__(self):
        return self.text
    
    def __repr__(self):
        return f"ChatResponse(provider={self.provider}, model={self.model}, cost=${self.cost})"


def chat(prompt: str, **kwargs) -> ChatResponse:
    client = LLMGatewayClient()
    return client.chat(prompt, **kwargs)