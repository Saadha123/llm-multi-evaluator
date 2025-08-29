"""
OpenAI model comparison example
"""

import asyncio
import os
from llm_evaluator import ModelEvaluator, EvaluatorConfig, ModelConfig
from dotenv import load_dotenv
load_dotenv()

async def main():
    print(f"🔑 OpenAI Key: {'✅ Set' if os.getenv('OPENAI_API_KEY') else '❌ Missing'}")

    # Create configuration with OpenAI models only
    config = EvaluatorConfig(
        models=[
            ModelConfig(
                name="gpt-4",
                provider="openai",
                model_id="gpt-4",
                parameters={"temperature": 0.7, "max_tokens": 200}
            ),
            ModelConfig(
                name="gpt-3.5-turbo",
                provider="openai",
                model_id="gpt-3.5-turbo",
                parameters={"temperature": 0.7, "max_tokens": 200}
            ),
            ModelConfig(
                name="gpt-4-turbo",
                provider="openai",
                model_id="gpt-4-turbo",
                parameters={"temperature": 0.5, "max_tokens": 200}
            )
        ],
        evaluation_model="gpt-4",
        default_evaluation_method="quality_scoring"
    )

    evaluator = ModelEvaluator(config)

    # Simple prompt for testing
    prompt = "What is machine learning?"

    print(f"\n🧪 Testing with prompt: {prompt}")
    print("-" * 50)

    try:
        # Test with timeout to prevent hanging
        result = await asyncio.wait_for(
            evaluator.evaluate(
                prompt=prompt,
                models=["gpt-4", "gpt-3.5-turbo", "gpt-4-turbo"],
                evaluation_method="quality_scoring"
            ),
            timeout=120.0  # 2 minute timeout
        )

        print(f"✅ SUCCESS!")
        print(f"Best Model: {result.best_model} (Score: {result.best_score:.2f})")
        print(f"Total Time: {result.total_time:.2f}s")
        print(f"Total Cost: ${result.total_cost:.4f}")

        print(f"\n📝 Individual Responses:")
        for response in result.responses:
            if response.error:
                print(f"❌ {response.model_name}: {response.error}")
            else:
                print(f"✅ {response.model_name}: {response.response[:50]}...")

        print(f"\n📊 Evaluation Scores:")
        for evaluation in result.evaluations:
            print(f"  {evaluation.model_name}: {evaluation.score:.2f}/10")
            if evaluation.reasoning:
                print(f"    💭 {evaluation.reasoning}")

    except asyncio.TimeoutError:
        print("⏰ Test timed out after 2 minutes")
    except Exception as e:
        print(f"❌ Test failed: {e}")
        import traceback
        traceback.print_exc()

async def test_pairwise_comparison():
    """Test pairwise comparison between different OpenAI models"""
    print(f"\n🧪 PAIRWISE COMPARISON TEST - OpenAI Models")
    print("=" * 50)

    config = EvaluatorConfig(
        models=[
            ModelConfig(
                name="gpt-4",
                provider="openai",
                model_id="gpt-4",
                parameters={"temperature": 0.5, "max_tokens": 150}
            ),
            ModelConfig(
                name="gpt-3.5-turbo",
                provider="openai",
                model_id="gpt-3.5-turbo",
                parameters={"temperature": 0.5, "max_tokens": 150}
            )
        ],
        evaluation_model="gpt-4"
    )

    evaluator = ModelEvaluator(config)

    try:
        result = await asyncio.wait_for(
            evaluator.evaluate(
                prompt="Explain the concept of artificial intelligence in simple terms.",
                evaluation_method="pairwise_comparison"
            ),
            timeout=90.0
        )

        print(f"✅ Pairwise comparison SUCCESS!")
        print(f"Winner: {result.best_model} (Score: {result.best_score:.2f})")

        return True

    except Exception as e:
        print(f"❌ Pairwise test failed: {e}")
        return False

async def test_different_temperatures():
    """Test same model with different temperature settings"""
    print(f"\n🧪 TEMPERATURE COMPARISON TEST")
    print("=" * 40)

    config = EvaluatorConfig(
        models=[
            ModelConfig(
                name="gpt-3.5-creative",
                provider="openai",
                model_id="gpt-3.5-turbo",
                parameters={"temperature": 0.9, "max_tokens": 150}
            ),
            ModelConfig(
                name="gpt-3.5-balanced",
                provider="openai",
                model_id="gpt-3.5-turbo",
                parameters={"temperature": 0.5, "max_tokens": 150}
            ),
            ModelConfig(
                name="gpt-3.5-focused",
                provider="openai",
                model_id="gpt-3.5-turbo",
                parameters={"temperature": 0.1, "max_tokens": 150}
            ),
            ModelConfig(
                name="gpt-4-evaluator",
                provider="openai",
                model_id="gpt-4",
                parameters={"temperature": 0.3, "max_tokens": 200}
            )
        ],
        evaluation_model="gpt-4-evaluator"
    )

    evaluator = ModelEvaluator(config)

    try:
        result = await asyncio.wait_for(
            evaluator.evaluate(
                prompt="Write a creative story about a robot learning to paint.",
                evaluation_method="quality_scoring"
            ),
            timeout=60.0
        )

        print(f"✅ Temperature test SUCCESS!")
        print(f"Best Model: {result.best_model} (Score: {result.best_score:.2f})")

        return True

    except Exception as e:
        print(f"❌ Temperature test failed: {e}")
        return False

if __name__ == "__main__":
    print("🚀 OPENAI MODEL EVALUATOR")
    print("=" * 40)

    # Run tests in order
    asyncio.run(main())
    asyncio.run(test_pairwise_comparison())
    asyncio.run(test_different_temperatures())