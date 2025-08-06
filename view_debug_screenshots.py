#!/usr/bin/env python3
"""
View debug screenshots that are being sent to GPT
"""

import os
import glob
from datetime import datetime

def list_debug_screenshots():
    """List all debug screenshots in the images folder"""
    debug_files = glob.glob("images/debug_*.png")
    
    if not debug_files:
        print("🔍 No debug screenshots found in images/ folder")
        return
    
    print(f"🔍 Found {len(debug_files)} debug screenshots:")
    print("=" * 50)
    
    # Sort by modification time (newest first)
    debug_files.sort(key=lambda x: os.path.getmtime(x), reverse=True)
    
    for i, file_path in enumerate(debug_files[:10], 1):  # Show last 10
        filename = os.path.basename(file_path)
        mod_time = datetime.fromtimestamp(os.path.getmtime(file_path))
        file_size = os.path.getsize(file_path) / 1024  # KB
        
        print(f"{i:2d}. {filename}")
        print(f"    📅 {mod_time.strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"    📏 {file_size:.1f} KB")
        print()
    
    if len(debug_files) > 10:
        print(f"... and {len(debug_files) - 10} more files")
    
    return debug_files

def open_latest_screenshot():
    """Open the most recent debug screenshot"""
    debug_files = glob.glob("images/debug_*.png")
    
    if not debug_files:
        print("🔍 No debug screenshots found")
        return
    
    # Get the most recent file
    latest_file = max(debug_files, key=os.path.getmtime)
    
    print(f"🔍 Opening latest screenshot: {os.path.basename(latest_file)}")
    
    # Open with default image viewer
    import subprocess
    import platform
    
    system = platform.system()
    try:
        if system == "Darwin":  # macOS
            subprocess.run(["open", latest_file])
        elif system == "Windows":
            subprocess.run(["start", latest_file], shell=True)
        else:  # Linux
            subprocess.run(["xdg-open", latest_file])
        print("✅ Screenshot opened in default viewer")
    except Exception as e:
        print(f"❌ Failed to open screenshot: {e}")
        print(f"📁 File location: {os.path.abspath(latest_file)}")

def cleanup_debug_screenshots():
    """Clean up all debug screenshots"""
    debug_files = glob.glob("images/debug_*.png")
    
    if not debug_files:
        print("🔍 No debug screenshots to clean up")
        return
    
    print(f"🧹 Cleaning up {len(debug_files)} debug screenshots...")
    
    for file_path in debug_files:
        try:
            os.remove(file_path)
            print(f"✅ Removed: {os.path.basename(file_path)}")
        except Exception as e:
            print(f"❌ Failed to remove {file_path}: {e}")
    
    print("✅ Cleanup complete")

def main():
    """Main function"""
    import sys
    
    if len(sys.argv) > 1:
        command = sys.argv[1].lower()
        
        if command == "list" or command == "ls":
            list_debug_screenshots()
        elif command == "open" or command == "latest":
            open_latest_screenshot()
        elif command == "clean" or command == "cleanup":
            cleanup_debug_screenshots()
        elif command == "help":
            print("🔍 Debug Screenshot Viewer")
            print("=" * 30)
            print("python view_debug_screenshots.py list    - List all debug screenshots")
            print("python view_debug_screenshots.py open    - Open latest screenshot")
            print("python view_debug_screenshots.py clean   - Clean up all debug screenshots")
            print("python view_debug_screenshots.py help    - Show this help")
        else:
            print(f"❌ Unknown command: {command}")
            print("💡 Use 'help' to see available commands")
    else:
        # Default: list screenshots
        list_debug_screenshots()
        print("\n💡 Use 'python view_debug_screenshots.py help' for more options")

if __name__ == "__main__":
    main() 