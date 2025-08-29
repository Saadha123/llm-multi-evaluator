"""Main evaluator class that orchestrates the evaluation process"""

import asyncio
from typing import List, Dict, Any, Optional, Union
from dataclasses import dataclass
import time

from .config import EvaluatorConfig, ModelConfig
from .models import get_provider, ModelProvider
from .evaluation_methods import (
    EvaluationMethod, 
    QualityScoringMethod, 
    PairwiseComparisonMethod,
    CriteriaBasedMethod,
    EvaluationResult
)

@dataclass
class ModelResponse:
    """Response from a single model"""
    model_name: str
    response: str
    latency: float
    estimated_cost: float
    error: Optional[str] = None

@dataclass
class EvaluationSummary:
    """Summary of the entire evaluation process"""
    prompt: str
    responses: List[ModelResponse]
    evaluations: List[EvaluationResult]
    best_model: str
    best_score: float
    total_time: float
    total_cost: float
    evaluation_method: str


class ModelEvaluator:
    """Main evaluator class for comparing multiple LLM responses"""
    
    def __init__(self, config: Union[EvaluatorConfig, str]):
        """
        Initialize the evaluator
        
        Args:
            config: Either an EvaluatorConfig object or path to config file
        """
        if isinstance(config, str):
            self.config = EvaluatorConfig.from_file(config)
        else:
            self.config = config
        
        self.providers = {}
        self._setup_providers()
        
        # Setup evaluation methods
        self.evaluation_methods = {
            'quality_scoring': QualityScoringMethod,
            'pairwise_comparison': PairwiseComparisonMethod,
            'criteria_based': CriteriaBasedMethod
        }
    
    def _setup_providers(self):
        """Initialize model providers from config"""
        for model_config in self.config.models:
            try:
                provider = get_provider(model_config)
                self.providers[model_config.name] = provider
            except Exception as e:
                print(f"Warning: Failed to initialize {model_config.name}: {e}")
    
    def add_model(self, model_config: ModelConfig):
        """Add a new model to the evaluator"""
        try:
            provider = get_provider(model_config)
            self.providers[model_config.name] = provider
            self.config.models.append(model_config)
        except Exception as e:
            raise ValueError(f"Failed to add model {model_config.name}: {e}")
    
    def remove_model(self, model_name: str):
        """Remove a model from the evaluator"""
        if model_name in self.providers:
            del self.providers[model_name]
            self.config.models = [m for m in self.config.models if m.name != model_name]
    
    def list_models(self) -> List[str]:
        """Get list of available model names"""
        return list(self.providers.keys())
    
    async def evaluate(self, 
                      prompt: str,
                      models: Optional[List[str]] = None,
                      evaluation_method: Optional[str] = None,
                      evaluator_model: Optional[str] = None,
                      **kwargs) -> EvaluationSummary:
        """
        Evaluate responses from multiple models
        
        Args:
            prompt: The prompt to send to all models
            models: List of model names to use (default: all available)
            evaluation_method: Method to use for evaluation
            evaluator_model: Model to use for evaluation (if needed)
            **kwargs: Additional parameters for model generation
            
        Returns:
            EvaluationSummary with all results
        """
        start_time = time.time()
        
        # Select models to use
        if models is None:
            models = list(self.providers.keys())
        else:
            # Validate model names
            invalid_models = set(models) - set(self.providers.keys())
            if invalid_models:
                raise ValueError(f"Unknown models: {invalid_models}")
        
        # Generate responses from all models
        responses = await self._generate_responses(prompt, models, **kwargs)
        
        # Filter out failed responses
        successful_responses = [r for r in responses if r.error is None]
        
        if not successful_responses:
            raise RuntimeError("All models failed to generate responses")
        
        # Set up evaluation method
        method_name = evaluation_method or self.config.default_evaluation_method
        if method_name not in self.evaluation_methods:
            raise ValueError(f"Unknown evaluation method: {method_name}")
        
        # Get evaluator model if needed
        evaluator_provider = None
        if evaluator_model:
            if evaluator_model not in self.providers:
                raise ValueError(f"Evaluator model {evaluator_model} not available")
            evaluator_provider = self.providers[evaluator_model]
        elif self.config.evaluation_model:
            if self.config.evaluation_model in self.providers:
                evaluator_provider = self.providers[self.config.evaluation_model]
        
        # Create evaluation method instance
        method_class = self.evaluation_methods[method_name]
        if method_name == 'criteria_based' and 'criteria' in kwargs:
            method = method_class(evaluator_provider, criteria=kwargs['criteria'])
        else:
            method = method_class(evaluator_provider)
        
        # Perform evaluation
        response_dicts = [
            {"model_name": r.model_name, "response": r.response}
            for r in successful_responses
        ]
        
        evaluations = await method.evaluate(prompt, response_dicts)
        
        # Find best model
        best_evaluation = max(evaluations, key=lambda x: x.score)
        
        # Calculate totals
        total_time = time.time() - start_time
        total_cost = sum(r.estimated_cost for r in responses)
        
        return EvaluationSummary(
            prompt=prompt,
            responses=responses,
            evaluations=evaluations,
            best_model=best_evaluation.model_name,
            best_score=best_evaluation.score,
            total_time=total_time,
            total_cost=total_cost,
            evaluation_method=method_name
        )
    
    async def _generate_responses(self, prompt: str, models: List[str], **kwargs) -> List[ModelResponse]:
        """Generate responses from specified models"""
        if self.config.parallel_requests:
            # Generate all responses in parallel
            tasks = []
            for model_name in models:
                task = self._generate_single_response(prompt, model_name, **kwargs)
                tasks.append(task)
            
            return await asyncio.gather(*tasks, return_exceptions=True)
        else:
            # Generate responses sequentially
            responses = []
            for model_name in models:
                response = await self._generate_single_response(prompt, model_name, **kwargs)
                responses.append(response)
            return responses
    
    async def _generate_single_response(self, prompt: str, model_name: str, **kwargs) -> ModelResponse:
        """Generate a single response from a model"""
        provider = self.providers[model_name]
        start_time = time.time()
        
        try:
            response = await provider.generate_response(prompt, **kwargs)
            latency = time.time() - start_time
            cost = provider.estimate_cost(prompt, response)
            
            return ModelResponse(
                model_name=model_name,
                response=response,
                latency=latency,
                estimated_cost=cost
            )
        
        except Exception as e:
            latency = time.time() - start_time
            return ModelResponse(
                model_name=model_name,
                response="",
                latency=latency,
                estimated_cost=0.0,
                error=str(e)
            )