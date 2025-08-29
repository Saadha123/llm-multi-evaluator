"""Configuration management for the evaluator package"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any
import json
import os

@dataclass
class ModelConfig:
    """Configuration for a single model"""
    name: str
    provider: str  # e.g., 'openai', 'anthropic', 'huggingface'
    model_id: str
    api_key: Optional[str] = None
    base_url: Optional[str] = None
    parameters: Dict[str, Any] = field(default_factory=dict)
    
    def __post_init__(self):
        # Try to get API key from environment if not provided
        if not self.api_key:
            env_key = f"{self.provider.upper()}_API_KEY"
            self.api_key = os.getenv(env_key)

@dataclass
class EvaluatorConfig:
    """Main configuration for the evaluator"""
    models: List[ModelConfig] = field(default_factory=list)
    default_evaluation_method: str = "quality_scoring"
    evaluation_model: Optional[str] = None  # Model to use for evaluation
    parallel_requests: bool = True
    timeout: int = 30
    
    @classmethod
    def from_file(cls, config_path: str) -> 'EvaluatorConfig':
        """Load configuration from JSON file"""
        with open(config_path, 'r') as f:
            data = json.load(f)
        
        models = [ModelConfig(**model_data) for model_data in data.get('models', [])]
        return cls(
            models=models,
            default_evaluation_method=data.get('default_evaluation_method', 'quality_scoring'),
            evaluation_model=data.get('evaluation_model'),
            parallel_requests=data.get('parallel_requests', True),
            timeout=data.get('timeout', 30)
        )
    
    def to_file(self, config_path: str):
        """Save configuration to JSON file"""
        data = {
            'models': [
                {
                    'name': m.name,
                    'provider': m.provider,
                    'model_id': m.model_id,
                    'base_url': m.base_url,
                    'parameters': m.parameters
                } for m in self.models
            ],
            'default_evaluation_method': self.default_evaluation_method,
            'evaluation_model': self.evaluation_model,
            'parallel_requests': self.parallel_requests,
            'timeout': self.timeout
        }
        
        with open(config_path, 'w') as f:
            json.dump(data, f, indent=2)