"""
Multi-Model LLM Evaluator Package
A flexible package for evaluating and comparing responses from multiple LLMs
"""

from .evaluator import ModelEvaluator
from .models import ModelProvider
from .evaluation_methods import EvaluationMethod
from .config import EvaluatorConfig, ModelConfig

__version__ = "0.1.0"
__all__ = ["ModelEvaluator", "ModelProvider", "EvaluationMethod", "EvaluatorConfig", "ModelConfig"]