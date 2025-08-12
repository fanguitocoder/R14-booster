#!/usr/bin/env python3
"""
Test script to verify login button functionality
"""

import sys
import os
import time

# Add the current directory to Python path so we can import describe_image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from describe_image import (
    esp32s3,
    button_map,
    get_button_ui_name
)

def test_login_button():
    """Test the login button functionality"""
    print("🔐 Testing Login Button Functionality")
    print("=" * 50)
    
    # Check if Login button is in button_map
    if "Login" in button_map:
        print(f"✅ Login button found in button_map: {button_map['Login']}")
    else:
        print("❌ Login button not found in button_map")
        return
    
    # Check ESP32 connection
    print(f"🔌 ESP32 Connected: {esp32s3.connected}")
    if not esp32s3.connected:
        print("⚠️ ESP32 not connected - cannot test login functionality")
        print("💡 Connect ESP32 to test the login sequence")
        return
    
    # Test the login sequence
    print("\n🚀 Testing Login Sequence...")
    print("🔐 This will type the password and press ENTER")
    
    try:
        # Simulate login button detection
        button_name = "Login"
        print(f"🎯 Detected button: {button_name}")
        
        # Execute login sequence
        print("🔐 LOGIN BUTTON DETECTED - Executing login sequence...")
        print("⌨️ Typing password: tf3MtfQd!!")
        
        # Send password as a single text command
        print("⌨️ Sending password as text input...")
        esp32s3.send_command("TEXT:tf3MtfQd!!")
        
        print("⌨️ Password sent, now pressing ENTER...")
        time.sleep(0.5)  # Brief pause before ENTER
        
        # Press ENTER to submit
        print("  ⌨️ Pressing ENTER")
        esp32s3.send_command("ENTER")
        print("✅ Login sequence completed successfully!")
        
    except Exception as e:
        print(f"❌ Error during login sequence: {e}")
        import traceback
        traceback.print_exc()
    
    print("\n" + "=" * 50)
    print("✅ Login Button Test Completed!")

if __name__ == "__main__":
    test_login_button()
