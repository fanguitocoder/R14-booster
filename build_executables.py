#!/usr/bin/env python3
"""
Build script for creating executables from R14 Booster Python code
"""

import os
import subprocess
import sys
import platform

def install_pyinstaller():
    """Install PyInstaller if not already installed"""
    try:
        import PyInstaller
        print("✅ PyInstaller already installed")
    except ImportError:
        print("📦 Installing PyInstaller...")
        subprocess.run([sys.executable, "-m", "pip", "install", "pyinstaller"])
        print("✅ PyInstaller installed")

def build_executable(script_name, output_name=None):
    """Build an executable from a Python script"""
    if output_name is None:
        output_name = script_name.replace('.py', '')
    
    print(f"🔨 Building {script_name}...")
    
    # Determine platform-specific options
    system = platform.system()
    if system == "Darwin":  # macOS
        cmd = [
            "pyinstaller",
            "--onefile",
            "--windowed",  # No console window on macOS
            "--name", output_name,
            script_name
        ]
    elif system == "Windows":
        cmd = [
            "pyinstaller",
            "--onefile",
            "--console",  # Show console on Windows
            "--name", output_name,
            script_name
        ]
    else:  # Linux
        cmd = [
            "pyinstaller",
            "--onefile",
            "--name", output_name,
            script_name
        ]
    
    # Add hidden imports for your project
    cmd.extend([
        "--hidden-import", "openai",
        "--hidden-import", "serial",
        "--hidden-import", "subprocess",
        "--hidden-import", "tempfile",
        "--hidden-import", "base64",
        "--hidden-import", "json",
        "--hidden-import", "time",
        "--hidden-import", "os"
    ])
    
    # Add data files if needed
    if os.path.exists("images"):
        cmd.extend(["--add-data", "images:images"])
    
    print(f"Running: {' '.join(cmd)}")
    result = subprocess.run(cmd, capture_output=True, text=True)
    
    if result.returncode == 0:
        print(f"✅ Successfully built {output_name}")
        print(f"📁 Executable location: dist/{output_name}")
    else:
        print(f"❌ Failed to build {output_name}")
        print(f"Error: {result.stderr}")
    
    return result.returncode == 0

def main():
    """Main build function"""
    print("🚀 R14 Booster Executable Builder")
    print("=" * 40)
    
    # Install PyInstaller
    install_pyinstaller()
    
    # List of scripts to build
    scripts = [
        ("describe_image.py", "R14Booster_Detector"),
        ("auto_join_battle.py", "R14Booster_AutoJoin"),
        ("arduino_controller.py", "R14Booster_Arduino"),
        ("test_arduino_integration.py", "R14Booster_Test")
    ]
    
    # Build each script
    success_count = 0
    for script, output_name in scripts:
        if os.path.exists(script):
            if build_executable(script, output_name):
                success_count += 1
        else:
            print(f"⚠️ Script not found: {script}")
    
    print(f"\n📊 Build Summary:")
    print(f"✅ Successful: {success_count}/{len(scripts)}")
    print(f"❌ Failed: {len(scripts) - success_count}/{len(scripts)}")
    
    if success_count > 0:
        print(f"\n🎉 Executables created in 'dist/' folder!")
        print("💡 You can now run them without Python installed.")
        
        # Show platform-specific instructions
        system = platform.system()
        if system == "Darwin":
            print("\n🍎 macOS Instructions:")
            print("1. Right-click executable → Open")
            print("2. Or run: ./dist/R14Booster_Detector")
        elif system == "Windows":
            print("\n🪟 Windows Instructions:")
            print("1. Double-click executable")
            print("2. Or run: dist\\R14Booster_Detector.exe")
        else:
            print("\n🐧 Linux Instructions:")
            print("1. Make executable: chmod +x dist/R14Booster_Detector")
            print("2. Run: ./dist/R14Booster_Detector")

if __name__ == "__main__":
    main() 