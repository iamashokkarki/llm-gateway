class SmartRouter:
    
    def __init__(self):
        self.tiers = {
            "ultra_cheap": [
                {"provider": "openai", "model": "gpt-3.5-turbo", "cost_per_1k": 0.0015},
                {"provider": "google", "model": "gemini-1.5-flash", "cost_per_1k": 0.075},
            ],
            "cheap": [
                {"provider": "anthropic", "model": "claude-3-haiku-20240307", "cost_per_1k": 0.25},
                {"provider": "google", "model": "gemini-1.5-flash", "cost_per_1k": 0.075},
            ],
            "balanced": [
                {"provider": "anthropic", "model": "claude-3-5-sonnet-20241022", "cost_per_1k": 3.0},
                {"provider": "openai", "model": "gpt-4-turbo", "cost_per_1k": 10.0},
            ],
            "premium": [
                {"provider": "openai", "model": "gpt-4-turbo", "cost_per_1k": 10.0},
                {"provider": "anthropic", "model": "claude-3-5-sonnet-20241022", "cost_per_1k": 3.0},
            ]
        }
    
    def route(self, prompt, budget="balanced", available_providers=None):
        analysis = self._analyze_prompt(prompt)
        
        if budget == "ultra_cheap":
            tier = "ultra_cheap"
        elif budget == "cheap":
            if analysis["complexity"] == "very_simple":
                tier = "ultra_cheap"
            else:
                tier = "cheap"
        elif budget == "premium":
            tier = "premium"
        else:
            if analysis["complexity"] == "very_simple":
                tier = "ultra_cheap"
            elif analysis["complexity"] == "simple":
                tier = "cheap"
            elif analysis["complexity"] == "moderate":
                tier = "balanced"
            else:
                tier = "premium"
        
        options = self.tiers[tier]
        
        if available_providers:
            options = [
                opt for opt in options 
                if opt["provider"] in available_providers
            ]
        
        if not options:
            print("No providers in preferred tier, using fallback")
            for fallback_tier in ["ultra_cheap", "cheap", "balanced", "premium"]:
                options = [
                    opt for opt in self.tiers[fallback_tier]
                    if opt["provider"] in available_providers
                ]
                if options:
                    break
        
        chosen = min(options, key=lambda x: x["cost_per_1k"])
        
        estimated_tokens = len(prompt.split()) * 1.3  # Rough token estimate
        estimated_cost = (estimated_tokens / 1000) * chosen["cost_per_1k"]
        
        return {
            "provider": chosen["provider"],
            "model": chosen["model"],
            "reason": self._make_reason(tier, analysis),
            "estimated_cost": round(estimated_cost, 6),
            "tier": tier,
            "complexity": analysis["complexity"]
        }
    
    def _analyze_prompt(self, prompt):
        word_count = len(prompt.split())
        
        complexity_indicators = [
            "explain in detail",
            "analyze",
            "compare",
            "write code",
            "step by step",
            "```",  # code block
            "complex",
            "comprehensive"
        ]
        
        has_indicators = any(
            indicator in prompt.lower() 
            for indicator in complexity_indicators
        )
        
        if word_count < 20 and not has_indicators:
            complexity = "very_simple"
        elif word_count < 50 and not has_indicators:
            complexity = "simple"
        elif word_count < 200 or (word_count < 100 and has_indicators):
            complexity = "moderate"
        else:
            complexity = "complex"
        
        return {
            "word_count": word_count,
            "complexity": complexity,
            "has_code": "```" in prompt,
            "has_complexity_indicators": has_indicators
        }
    
    def _make_reason(self, tier, analysis):
        reasons = {
            "ultra_cheap": f"Very simple query ({analysis['word_count']} words) - using fastest, cheapest model",
            "cheap": f"Simple query ({analysis['word_count']} words) - using cheap model",
            "balanced": f"Moderate complexity ({analysis['word_count']} words) - using balanced model",
            "premium": f"Complex query ({analysis['word_count']} words) - using premium model"
        }
        
        return reasons.get(tier, "Auto-selected based on complexity")