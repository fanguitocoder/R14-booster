#!/usr/bin/env python3
"""
Setup script for R14 Booster
Helps users configure their environment and API keys
"""

import os
import sys

def check_dependencies():
    """Check if required dependencies are installed"""
    print("🔍 Checking dependencies...")
    
    missing_deps = []
    
    try:
        import openai
        print("✅ openai")
    except ImportError:
        missing_deps.append("openai")
        print("❌ openai")
    
    try:
        import serial
        print("✅ pyserial")
    except ImportError:
        missing_deps.append("pyserial")
        print("❌ pyserial")
    
    try:
        from PIL import Image
        print("✅ Pillow")
    except ImportError:
        missing_deps.append("Pillow")
        print("❌ Pillow")
    
    try:
        from dotenv import load_dotenv
        print("✅ python-dotenv")
    except ImportError:
        missing_deps.append("python-dotenv")
        print("❌ python-dotenv")
    
    if missing_deps:
        print(f"\n❌ Missing dependencies: {', '.join(missing_deps)}")
        print("💡 Install with: pip install -r requirements.txt")
        return False
    
    print("✅ All dependencies installed!")
    return True

def check_api_key():
    """Check if OpenAI API key is configured"""
    print("\n🔑 Checking API key configuration...")
    
    # Try to load from .env file
    try:
        from dotenv import load_dotenv
        load_dotenv()
    except ImportError:
        pass
    
    api_key = os.environ.get("OPENAI_API_KEY")
    
    if not api_key:
        print("❌ OPENAI_API_KEY not found in environment")
        print("💡 Please set your API key:")
        print("   1. Create a .env file in the project root")
        print("   2. Add: OPENAI_API_KEY=your_api_key_here")
        print("   3. Get your API key from: https://platform.openai.com/api-keys")
        return False
    
    if api_key == "your_openai_api_key_here":
        print("❌ Please replace 'your_openai_api_key_here' with your actual API key")
        return False
    
    # Mask the API key for display
    masked_key = api_key[:8] + "*" * (len(api_key) - 12) + api_key[-4:] if len(api_key) > 12 else "***"
    print(f"✅ API key configured: {masked_key}")
    return True

def create_env_file():
    """Create .env file if it doesn't exist"""
    if os.path.exists(".env"):
        print("✅ .env file already exists")
        return True
    
    print("📝 Creating .env file...")
    
    env_content = """# OpenAI API Configuration
# Replace with your actual OpenAI API key
OPENAI_API_KEY=your_openai_api_key_here

# Optional: Arduino Configuration
# Uncomment and modify if you have specific Arduino settings
# ARDUINO_PORT=/dev/tty.usbmodem*
# ARDUINO_BAUDRATE=9600

# Optional: Debug Settings
# Set to true to enable debug mode
# DEBUG_MODE=false

# Optional: Screenshot Settings
# Set to true to save screenshots permanently
# SAVE_SCREENSHOTS=false
"""
    
    try:
        with open(".env", "w") as f:
            f.write(env_content)
        print("✅ .env file created")
        print("💡 Please edit .env and add your actual OpenAI API key")
        return True
    except Exception as e:
        print(f"❌ Failed to create .env file: {e}")
        return False

def check_gitignore():
    """Check if .gitignore includes sensitive files"""
    print("\n🔒 Checking .gitignore...")
    
    if not os.path.exists(".gitignore"):
        print("❌ .gitignore file not found")
        return False
    
    with open(".gitignore", "r") as f:
        content = f.read()
    
    required_patterns = [
        ".env",
        "*.env",
        "__pycache__/",
        "*.pyc",
        "venv/",
        "images/debug_*.png",
        "screenshots/"
    ]
    
    missing_patterns = []
    for pattern in required_patterns:
        if pattern not in content:
            missing_patterns.append(pattern)
    
    if missing_patterns:
        print(f"❌ Missing patterns in .gitignore: {', '.join(missing_patterns)}")
        return False
    
    print("✅ .gitignore properly configured")
    return True

def main():
    """Main setup function"""
    print("🚀 R14 Booster Setup")
    print("=" * 30)
    
    # Check dependencies
    if not check_dependencies():
        print("\n❌ Please install missing dependencies first")
        return False
    
    # Create .env file if needed
    if not os.path.exists(".env"):
        if not create_env_file():
            return False
    
    # Check API key
    if not check_api_key():
        print("\n❌ Please configure your API key first")
        return False
    
    # Check .gitignore
    if not check_gitignore():
        print("\n⚠️ .gitignore may not be properly configured")
    
    print("\n✅ Setup complete!")
    print("\n📋 Next steps:")
    print("   1. Test the system: python describe_image.py images/1.png")
    print("   2. Monitor display: python describe_image.py --monitor")
    print("   3. View debug screenshots: python view_debug_screenshots.py list")
    
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1) 