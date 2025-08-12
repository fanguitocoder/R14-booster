#!/usr/bin/env python3
"""
Test ESP32 movement commands directly
"""

import sys
import os
import time

# Add the current directory to Python path so we can import describe_image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from describe_image import ESP32S3Controller

def test_esp32_movement():
    """Test ESP32 movement commands directly"""
    print("🎮 ESP32 Movement Test")
    print("=" * 50)
    
    # Create ESP32 controller
    esp32 = ESP32S3Controller()
    
    if not esp32.connected:
        print("❌ ESP32 not connected")
        return
    
    print("✅ ESP32 connected successfully")
    
    # Test simple movement commands
    test_commands = [
        ("w", 1.0),  # Forward for 1 second
        ("a", 0.5),  # Left for 0.5 seconds
        ("s", 1.0),  # Backward for 1 second
        ("d", 0.5),  # Right for 0.5 seconds
        ("q", 0.3),  # Strafe left for 0.3 seconds
        ("e", 0.3),  # Strafe right for 0.3 seconds
    ]
    
    print("\n🎯 Testing movement commands...")
    for key, duration in test_commands:
        print(f"\n⌨️ Testing key '{key}' for {duration}s")
        
        # Press key
        print(f"  🔌 Sending HOLD:{key.upper()}...")
        success = esp32.press_key(key)
        if success:
            print(f"  ✅ Key press successful")
            print(f"  ⏳ Holding for {duration}s...")
            time.sleep(duration)
            
            # Release key
            print(f"  🔌 Sending RELEASE:{key.upper()}...")
            release_success = esp32.release_key(key)
            if release_success:
                print(f"  ✅ Key release successful")
            else:
                print(f"  ❌ Key release failed")
        else:
            print(f"  ❌ Key press failed")
        
        # Wait between movements
        time.sleep(1.0)
    
    print("\n🎯 Testing chat command...")
    success = esp32.send_chat_command("Hello World")
    if success:
        print("✅ Chat command sent successfully")
    else:
        print("❌ Chat command failed")
    
    print("\n" + "=" * 50)
    print("✅ ESP32 Movement Test Completed!")

if __name__ == "__main__":
    test_esp32_movement()
