"""Script to upload package to PyPI"""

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
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} failed")
        if e.stderr:
            print(f"Error: {e.stderr}")
        return False

def main():
    """Upload package to PyPI"""
    # Change to project root
    project_root = Path(__file__).parent.parent
    os.chdir(project_root)
    
    print("📤 Uploading llm-multi-evaluator to PyPI")
    
    # Check if dist directory exists
    if not Path("dist").exists():
        print("❌ No dist directory found. Run build_and_install.py first.")
        return False
    
    # Install twine if not available
    run_command("pip install --upgrade twine", "Installing/upgrading twine")
    
    # Check the package
    if not run_command("python -m twine check dist/*", "Checking package"):
        return False
    
    # Upload to TestPyPI first (recommended)
    print("\n🧪 Uploading to TestPyPI first...")
    test_upload = input("Upload to TestPyPI first? (y/n): ").lower().strip()
    
    if test_upload == 'y':
        if not run_command("python -m twine upload --repository testpypi dist/*", 
                          "Uploading to TestPyPI"):
            print("❌ TestPyPI upload failed")
            return False
        
        print("✅ Uploaded to TestPyPI!")
        print("Test with: pip install --index-url https://test.pypi.org/simple/ llm-multi-evaluator")
        
        # Ask if they want to continue to production PyPI
        prod_upload = input("\nUpload to production PyPI? (y/n): ").lower().strip()
        if prod_upload != 'y':
            print("Stopping here. Test your package from TestPyPI first!")
            return True
    
    # Upload to production PyPI
    print("\n🚀 Uploading to production PyPI...")
    confirm = input("Are you sure you want to upload to production PyPI? (yes/no): ").lower().strip()
    
    if confirm != 'yes':
        print("Upload cancelled.")
        return True
    
    if not run_command("python -m twine upload dist/*", "Uploading to PyPI"):
        return False
    
    print("🎉 Package uploaded to PyPI successfully!")
    print("Install with: pip install llm-multi-evaluator")
    
    return True

if __name__ == "__main__":
    if main():
        sys.exit(0)
    else:
        sys.exit(1)