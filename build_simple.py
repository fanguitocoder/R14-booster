#!/usr/bin/env python3
"""
Simple build script for creating a single executable
"""

import subprocess
import sys
import platform

def build_simple():
    """Build describe_image.py into an executable"""
    
    print("🔨 Building R14 Booster Detector...")
    
    # Basic PyInstaller command
    cmd = [
        "pyinstaller",
        "--onefile",
        "--name", "R14Booster_Detector",
        "describe_image.py"
    ]
    
    # Add platform-specific options
    if platform.system() == "Darwin":  # macOS
        cmd.append("--windowed")
    elif platform.system() == "Windows":
        cmd.append("--console")
    
    print(f"Running: {' '.join(cmd)}")
    
    try:
        result = subprocess.run(cmd, check=True)
        print("✅ Build successful!")
        print("📁 Executable: dist/R14Booster_Detector")
        
        if platform.system() == "Darwin":
            print("🍎 On macOS, you may need to:")
            print("   Right-click → Open (first time)")
        elif platform.system() == "Windows":
            print("🪟 On Windows, double-click to run")
        else:
            print("🐧 On Linux, run: ./dist/R14Booster_Detector")
            
    except subprocess.CalledProcessError as e:
        print(f"❌ Build failed: {e}")
    except FileNotFoundError:
        print("❌ PyInstaller not found. Install with:")
        print("   pip install pyinstaller")

if __name__ == "__main__":
    build_simple() 