#!/usr/bin/env python3
"""
ESP32-S3 HID Test Script
Tests keyboard and mouse functionality
"""

import serial
import time
import sys

def test_esp32s3_hid():
    """Test ESP32-S3 HID functionality"""
    
    try:
        # Connect to ESP32-S3
        ser = serial.Serial('/dev/cu.usbmodem48CA432E0D842', 9600, timeout=3)
        print("✅ Connected to ESP32-S3")
        print("Testing HID functionality...")
        print()
        
        # Wait for ESP32-S3 to be ready
        print("Waiting for ESP32-S3 HID to initialize...")
        time.sleep(3)
        
        # Clear any existing data
        ser.reset_input_buffer()
        
        # Test basic communication first
        print("=== Testing Basic Communication ===")
        ser.write(b"TEST\n")
        time.sleep(1)
        
        if ser.in_waiting > 0:
            response = ser.readline().decode('utf-8').strip()
            print(f"Response: {response}")
            if "OK" in response:
                print("✅ Basic communication working!")
            else:
                print("❌ Basic communication failed")
                return
        else:
            print("❌ No response from basic test")
            return
        
        # Test keyboard functionality
        print("\n=== Testing Keyboard ===")
        print("⚠️  WARNING: This will type 'a' key on your computer!")
        print("Make sure you're in a safe text field (like Notepad)")
        input("Press Enter to continue...")
        
        ser.write(b"KEYBOARD_TEST\n")
        time.sleep(2)
        
        if ser.in_waiting > 0:
            response = ser.readline().decode('utf-8').strip()
            print(f"Response: {response}")
            if "OK" in response:
                print("✅ Keyboard test completed!")
                print("Did you see the 'a' key typed?")
            else:
                print("❌ Keyboard test failed")
        else:
            print("❌ No response from keyboard test")
        
        # Test mouse movement
        print("\n=== Testing Mouse Movement ===")
        print("⚠️  WARNING: This will move your mouse cursor!")
        print("Make sure you're not in a critical application")
        input("Press Enter to continue...")
        
        ser.write(b"MOUSE_TEST\n")
        time.sleep(2)
        
        if ser.in_waiting > 0:
            response = ser.readline().decode('utf-8').strip()
            print(f"Response: {response}")
            if "OK" in response:
                print("✅ Mouse movement test completed!")
                print("Did you see your cursor move right then left?")
            else:
                print("❌ Mouse movement test failed")
        else:
            print("❌ No response from mouse test")
        
        # Test text typing
        print("\n=== Testing Text Typing ===")
        print("⚠️  WARNING: This will type 'Hello ESP32-S3!' on your computer!")
        print("Make sure you're in a safe text field")
        input("Press Enter to continue...")
        
        ser.write(b"TYPE_TEST\n")
        time.sleep(2)
        
        if ser.in_waiting > 0:
            response = ser.readline().decode('utf-8').strip()
            print(f"Response: {response}")
            if "OK" in response:
                print("✅ Text typing test completed!")
                print("Did you see 'Hello ESP32-S3!' typed?")
            else:
                print("❌ Text typing test failed")
        else:
            print("❌ No response from text typing test")
        
        # Test mouse click
        print("\n=== Testing Mouse Click ===")
        print("⚠️  WARNING: This will click your mouse!")
        print("Make sure you're not over anything important")
        input("Press Enter to continue...")
        
        ser.write(b"CLICK_TEST\n")
        time.sleep(2)
        
        if ser.in_waiting > 0:
            response = ser.readline().decode('utf-8').strip()
            print(f"Response: {response}")
            if "OK" in response:
                print("✅ Mouse click test completed!")
                print("Did you see/hear the mouse click?")
            else:
                print("❌ Mouse click test failed")
        else:
            print("❌ No response from mouse click test")
        
        print("\n=== HID Test Results ===")
        print("If all tests showed 'OK' responses, your ESP32-S3 HID is working!")
        print("You can now use it for your R14 Booster project.")
        
    except Exception as e:
        print(f"❌ Error during HID testing: {e}")
    finally:
        if 'ser' in locals():
            ser.close()
            print("\nConnection closed.")

if __name__ == "__main__":
    print("=== ESP32-S3 HID Functionality Test ===")
    print("This will test if your ESP32-S3 can control keyboard and mouse")
    print("Make sure the esp32s3_hid_test sketch is uploaded!")
    print()
    
    test_esp32s3_hid()
