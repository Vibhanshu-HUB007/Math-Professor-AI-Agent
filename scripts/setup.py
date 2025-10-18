#!/usr/bin/env python3
"""
Setup script for Math Professor Agent
"""
import os
import sys
import subprocess
import shutil
from pathlib import Path

def check_python_version():
    """Check if Python version is compatible"""
    if sys.version_info < (3, 8):
        print("Error: Python 3.8 or higher is required")
        sys.exit(1)
    print(f"✓ Python {sys.version_info.major}.{sys.version_info.minor} detected")

def install_python_dependencies():
    """Install Python dependencies"""
    print("Installing Python dependencies...")
    try:
        subprocess.run([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"], 
                      check=True)
        print("✓ Python dependencies installed")
    except subprocess.CalledProcessError as e:
        print(f"Error installing Python dependencies: {e}")
        sys.exit(1)

def setup_environment():
    """Setup environment variables"""
    env_file = Path(".env")
    env_example = Path(".env.example")
    
    if not env_file.exists() and env_example.exists():
        shutil.copy(env_example, env_file)
        print("✓ Created .env file from template")
        print("⚠️  Please edit .env file with your API keys")
    else:
        print("✓ .env file already exists")

def check_node_and_npm():
    """Check if Node.js and npm are available"""
    try:
        subprocess.run(["node", "--version"], check=True, capture_output=True)
        subprocess.run(["npm", "--version"], check=True, capture_output=True)
        print("✓ Node.js and npm detected")
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("⚠️  Node.js and npm not found - frontend setup skipped")
        return False

def setup_frontend():
    """Setup React frontend"""
    if not check_node_and_npm():
        return
    
    frontend_dir = Path("frontend")
    if frontend_dir.exists():
        print("Installing frontend dependencies...")
        try:
            subprocess.run(["npm", "install"], cwd=frontend_dir, check=True)
            print("✓ Frontend dependencies installed")
        except subprocess.CalledProcessError as e:
            print(f"Error installing frontend dependencies: {e}")

def create_directories():
    """Create necessary directories"""
    directories = [
        "benchmark/results",
        "logs",
        ".kiro/settings"
    ]
    
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)
    
    print("✓ Created necessary directories")

def check_optional_dependencies():
    """Check for optional dependencies"""
    optional_deps = {
        "docker": "Docker for containerized deployment",
        "uvx": "uvx for MCP server management"
    }
    
    for dep, description in optional_deps.items():
        try:
            subprocess.run([dep, "--version"], check=True, capture_output=True)
            print(f"✓ {dep} detected - {description}")
        except (subprocess.CalledProcessError, FileNotFoundError):
            print(f"⚠️  {dep} not found - {description}")

def main():
    """Main setup function"""
    print("Setting up Math Professor Agent...")
    print("=" * 50)
    
    check_python_version()
    install_python_dependencies()
    setup_environment()
    create_directories()
    setup_frontend()
    check_optional_dependencies()
    
    print("\n" + "=" * 50)
    print("Setup completed!")
    print("\nNext steps:")
    print("1. Edit .env file with your API keys")
    print("2. Start the backend: uvicorn main:app --reload")
    print("3. Start the frontend: cd frontend && npm start")
    print("4. Run benchmark: python benchmark/jee_benchmark.py")

if __name__ == "__main__":
    main()