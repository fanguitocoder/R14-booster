W#!/usr/bin/env python3
"""
Test button detection without ESP32
"""

import sys
import os
import time
import json

# Add the current directory to Python path so we can import describe_image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from describe_image import (
    take_screenshot,
    encode_image_base64,
    cleanup_screenshot,
    get_button_ui_name,
    button_map
)

def test_button_detection():
    """Test button detection without ESP32"""
    print("🔍 Button Detection Test (No ESP32)")
    print("=" * 50)
    
    print("📸 Taking screenshot...")
    screenshot_path = take_screenshot(display=2)
    
    if not screenshot_path or not os.path.exists(screenshot_path):
        print("❌ Failed to create screenshot")
        return
    
    print("🔍 Analyzing screenshot for buttons...")
    try:
        base64_img = encode_image_base64(screenshot_path)
        
        # Send to GPT for button detection
        from describe_image import describe_image
        json_response = describe_image(base64_img)
        
        print(f"\n🖼️ Button Analysis Results:")
        try:
            data = json.loads(json_response)
            if data.get("buttons"):
                for button in data["buttons"]:
                    button_name = button["name"]
                    coords = button["coordinates"]
                    x, y = coords["x"], coords["y"]
                    
                    print(f"✅ {button_name}: ({x}, {y})")
                    
                    # Check if button is in our map
                    if button_name in button_map:
                        button_ui_name = get_button_ui_name(button_name)
                        print(f"   🎯 Mapped to: {button_ui_name}")
                        print(f"   🚀 Would execute: /click {button_ui_name}")
                    else:
                        print(f"   ⚠️ Not in button_map")
            else:
                print("❌ No buttons detected")
            
            print(f"\n📋 Raw JSON Response:")
            print(json_response)
            
        except json.JSONDecodeError:
            print(f"❌ Error parsing JSON response: {json_response}")
        
    except Exception as e:
        print(f"❌ Error analyzing screenshot: {e}")
    
    # Clean up
    cleanup_screenshot(screenshot_path)
    
    print("\n" + "=" * 50)
    print("✅ Button Detection Test Completed!")

if __name__ == "__main__":
    test_button_detection()
