from fastapi.openapi.utils import get_openapi
from src.analytics import CostAnalytics
from fastapi import FastAPI, HTTPException, Header, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from typing import Optional
from dotenv import load_dotenv
from src.provider_manager import ProviderManager
from src.providers.base import ProviderError
import time

load_dotenv()

app = FastAPI(
    title="Multi-LLM Gateway",
    description="Production-ready multi-provider LLM API",
    version="1.0.0",
    license_info={
        "name": "MIT License",
        "url": "https://opensource.org/licenses/MIT",
    },
)

def custom_openapi():
    if app.openapi_schema:
        return app.openapi_schema
    
    openapi_schema = get_openapi(
        title="Multi-LLM Gateway API",
        version="1.0.0",
        description="Production-ready multi-provider LLM API",
        routes=app.routes,
    )
    
    openapi_schema["paths"]["/chat"]["post"]["requestBody"]["content"]["application/json"]["examples"] = {
        "simple": {
            "summary": "Simple query",
            "value": {
                "prompt": "What is Python?",
                "budget": "cheap"
            }
        },
        "with_provider": {
            "summary": "Force specific provider",
            "value": {
                "prompt": "Explain machine learning",
                "provider": "anthropic",
                "budget": "balanced",
                "user_id": "user123"
            }
        },
        "premium": {
            "summary": "Premium quality",
            "value": {
                "prompt": "Write a detailed analysis of cloud computing with code examples",
                "budget": "premium",
                "user_id": "user123"
            }
        }
    }
    
    app.openapi_schema = openapi_schema
    return app.openapi_schema

app.openapi = custom_openapi

try:
    manager = ProviderManager(cache_enabled=True)
    analytics = CostAnalytics(manager.tracker)
    print(f"\nProduction Gateway Ready\n")
except Exception as e:
    print(f"Failed to start: {e}")
    raise


@app.exception_handler(ProviderError)
async def provider_error_handler(request: Request, exc: ProviderError):
    
    if exc.provider_name == "rate_limiter":
        return JSONResponse(
            status_code=429,    # Too Many Requests
            content={
                "error": "RateLimitExceeded",
                "message": exc.message,
                "retry_after": exc.original_error.get("retry_after", 60) if hasattr(exc.original_error, 'get') else 60
            }
        )
    
    return JSONResponse(
        status_code=503,  # Service Unavailable
        content={
            "error": "ProviderError",
            "provider": exc.provider_name,
            "message": exc.message
        }
    )


class ChatRequest(BaseModel):
    
    prompt: str = Field(
        ..., 
        min_length=1, 
        max_length=5000,
        description="The prompt/question"
    )
    
    provider: Optional[str] = Field(
        default=None,
        description="Force specific provider (openai, anthropic, google) - uses smart routing if not set"
    )
    
    model: Optional[str] = Field(
        default=None,
        description="Force specific model - uses smart routing if not set"
    )
    
    budget: str = Field(
        default="balanced",
        description="Budget preference: ultra_cheap, cheap, balanced, premium"
    )
    
    user_id: Optional[str] = Field(
        default=None,
        description="User identifier for tracking and rate limiting"
    )
    
    class Config:
        json_schema_extra = {
            "example": {
                "prompt": "Explain cloud computing simply",
                "budget": "balanced",
                "user_id": "user123"
            }
        }


class ChatResponse(BaseModel):
    
    response: str = Field(description="Generated text")
    provider: str = Field(description="Provider used")
    model: str = Field(description="Model used")
    tokens: dict = Field(description="Token usage")
    cost_usd: float = Field(description="Cost in USD")
    cached: bool = Field(description="Whether from cache")
    latency_ms: int = Field(description="Response time in milliseconds")
    routing: Optional[dict] = Field(default=None, description="Smart routing info")
    fallback_used: Optional[bool] = Field(default=False, description="Whether fallback was used")


class UserStatusResponse(BaseModel):
    
    rate_limit: dict
    cost: dict


class HealthResponse(BaseModel):
    
    status: str
    version: str
    providers: list
    health: dict
    uptime_seconds: int

startup_time = time.time()


@app.get("/", response_model=HealthResponse)
def health_check():
    stats = manager.get_stats()
    
    return HealthResponse(
        status="healthy",
        version="1.0.0",
        providers=manager.get_available_providers(),
        health=stats["health"],
        uptime_seconds=int(time.time() - startup_time)
    )


@app.get("/health")
def detailed_health():
    return manager.health_checker.get_health_status()


@app.get("/stats")
def get_stats():
    return manager.get_stats()


@app.get("/user/{user_id}/status", response_model=UserStatusResponse)
def get_user_status(user_id: str):
    return manager.get_user_status(user_id)


@app.post("/cache/clear")
def clear_cache(
    admin_key: str = Header(default=None, alias="X-Admin-Key")
):
    if admin_key != "admin123":
        raise HTTPException(
            status_code=401,
            detail="Unauthorized - invalid admin key"
        )
    
    manager.cache.clear_all()
    
    return {
        "message": "Cache cleared successfully",
        "timestamp": time.time()
    }


@app.get("/logs/recent")
def get_recent_logs(
    log_type: str = "request",
    limit: int = 10,
    admin_key: str = Header(default=None, alias="X-Admin-Key")
):
    if admin_key != "admin123":
        raise HTTPException(
            status_code=401,
            detail="Unauthorized - invalid admin key"
        )
    
    if limit > 100:
        limit = 100
    
    logs = manager.logger.get_recent_logs(log_type, limit)
    
    return {
        "log_type": log_type,
        "count": len(logs),
        "logs": logs
    }


@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    user_id = request.user_id or "anonymous"
    user_tier = "free"
    
    try:
        result = manager.generate(
            prompt=request.prompt,
            provider_name=request.provider,
            model=request.model,
            budget=request.budget,
            user_id=user_id,
            user_tier=user_tier
        )
        
        return ChatResponse(
            response=result["text"],
            provider=request.provider or result.get("routing", {}).get("provider", "unknown"),
            model=result["model"],
            tokens=result["tokens"],
            cost_usd=result["cost"],
            cached=result.get("cached", False),
            latency_ms=result.get("latency_ms", 0),
            routing=result.get("routing"),
            fallback_used=result.get("fallback_used", False)
        )
        
    except ProviderError as e:
        raise
    
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail={
                "error": "InternalError",
                "message": str(e)
            }
        )


@app.post("/admin/rate-limit/reset/{user_id}")
def reset_user_rate_limit(
    user_id: str,
    admin_key: str = Header(default=None, alias="X-Admin-Key")
):
    
    if admin_key != "admin123":
        raise HTTPException(status_code=401, detail="Unauthorized")
    
    success = manager.rate_limiter.reset_user(user_id)
    
    if success:
        return {"message": f"Rate limit reset for {user_id}"}
    else:
        return {"message": f"No rate limit data found for {user_id}"}


@app.on_event("startup")
async def startup_event():
    print("\n" + "=" * 60)
    print("Multi-LLM Gateway v1.0.0 Started")
    print("=" * 60)
    print(f"Providers: {manager.get_available_providers()}")
    print(f"Cache: {'Enabled' if manager.cache.enabled else 'Disabled'}")
    print("=" * 60 + "\n")


@app.on_event("shutdown")
async def shutdown_event():
    print("\n" + "=" * 60)
    print("Multi-LLM Gateway Shutting Down")
    
    stats = manager.get_stats()
    print(f"Total Requests: {stats['cost_tracking']['total_all_requests']}")
    print(f"Total Cost: ${stats['cost_tracking']['total_cost']}")
    print(f"Cache Hit Rate: {stats['cost_tracking']['cache_hit_rate']}%")
    print("=" * 60 + "\n")

@app.get("/analytics/report")
def get_analytics_report(
    admin_key: str = Header(default=None, alias="X-Admin-Key")
):
    if admin_key != "admin123":
        raise HTTPException(status_code=401, detail="Unauthorized")
    
    current_analytics = CostAnalytics(manager.tracker)
    
    return current_analytics.get_comprehensive_report()


@app.get("/analytics/providers")
def get_provider_analytics():
    current_analytics = CostAnalytics(manager.tracker)
    return current_analytics.get_spending_by_provider()


@app.get("/analytics/users")
def get_user_analytics(top_n: int = 10):
    current_analytics = CostAnalytics(manager.tracker)
    return current_analytics.get_spending_by_user(top_n)


@app.get("/analytics/daily")
def get_daily_analytics(days: int = 7):
    current_analytics = CostAnalytics(manager.tracker)
    return current_analytics.get_daily_spending(days)


@app.get("/analytics/cache")
def get_cache_analytics():
    current_analytics = CostAnalytics(manager.tracker)
    return current_analytics.get_cache_impact()


@app.get("/analytics/recommendations")
def get_recommendations():
    current_analytics = CostAnalytics(manager.tracker)
    return current_analytics.get_recommendations()


@app.get("/analytics/models")
def get_model_analytics():
    current_analytics = CostAnalytics(manager.tracker)
    return current_analytics.get_cost_by_model()