"""Different evaluation methods for comparing model responses"""

from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
from dataclasses import dataclass
import json

@dataclass
class EvaluationResult:
    """Result of evaluating a model response"""
    model_name: str
    score: float
    reasoning: Optional[str] = None
    metadata: Dict[str, Any] = None


class EvaluationMethod(ABC):
    """Abstract base class for evaluation methods"""
    
    def __init__(self, evaluator_model: Optional['ModelProvider'] = None):
        self.evaluator_model = evaluator_model
    
    @abstractmethod
    async def evaluate(self, prompt: str, responses: List[Dict[str, str]]) -> List[EvaluationResult]:
        """
        Evaluate responses and return scores
        
        Args:
            prompt: The original prompt
            responses: List of dicts with 'model_name' and 'response' keys
            
        Returns:
            List of EvaluationResult objects
        """
        pass


class QualityScoringMethod(EvaluationMethod):
    """Evaluation based on overall quality scoring"""
    
    async def evaluate(self, prompt: str, responses: List[Dict[str, str]]) -> List[EvaluationResult]:
        if not self.evaluator_model:
            raise ValueError("Quality scoring method requires an evaluator model")
        
        evaluation_prompt = self._build_evaluation_prompt(prompt, responses)
        evaluation_response = await self.evaluator_model.generate_response(evaluation_prompt)
        
        return self._parse_evaluation_response(evaluation_response, responses)
    
    def _build_evaluation_prompt(self, original_prompt: str, responses: List[Dict[str, str]]) -> str:
        responses_text = "\n\n".join([
            f"Response {i+1} (from {resp['model_name']}):\n{resp['response']}"
            for i, resp in enumerate(responses)
        ])
        
        return f"""
Please evaluate the following responses to this prompt: "{original_prompt}"

{responses_text}

Please score each response on a scale of 1-10 based on:
- Accuracy and correctness
- Helpfulness and relevance
- Clarity and coherence
- Completeness

Provide your evaluation in this JSON format:
{{
    "evaluations": [
        {{
            "response_number": 1,
            "score": 8.5,
            "reasoning": "Detailed explanation of the score"
        }},
        ...
    ]
}}
"""
    
    def _parse_evaluation_response(self, evaluation_response: str, original_responses: List[Dict[str, str]]) -> List[EvaluationResult]:
        try:
            # Extract JSON from the response
            start_idx = evaluation_response.find('{')
            end_idx = evaluation_response.rfind('}') + 1
            json_str = evaluation_response[start_idx:end_idx]
            
            evaluation_data = json.loads(json_str)
            results = []
            
            for eval_item in evaluation_data.get("evaluations", []):
                response_idx = eval_item["response_number"] - 1
                if 0 <= response_idx < len(original_responses):
                    results.append(EvaluationResult(
                        model_name=original_responses[response_idx]["model_name"],
                        score=float(eval_item["score"]),
                        reasoning=eval_item.get("reasoning"),
                        metadata={"method": "quality_scoring"}
                    ))
            
            return results
            
        except (json.JSONDecodeError, KeyError, IndexError) as e:
            # Fallback: assign equal scores if parsing fails
            return [
                EvaluationResult(
                    model_name=resp["model_name"],
                    score=5.0,
                    reasoning=f"Evaluation parsing failed: {str(e)}",
                    metadata={"method": "quality_scoring", "error": True}
                )
                for resp in original_responses
            ]


class PairwiseComparisonMethod(EvaluationMethod):
    """Evaluation using pairwise comparison between responses"""
    
    async def evaluate(self, prompt: str, responses: List[Dict[str, str]]) -> List[EvaluationResult]:
        if not self.evaluator_model:
            raise ValueError("Pairwise comparison method requires an evaluator model")
        
        # Initialize win counts
        win_counts = {resp["model_name"]: 0 for resp in responses}
        total_comparisons = 0
        
        # Compare each pair
        for i in range(len(responses)):
            for j in range(i + 1, len(responses)):
                winner = await self._compare_pair(prompt, responses[i], responses[j])
                if winner:
                    win_counts[winner] += 1
                total_comparisons += 1
        
        # Convert win counts to scores
        results = []
        for resp in responses:
            model_name = resp["model_name"]
            score = (win_counts[model_name] / total_comparisons * 10) if total_comparisons > 0 else 5.0
            results.append(EvaluationResult(
                model_name=model_name,
                score=score,
                reasoning=f"Won {win_counts[model_name]} out of {total_comparisons} comparisons",
                metadata={"method": "pairwise_comparison", "win_count": win_counts[model_name]}
            ))
        
        return results
    
    async def _compare_pair(self, prompt: str, response1: Dict[str, str], response2: Dict[str, str]) -> Optional[str]:
        comparison_prompt = f"""
Please compare these two responses to the prompt: "{prompt}"

Response A (from {response1['model_name']}):
{response1['response']}

Response B (from {response2['model_name']}):
{response2['response']}

Which response is better overall? Consider accuracy, helpfulness, clarity, and completeness.
Please respond with exactly "A" or "B" or "TIE".
"""
        
        try:
            result = await self.evaluator_model.generate_response(comparison_prompt)
            result = result.strip().upper()
            
            if "A" in result and "B" not in result:
                return response1["model_name"]
            elif "B" in result and "A" not in result:
                return response2["model_name"]
            else:
                return None  # Tie or unclear
        except:
            return None


class CriteriaBasedMethod(EvaluationMethod):
    """Evaluation based on specific criteria"""
    
    def __init__(self, evaluator_model: Optional['ModelProvider'] = None, criteria: List[str] = None):
        super().__init__(evaluator_model)
        self.criteria = criteria or [
            "Accuracy and factual correctness",
            "Relevance to the question",
            "Clarity and readability",
            "Completeness of the answer",
            "Practical usefulness"
        ]
    
    async def evaluate(self, prompt: str, responses: List[Dict[str, str]]) -> List[EvaluationResult]:
        if not self.evaluator_model:
            raise ValueError("Criteria-based method requires an evaluator model")
        
        evaluation_prompt = self._build_criteria_prompt(prompt, responses)
        evaluation_response = await self.evaluator_model.generate_response(evaluation_prompt)
        
        return self._parse_criteria_response(evaluation_response, responses)
    
    def _build_criteria_prompt(self, original_prompt: str, responses: List[Dict[str, str]]) -> str:
        responses_text = "\n\n".join([
            f"Response {i+1} (from {resp['model_name']}):\n{resp['response']}"
            for i, resp in enumerate(responses)
        ])
        
        criteria_text = "\n".join([f"- {criterion}" for criterion in self.criteria])
        
        return f"""
Please evaluate the following responses to this prompt: "{original_prompt}"

{responses_text}

Evaluate each response based on these criteria (score 1-10 for each):
{criteria_text}

Provide your evaluation in this JSON format:
{{
    "evaluations": [
        {{
            "response_number": 1,
            "criteria_scores": {{{', '.join([f'"{c}": 8.0' for c in self.criteria])}}},
            "overall_score": 8.2,
            "reasoning": "Brief explanation"
        }},
        ...
    ]
}}
"""
    
    def _parse_criteria_response(self, evaluation_response: str, original_responses: List[Dict[str, str]]) -> List[EvaluationResult]:
        try:
            start_idx = evaluation_response.find('{')
            end_idx = evaluation_response.rfind('}') + 1
            json_str = evaluation_response[start_idx:end_idx]
            
            evaluation_data = json.loads(json_str)
            results = []
            
            for eval_item in evaluation_data.get("evaluations", []):
                response_idx = eval_item["response_number"] - 1
                if 0 <= response_idx < len(original_responses):
                    results.append(EvaluationResult(
                        model_name=original_responses[response_idx]["model_name"],
                        score=float(eval_item["overall_score"]),
                        reasoning=eval_item.get("reasoning"),
                        metadata={
                            "method": "criteria_based",
                            "criteria_scores": eval_item.get("criteria_scores", {})
                        }
                    ))
            
            return results
            
        except (json.JSONDecodeError, KeyError, IndexError) as e:
            return [
                EvaluationResult(
                    model_name=resp["model_name"],
                    score=5.0,
                    reasoning=f"Evaluation parsing failed: {str(e)}",
                    metadata={"method": "criteria_based", "error": True}
                )
                for resp in original_responses
            ]