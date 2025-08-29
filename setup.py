"""Setup script for the LLM evaluator package"""

from setuptools import setup, find_packages
import os

# Read README for long description
def read_readme():
    readme_path = os.path.join(os.path.dirname(__file__), "README.md")
    if os.path.exists(readme_path):
        with open(readme_path, "r", encoding="utf-8") as fh:
            return fh.read()
    return "A flexible package for evaluating and comparing responses from multiple LLMs"

setup(
    name="llm-multi-evaluator",  # Changed name to avoid conflicts
    version="0.1.0",
    author="Your Name",
    author_email="your.email@example.com",
    description="A flexible package for evaluating and comparing responses from multiple LLMs",
    long_description=read_readme(),
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/llm-multi-evaluator",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
    ],
    python_requires=">=3.8",
    install_requires=[
        "httpx>=0.24.0",
    ],
    extras_require={
        "dev": [
            "pytest>=7.0.0",
            "pytest-asyncio>=0.21.0",
            "black>=22.0.0",
            "isort>=5.0.0",
            "flake8>=4.0.0",
            "mypy>=1.0.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "llm-evaluator=llm_evaluator.cli:main",
        ],
    },
    keywords="llm evaluation ai machine-learning nlp",
    project_urls={
        "Bug Reports": "https://github.com/yourusername/llm-multi-evaluator/issues",
        "Source": "https://github.com/yourusername/llm-multi-evaluator",
        "Documentation": "https://github.com/yourusername/llm-multi-evaluator#readme",
    },
)