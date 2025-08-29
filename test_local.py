"""Simple local test of the package functionality"""

from llm_evaluator import ModelEvaluator, EvaluatorConfig, ModelConfig

def test_configuration():
    """Test configuration creation"""
    print("🧪 Testing configuration...")
    
    # Test ModelConfig
    model_config = ModelConfig(
        name="test-model",
        provider="openai",
        model_id="gpt-3.5-turbo"
    )
    
    print(f"✅ ModelConfig created: {model_config.name}")
    
    # Test EvaluatorConfig
    evaluator_config = EvaluatorConfig(
        models=[model_config],
        default_evaluation_method="quality_scoring"
    )
    
    print(f"✅ EvaluatorConfig created with {len(evaluator_config.models)} models")
    
    # Test ModelEvaluator creation (without API calls)
    evaluator = ModelEvaluator(evaluator_config)
    print(f"✅ ModelEvaluator created with evaluation methods: {list(evaluator.evaluation_methods.keys())}")
    
    return True

def test_cli_help():
    """Test that CLI help works"""
    print("\n🧪 Testing CLI help...")
    import subprocess
    result = subprocess.run(['llm-evaluator', '--help'], capture_output=True, text=True)
    
    if result.returncode == 0:
        print("✅ CLI help command works")
        return True
    else:
        print("❌ CLI help failed")
        return False

def test_config_file_loading():
    """Test loading configuration from JSON file"""
    print("\n🧪 Testing config file loading...")
    
    try:
        config = EvaluatorConfig.from_file("examples/config_example.json")
        print(f"✅ Config loaded from file with {len(config.models)} models")
        
        # Print model names
        model_names = [model.name for model in config.models]
        print(f"   Models: {', '.join(model_names)}")
        return True
        
    except Exception as e:
        print(f"❌ Config file loading failed: {e}")
        return False

def test_package_info():
    """Test package information"""
    print("\n📦 Package Information:")
    
    import llm_evaluator
    print(f"   Version: {llm_evaluator.__version__}")
    print(f"   Available classes: {llm_evaluator.__all__}")
    
    # Test each import
    from llm_evaluator import (
        ModelEvaluator, ModelProvider, EvaluationMethod, 
        EvaluatorConfig, ModelConfig
    )
    
    print("   ✅ All classes importable")
    return True

if __name__ == "__main__":
    print("🚀 Running Local Tests for LLM Multi-Evaluator\n")
    
    tests = [
        test_package_info,
        test_configuration, 
        test_cli_help,
        test_config_file_loading,
    ]
    
    passed = 0
    for test in tests:
        try:
            if test():
                passed += 1
        except Exception as e:
            print(f"❌ Test {test.__name__} failed with error: {e}")
    
    print(f"\n🎯 Test Results: {passed}/{len(tests)} tests passed")
    
    if passed == len(tests):
        print("🎉 All tests passed! Package is working correctly.")
    else:
        print("⚠️  Some tests failed. Check the output above.")
    
    print("\n📋 Next Steps:")
    print("1. Set API keys: export OPENAI_API_KEY='your-key'")  
    print("2. Create config.json based on examples/config_example.json")
    print("3. Test with real API: llm-evaluator 'Test prompt' --config config.json")