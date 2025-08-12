#!/usr/bin/env python3
"""
Security check script for R14 Booster
Verifies that sensitive data is properly protected
"""

import os
import re
import glob

def check_env_file():
    """Check if .env file exists and contains sensitive data"""
    print("🔍 Checking .env file...")
    
    # Check if API key is set in environment
    api_key = os.environ.get("OPENAI_API_KEY")
    if api_key and api_key != "your_openai_api_key_here":
        print("✅ API key set in environment variables (most secure)")
        return True
    
    # Check .env file if it exists
    if not os.path.exists(".env"):
        print("⚠️ No .env file found and no API key in environment")
        print("💡 Set OPENAI_API_KEY environment variable or create .env file")
        return False
    
    with open(".env", "r") as f:
        content = f.read()
    
    # Check for placeholder values
    if "your_openai_api_key_here" in content:
        print("⚠️ .env file contains placeholder values")
        print("💡 Please replace with actual API key")
        return False
    
    # Check for actual API key patterns
    api_key_patterns = [
        r"sk-[a-zA-Z0-9]{20,}",
        r"sk-proj-[a-zA-Z0-9]{20,}"
    ]
    
    for pattern in api_key_patterns:
        if re.search(pattern, content):
            print("✅ .env file contains API key")
            return True
    
    print("❌ .env file exists but no valid API key found")
    return False

def check_git_status():
    """Check if sensitive files are tracked by git"""
    print("\n🔍 Checking git status...")
    
    sensitive_files = [
        ".env",
        "*.env",
        "__pycache__/",
        "*.pyc",
        "images/debug_*.png",
        "screenshots/"
    ]
    
    try:
        import subprocess
        result = subprocess.run(["git", "status", "--porcelain"], 
                              capture_output=True, text=True)
        
        if result.returncode != 0:
            print("⚠️ Not a git repository or git not available")
            return True
        
        tracked_files = result.stdout.strip().split('\n') if result.stdout else []
        
        sensitive_tracked = []
        for file in tracked_files:
            if file.strip():
                status, filename = file.split(' ', 1)
                for pattern in sensitive_files:
                    if glob.fnmatch.fnmatch(filename, pattern):
                        sensitive_tracked.append(filename)
        
        if sensitive_tracked:
            print(f"❌ Sensitive files tracked by git: {sensitive_tracked}")
            print("💡 Add these files to .gitignore and remove from tracking")
            return False
        else:
            print("✅ No sensitive files tracked by git")
            return True
            
    except Exception as e:
        print(f"⚠️ Could not check git status: {e}")
        return True

def check_cache_files():
    """Check for cache files that might contain sensitive data"""
    print("\n🔍 Checking cache files...")
    
    cache_files = [
        "*.cache",
        "cache/",
        ".cache/"
    ]
    
    found_cache = []
    for pattern in cache_files:
        found_cache.extend(glob.glob(pattern))
    
    if found_cache:
        print(f"⚠️ Cache files found: {found_cache}")
        print("💡 These should be in .gitignore")
    else:
        print("✅ No cache files found")
    
    return True

def check_debug_screenshots():
    """Check for debug screenshots"""
    print("\n🔍 Checking debug screenshots...")
    
    debug_files = glob.glob("images/debug_*.png")
    
    if debug_files:
        print(f"⚠️ {len(debug_files)} debug screenshots found")
        print("💡 These contain game screenshots and should not be shared")
        print("   Use: python view_debug_screenshots.py clean")
    else:
        print("✅ No debug screenshots found")
    
    return True

def check_api_key_exposure():
    """Check if API key is exposed in code"""
    print("\n🔍 Checking for API key exposure in code...")
    
    python_files = glob.glob("*.py")
    
    exposed_files = []
    for file in python_files:
        try:
            with open(file, 'r') as f:
                content = f.read()
                
            # Check for hardcoded API keys
            api_key_patterns = [
                r"sk-[a-zA-Z0-9]{20,}",
                r"sk-proj-[a-zA-Z0-9]{20,}"
            ]
            
            for pattern in api_key_patterns:
                if re.search(pattern, content):
                    exposed_files.append(file)
                    break
                    
        except Exception as e:
            print(f"⚠️ Could not read {file}: {e}")
    
    if exposed_files:
        print(f"❌ API key found in code files: {exposed_files}")
        print("💡 Remove API keys from code and use environment variables")
        return False
    else:
        print("✅ No API keys found in code files")
        return True

def main():
    """Main security check function"""
    print("🔒 R14 Booster Security Check")
    print("=" * 35)
    
    checks = [
        check_env_file,
        check_git_status,
        check_cache_files,
        check_debug_screenshots,
        check_api_key_exposure
    ]
    
    all_passed = True
    for check in checks:
        if not check():
            all_passed = False
    
    print("\n" + "=" * 35)
    if all_passed:
        print("✅ Security check passed!")
        print("💡 Your API key and sensitive data are properly protected")
    else:
        print("❌ Security issues found!")
        print("💡 Please address the issues above before proceeding")
    
    return all_passed

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1) 