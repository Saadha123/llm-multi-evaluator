"""Script to build and install the package locally"""

import subprocess
import sys
import os
from pathlib import Path

def run_command(cmd, description):
    """Run a command and handle errors"""
    print(f"🔨 {description}...")
    try:
        result = subprocess.run(cmd, shell=True, check=True, capture_output=True, text=True)
        print(f"✅ {description} completed")
        if result.stdout:
            print(result.stdout)
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} failed")
        if e.stderr:
            print(f"Error: {e.stderr}")
        if e.stdout:
            print(f"Output: {e.stdout}")
        return False

def main():
    """Build and install the package"""
    # Change to project root
    project_root = Path(__file__).parent.parent
    os.chdir(project_root)
    
    print("🚀 Building and installing llm-multi-evaluator package")
    print(f"📁 Working directory: {project_root}")
    
    # Clean previous builds
    if Path("dist").exists():
        print("🧹 Cleaning previous builds...")
        subprocess.run("rm -rf dist build *.egg-info", shell=True)
    
    # Install build dependencies
    if not run_command("pip install --upgrade build twine", "Installing build dependencies"):
        return False
    
    # Build the package
    if not run_command("python -m build", "Building package"):
        return False
    
    # List built files
    dist_files = list(Path("dist").glob("*"))
    print(f"📦 Built files: {[f.name for f in dist_files]}")
    
    # Install the package
    wheel_file = next((f for f in dist_files if f.suffix == ".whl"), None)
    if wheel_file:
        install_cmd = f"pip install --force-reinstall {wheel_file}"
        if not run_command(install_cmd, "Installing package"):
            return False
    else:
        print("❌ No wheel file found to install")
        return False
    
    # Test the installation
    print("🧪 Testing installation...")
    try:
        import llm_evaluator
        print(f"✅ Package imported successfully (version: {llm_evaluator.__version__})")
        
        # Test CLI
        result = subprocess.run("llm-evaluator --help", shell=True, capture_output=True, text=True)
        if result.returncode == 0:
            print("✅ CLI command works")
        else:
            print("⚠️  CLI command may have issues")
            
    except ImportError as e:
        print(f"❌ Package import failed: {e}")
        return False
    
    print("\n🎉 Package built and installed successfully!")
    print("\n📋 Next steps:")
    print("1. Create a config.json file with your model configurations")
    print("2. Set environment variables for API keys (OPENAI_API_KEY, ANTHROPIC_API_KEY, etc.)")
    print("3. Test with: llm-evaluator 'Your test prompt' --config config.json")
    
    return True

if __name__ == "__main__":
    if main():
        sys.exit(0)
    else:
        sys.exit(1)