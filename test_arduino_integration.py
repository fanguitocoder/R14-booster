#!/usr/bin/env python3
"""
Test script for Arduino integration with button detection
This script demonstrates how the system detects buttons and sends WoW commands via Arduino
"""

import os
import sys
from describe_image import ArduinoController, button_map, get_button_ui_name

def test_arduino_connection():
    """Test Arduino connection"""
    print("🧪 Testing Arduino Connection")
    print("=" * 40)
    
    arduino = ArduinoController()
    
    if arduino.serial_connection:
        print("✅ Arduino connected successfully!")
        
        # Test sending a simple command
        print("📡 Testing command transmission...")
        if arduino.send_command("TEST"):
            print("✅ Command transmission working!")
        else:
            print("❌ Command transmission failed!")
    else:
        print("❌ Arduino connection failed!")
        print("💡 Make sure Arduino is connected and the correct port is available")

def test_wow_command():
    """Test sending a WoW command via Arduino"""
    print("\n🎮 Testing WoW Command Execution")
    print("=" * 40)
    
    arduino = ArduinoController()
    
    if arduino.serial_connection:
        # Test with a button from the button_map
        test_button = "Join Battle"
        if test_button in button_map:
            button_ui_name = get_button_ui_name(test_button)
            print(f"🎯 Testing with button: '{test_button}' -> '{button_ui_name}'")
            
            print("🎮 Sending WoW command via Arduino...")
            arduino.send_wow_command(button_ui_name)
            print("✅ WoW command sent!")
        else:
            print(f"❌ Test button '{test_button}' not found in button_map")
    else:
        print("❌ Arduino not connected, skipping WoW command test")

def test_button_mapping():
    """Test the button mapping functionality"""
    print("\n🗺️ Testing Button Mapping")
    print("=" * 40)
    
    print("Available buttons in button_map:")
    for button_name, ui_name in button_map.items():
        print(f"  • '{button_name}' -> '{ui_name}'")
    
    print(f"\nTotal buttons mapped: {len(button_map)}")
    
    # Test the mapping function
    test_buttons = ["Join Battle", "Enter Battle", "Leave Battleground", "Unknown Button"]
    
    print("\nTesting button name resolution:")
    for button in test_buttons:
        ui_name = get_button_ui_name(button)
        if button in button_map:
            print(f"  ✅ '{button}' -> '{ui_name}'")
        else:
            print(f"  ❌ '{button}' -> '{ui_name}' (not in map)")

def main():
    """Run all tests"""
    print("🤖 Arduino Integration Test Suite")
    print("=" * 50)
    
    # Check if --no-arduino flag is provided
    test_arduino = "--no-arduino" not in sys.argv
    
    if test_arduino:
        test_arduino_connection()
        test_wow_command()
    else:
        print("⚠️ Arduino tests skipped (--no-arduino flag)")
    
    test_button_mapping()
    
    print("\n" + "=" * 50)
    print("📋 Usage Examples:")
    print("  • python describe_image.py --no-arduino images/1.png")
    print("  • python describe_image.py --display=2")
    print("  • python describe_image.py --monitor")
    print("  • python describe_image.py --no-arduino --monitor")
    print("\n💡 Use --no-arduino flag to test detection without sending commands")

if __name__ == "__main__":
    main() 