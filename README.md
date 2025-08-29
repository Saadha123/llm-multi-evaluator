# LLM Multi-Evaluator

A flexible Python package for evaluating and comparing responses from multiple Large Language Models (LLMs).

## Features

- **Multiple Model Support**: OpenAI, Anthropic, Hugging Face, and extensible to other providers
- **Flexible Evaluation Methods**: Quality scoring, pairwise comparison, criteria-based evaluation
- **Async Processing**: Parallel or sequential request processing
- **Cost Tracking**: Estimate API costs for each model
- **Configuration Management**: JSON-based configuration with environment variable support
- **Command Line Interface**: Easy-to-use CLI for quick evaluations
- **Extensible Design**: Easy to add new models and evaluation methods

## Installation

### From PyPI (when published)
```bash
pip install llm-multi-evaluator
```

### For Development
```bash
# Clone the repository
git clone https://github.com/yourusername/llm-multi-evaluator.git
cd llm-multi-evaluator

# Install in development mode
pip install -e .

# Or with development dependencies
pip install -e ".[dev]"
```

### Building and Installing Locally
```bash
# Build the package
python -m pip install --upgrade build
python -m build

# Install the built package
pip install dist/llm_multi_evaluator-0.1.0-py3-none-any.whl
```

## Quick Start

### Command Line Usage
```bash
# Create a configuration file first (see examples/config_example.json)
llm-evaluator "Explain machine learning in simple terms" \
  --config config.json \
  --models gpt-4 claude-3 \
  --eval-method pairwise_comparison
```

### Python API Usage
```python
import asyncio
from llm_evaluator import ModelEvaluator, EvaluatorConfig, ModelConfig

# Create configuration
config = EvaluatorConfig(
    models=[
        ModelConfig(name="gpt-4", provider="openai", model_id="gpt-4"),
        ModelConfig(name="claude-3", provider="anthropic", model_id="claude-3-sonnet-20240229")
    ],
    evaluation_model="gpt-4"
)

# Create evaluator and run evaluation
evaluator = ModelEvaluator(config)
result = await evaluator.evaluate("Explain machine learning in simple terms.")

print(f"Best model: {result.best_model} (Score: {result.best_score:.2f})")
```

## Configuration

### JSON Configuration File
Create a `config.json` file (see `examples/config_example.json`):

```json
{
  "models": [
    {
      "name": "gpt-4",
      "provider": "openai",
      "model_id": "gpt-4",
      "parameters": {
        "temperature": 0.7,
        "max_tokens": 1000
      }
    }
  ],
  "default_evaluation_method": "quality_scoring",
  "evaluation_model": "gpt-4",
  "parallel_requests": true
}
```

### Environment Variables
Set API keys using environment variables:
- `OPENAI_API_KEY`: OpenAI API key
- `ANTHROPIC_API_KEY`: Anthropic API key  
- `HUGGINGFACE_API_KEY`: Hugging Face API key

### Programmatic Configuration
```python
config = EvaluatorConfig(
    models=[...],
    default_evaluation_method="quality_scoring",
    evaluation_model="gpt-4",
    parallel_requests=True
)
```

## Evaluation Methods

### Quality Scoring
Evaluates responses on multiple criteria using an LLM judge:
```python
result = await evaluator.evaluate(
    prompt="Your question here",
    evaluation_method="quality_scoring"
)
```

### Pairwise Comparison
Compares responses pairwise to determine winners:
```python
result = await evaluator.evaluate(
    prompt="Your question here",
    evaluation_method="pairwise_comparison"
)
```

### Criteria-Based Evaluation
Evaluates based on specific criteria:
```python
result = await evaluator.evaluate(
    prompt="Your question here",
    evaluation_method="criteria_based",
    criteria=["Accuracy", "Clarity", "Completeness"]
)
```

## Command Line Interface

The package includes a CLI for easy evaluations:

```bash
# Basic evaluation
llm-evaluator "What is quantum computing?" --config config.json

# Specify models and evaluation method
llm-evaluator "Explain AI ethics" \
  --config config.json \
  --models gpt-4 claude-3 llama-2 \
  --eval-method criteria_based

# Save results to file
llm-evaluator "Compare renewable energy sources" \
  --config config.json \
  --output results.json
```

### CLI Options
- `--config, -c`: Configuration file path (default: config.json)
- `--models, -m`: Specific models to use (default: all)
- `--eval-method, -e`: Evaluation method (quality_scoring, pairwise_comparison, criteria_based)
- `--evaluator-model`: Model to use for evaluation
- `--output, -o`: Output file for results (JSON format)
- `--parallel/--sequential`: Request processing mode

## Publishing to PyPI

### Prerequisites
```bash
pip install twine build
```

### Build and Upload
```bash
# Build the package
python -m build

# Upload to TestPyPI first (recommended)
python -m twine upload --repository testpypi dist/*

# Upload to PyPI
python -m twine upload dist/*
```

### Install from TestPyPI
```bash
pip install --index-url https://test.pypi.org/simple/ llm-multi-evaluator
```

## API Reference

### ModelEvaluator
Main class for running evaluations.

#### Methods
- `evaluate(prompt, models=None, evaluation_method=None, **kwargs)`: Run evaluation
- `add_model(model_config)`: Add a new model
- `remove_model(model_name)`: Remove a model
- `list_models()`: Get available models

### EvaluatorConfig
Configuration class for the evaluator.

#### Parameters
- `models`: List of ModelConfig objects
- `default_evaluation_method`: Default evaluation method to use
- `evaluation_model`: Model to use for evaluation
- `parallel_requests`: Whether to process requests in parallel

### ModelConfig
Configuration for individual models.

#### Parameters
- `name`: Unique name for the model
- `provider`: Provider name (openai, anthropic, huggingface)
- `model_id`: Model identifier
- `api_key`: API key (optional, can use environment variables)
- `parameters`: Additional model parameters

## Development

### Setting up for Development
```bash
git clone https://github.com/yourusername/llm-multi-evaluator.git
cd llm-multi-evaluator

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install in development mode with dev dependencies
pip install -e ".[dev]"
```

### Running Tests
```bash
pytest tests/
```

### Code Formatting
```bash
# Format code
black llm_evaluator/
isort llm_evaluator/

# Check types
mypy llm_evaluator/

# Lint
flake8 llm_evaluator/
```

### Project Structure
```
llm-multi-evaluator/
├── llm_evaluator/
│   ├── __init__.py
│   ├── evaluator.py          # Main evaluator class
│   ├── models.py             # Model providers
│   ├── evaluation_methods.py # Evaluation techniques
│   ├── config.py             # Configuration management
│   └── cli.py                # Command line interface
├── examples/
│   ├── basic_usage.py        # Basic usage example
│   └── config_example.json   # Example configuration
├── tests/                    # Test files
├── setup.py                  # Setup script
├── pyproject.toml           # Modern Python project config
├── requirements.txt         # Dependencies
├── README.md               # This file
└── LICENSE                 # MIT license
```

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Make your changes
4. Add tests for your changes
5. Ensure all tests pass (`pytest`)
6. Format your code (`black . && isort .`)
7. Commit your changes (`git commit -m 'Add amazing feature'`)
8. Push to the branch (`git push origin feature/amazing-feature`)
9. Open a Pull Request

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Changelog

### v0.1.0
- Initial release
- Support for OpenAI, Anthropic, and Hugging Face models
- Three evaluation methods: quality scoring, pairwise comparison, criteria-based
- Command line interface
- Async processing support
- Cost estimation