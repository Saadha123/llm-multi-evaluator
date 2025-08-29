"""Command line interface for the LLM evaluator"""

import asyncio
import argparse
import json
import sys
from pathlib import Path

from .evaluator import ModelEvaluator
from .config import EvaluatorConfig

def main():
    """Main CLI entry point"""
    parser = argparse.ArgumentParser(description="Evaluate responses from multiple LLMs")
    parser.add_argument("prompt", help="The prompt to evaluate")
    parser.add_argument("-c", "--config", default="config.json", 
                       help="Path to configuration file")
    parser.add_argument("-m", "--models", nargs="+", 
                       help="Specific models to use (default: all)")
    parser.add_argument("-e", "--eval-method", default="quality_scoring",
                       choices=["quality_scoring", "pairwise_comparison", "criteria_based"],
                       help="Evaluation method to use")
    parser.add_argument("--evaluator-model", 
                       help="Model to use for evaluation")
    parser.add_argument("-o", "--output", 
                       help="Output file for results (JSON format)")
    parser.add_argument("--parallel/--sequential", default=True,
                       help="Run requests in parallel or sequential")
    
    args = parser.parse_args()
    
    # Check if config file exists
    if not Path(args.config).exists():
        print(f"Error: Configuration file {args.config} not found.")
        print("Please create a configuration file or specify a different path.")
        sys.exit(1)
    
    # Run the evaluation
    try:
        result = asyncio.run(run_evaluation(args))
        
        # Output results
        if args.output:
            save_results(result, args.output)
            print(f"Results saved to {args.output}")
        else:
            display_results(result)
            
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)

async def run_evaluation(args):
    """Run the evaluation with given arguments"""
    # Load configuration
    config = EvaluatorConfig.from_file(args.config)
    
    # Override parallel setting if specified
    if hasattr(args, 'parallel'):
        config.parallel_requests = args.parallel
    
    # Create evaluator
    evaluator = ModelEvaluator(config)
    
    # Run evaluation
    result = await evaluator.evaluate(
        prompt=args.prompt,
        models=args.models,
        evaluation_method=args.eval_method,
        evaluator_model=args.evaluator_model
    )
    
    return result

def display_results(result):
    """Display results in a nice format"""
    print(f"\n📝 Prompt: {result.prompt}")
    print(f"🏆 Best Model: {result.best_model} (Score: {result.best_score:.2f})")
    print(f"⏱️  Total Time: {result.total_time:.2f}s")
    print(f"💰 Total Cost: ${result.total_cost:.4f}")
    print(f"🔍 Evaluation Method: {result.evaluation_method}")
    
    print(f"\n{'='*60}")
    print("📊 EVALUATION RESULTS")
    print(f"{'='*60}")
    
    # Sort evaluations by score (descending)
    sorted_evals = sorted(result.evaluations, key=lambda x: x.score, reverse=True)
    
    for i, evaluation in enumerate(sorted_evals, 1):
        print(f"{i}. {evaluation.model_name}: {evaluation.score:.2f}/10")
        if evaluation.reasoning:
            print(f"   💭 {evaluation.reasoning}")
        
        # Find corresponding response
        response = next(r for r in result.responses if r.model_name == evaluation.model_name)
        if response.error:
            print(f"   ❌ Error: {response.error}")
        else:
            print(f"   ⏱️  Response Time: {response.latency:.2f}s")
            print(f"   💰 Cost: ${response.estimated_cost:.4f}")
        print()
    
    print(f"\n{'='*60}")
    print("📝 SAMPLE RESPONSES")
    print(f"{'='*60}")
    
    for response in result.responses:
        if not response.error:
            print(f"\n🤖 {response.model_name}:")
            print("-" * 50)
            # Show first 200 characters
            preview = response.response[:200]
            if len(response.response) > 200:
                preview += "..."
            print(preview)

def save_results(result, output_path):
    """Save results to JSON file"""
    output_data = {
        "prompt": result.prompt,
        "best_model": result.best_model,
        "best_score": result.best_score,
        "total_time": result.total_time,
        "total_cost": result.total_cost,
        "evaluation_method": result.evaluation_method,
        "evaluations": [
            {
                "model_name": e.model_name,
                "score": e.score,
                "reasoning": e.reasoning,
                "metadata": e.metadata
            }
            for e in result.evaluations
        ],
        "responses": [
            {
                "model_name": r.model_name,
                "response": r.response,
                "latency": r.latency,
                "estimated_cost": r.estimated_cost,
                "error": r.error
            }
            for r in result.responses
        ]
    }
    
    with open(output_path, 'w') as f:
        json.dump(output_data, f, indent=2)

if __name__ == "__main__":
    main()