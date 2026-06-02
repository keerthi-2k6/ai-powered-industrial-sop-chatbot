#!/usr/bin/env python3
"""
Setup script for AI-Powered Industrial Chatbot
This script automates the initial setup process
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path

def run_command(command, description=""):
    """Run a command and handle errors"""
    print(f"🔄 {description}")
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✅ {description} - Success")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} - Failed")
        print(f"Error: {e.stderr}")
        return False

def check_python_version():
    """Check if Python version is compatible"""
    if sys.version_info < (3, 8):
        print("❌ Python 3.8 or higher is required")
        print(f"Current version: {sys.version}")
        return False
    print(f"✅ Python {sys.version.split()[0]} detected")
    return True

def create_virtual_environment():
    """Create virtual environment"""
    if os.path.exists("venv"):
        print("📁 Virtual environment already exists")
        return True
    
    return run_command("python -m venv venv", "Creating virtual environment")

def activate_virtual_environment():
    """Get activation command for virtual environment"""
    if os.name == 'nt':  # Windows
        return "venv\\Scripts\\activate"
    else:  # Unix/Linux/macOS
        return "source venv/bin/activate"

def install_dependencies():
    """Install required dependencies"""
    if os.name == 'nt':  # Windows
        pip_cmd = "venv\\Scripts\\pip"
    else:  # Unix/Linux/macOS
        pip_cmd = "venv/bin/pip"
    
    return run_command(f"{pip_cmd} install -r requirements.txt", "Installing dependencies")

def generate_sample_sops():
    """Generate sample SOP files"""
    return run_command("python generate_sop.py", "Generating sample SOPs")

def build_vector_index():
    """Build the vector index"""
    return run_command("python ingest.py --docs sop_docs", "Building vector index")

def create_directories():
    """Create necessary directories"""
    directories = ["logs", "backups", "index_data"]
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
        print(f"📁 Created directory: {directory}")

def create_env_file():
    """Create environment file with default settings"""
    env_content = """# SOP Chatbot Environment Configuration
# Uncomment and modify as needed

# Model Configuration
# SENTENCE_TRANSFORMER_MODEL=all-MiniLM-L6-v2

# Server Configuration
# HOST=127.0.0.1
# PORT=8000

# Logging Configuration
# LOG_LEVEL=INFO
# LOG_FILE=logs/sop-chatbot.log

# Security Configuration
# SECRET_KEY=your-secret-key-here
"""
    
    if not os.path.exists(".env"):
        with open(".env", "w") as f:
            f.write(env_content)
        print("📄 Created .env file with default settings")

def create_startup_script():
    """Create startup script for easy launching"""
    if os.name == 'nt':  # Windows
        script_content = """@echo off
echo Starting SOP Chatbot...
call venv\\Scripts\\activate
python main.py
pause
"""
        with open("start.bat", "w") as f:
            f.write(script_content)
        print("📄 Created start.bat for Windows")
    else:  # Unix/Linux/macOS
        script_content = """#!/bin/bash
echo "Starting SOP Chatbot..."
source venv/bin/activate
python main.py
"""
        with open("start.sh", "w") as f:
            f.write(script_content)
        os.chmod("start.sh", 0o755)
        print("📄 Created start.sh for Unix/Linux/macOS")

def main():
    """Main setup function"""
    print("🚀 AI-Powered Industrial Chatbot Setup")
    print("=" * 50)
    
    # Check Python version
    if not check_python_version():
        sys.exit(1)
    
    # Create directories
    create_directories()
    
    # Create virtual environment
    if not create_virtual_environment():
        print("❌ Failed to create virtual environment")
        sys.exit(1)
    
    # Install dependencies
    if not install_dependencies():
        print("❌ Failed to install dependencies")
        sys.exit(1)
    
    # Generate sample SOPs
    if not generate_sample_sops():
        print("❌ Failed to generate sample SOPs")
        sys.exit(1)
    
    # Build vector index
    if not build_vector_index():
        print("❌ Failed to build vector index")
        sys.exit(1)
    
    # Create configuration files
    create_env_file()
    create_startup_script()
    
    print("\n🎉 Setup completed successfully!")
    print("=" * 50)
    print("📋 Next steps:")
    print(f"1. Activate virtual environment: {activate_virtual_environment()}")
    print("2. Start the application: python main.py")
    print("3. Open browser to: http://localhost:8000")
    print("\n💡 Quick start commands:")
    if os.name == 'nt':
        print("   Windows: start.bat")
    else:
        print("   Unix/Linux/macOS: ./start.sh")
    print("\n📚 For more information, see README.md")

if __name__ == "__main__":
    main()


