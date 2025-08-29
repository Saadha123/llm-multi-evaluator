"""Model providers and interfaces"""

from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
import asyncio
import httpx

class ModelProvider(ABC):
    """Abstract base class for model providers"""
    
    def __init__(self, config: 'ModelConfig'):
        self.config = config
    
    @abstractmethod
    async def generate_response(self, prompt: str, **kwargs) -> str:
        """Generate a response from the model"""
        pass
    
    @abstractmethod
    def estimate_cost(self, prompt: str, response: str) -> float:
        """Estimate the cost of the API call"""
        pass


class OpenAIProvider(ModelProvider):
    """OpenAI API provider"""
    
    async def generate_response(self, prompt: str, **kwargs) -> str:
        headers = {
            "Authorization": f"Bearer {self.config.api_key}",
            "Content-Type": "application/json"
        }
        
        data = {
            "model": self.config.model_id,
            "messages": [{"role": "user", "content": prompt}],
            **self.config.parameters,
            **kwargs
        }
        
        base_url = self.config.base_url or "https://api.openai.com/v1"
        
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                f"{base_url}/chat/completions",
                headers=headers,
                json=data
            )
            response.raise_for_status()
            result = response.json()
            return result["choices"][0]["message"]["content"]
    
    def estimate_cost(self, prompt: str, response: str) -> float:
        # Rough cost estimation (you'd want actual pricing data)
        prompt_tokens = len(prompt.split()) * 1.3  # Rough approximation
        response_tokens = len(response.split()) * 1.3
        
        # Example pricing for GPT-4 (you'd update this with real pricing)
        cost_per_1k_input = 0.03
        cost_per_1k_output = 0.06
        
        return (prompt_tokens / 1000 * cost_per_1k_input + 
                response_tokens / 1000 * cost_per_1k_output)


class AnthropicProvider(ModelProvider):
    """Anthropic API provider"""
    
    async def generate_response(self, prompt: str, **kwargs) -> str:
        headers = {
            "x-api-key": self.config.api_key,
            "Content-Type": "application/json",
            "anthropic-version": "2023-06-01"
        }
        
        data = {
            "model": self.config.model_id,
            "messages": [{"role": "user", "content": prompt}],
            "max_tokens": kwargs.get("max_tokens", 1000),
            **self.config.parameters
        }
        
        base_url = self.config.base_url or "https://api.anthropic.com/v1"
        
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                f"{base_url}/messages",
                headers=headers,
                json=data
            )
            response.raise_for_status()
            result = response.json()
            return result["content"][0]["text"]
    
    def estimate_cost(self, prompt: str, response: str) -> float:
        # Implement Anthropic-specific cost estimation
        prompt_tokens = len(prompt.split()) * 1.3
        response_tokens = len(response.split()) * 1.3
        
        cost_per_1k_input = 0.015  # Example pricing
        cost_per_1k_output = 0.075
        
        return (prompt_tokens / 1000 * cost_per_1k_input + 
                response_tokens / 1000 * cost_per_1k_output)



# Provider factory
def get_provider(config: 'ModelConfig') -> ModelProvider:
    """Factory function to get the appropriate provider"""
    providers = {
        'openai': OpenAIProvider,
        'anthropic': AnthropicProvider,
    }
    
    provider_class = providers.get(config.provider.lower())
    if not provider_class:
        raise ValueError(f"Unsupported provider: {config.provider}")
    
    return provider_class(config)