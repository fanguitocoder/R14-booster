#!/usr/bin/env python3
"""
Simple Arduino Test Script
Tests basic communication with Arduino Nano ESP32
"""

import serial
import time
import sys

def test_arduino_connection():
    """Test basic connection to Arduino"""
    
    # Try to find Arduino port
    arduino_port = None
    possible_ports = [
        '/dev/cu.usbmodem48CA432E0D842',  # The port we found
        '/dev/cu.usbserial*',
        '/dev/cu.usbmodem*'
    ]
    
    # Check the specific port we found
    try:
        ser = serial.Serial('/dev/cu.usbmodem48CA432E0D842', 9600, timeout=2)
        arduino_port = '/dev/cu.usbmodem48CA432E0D842'
        print(f"✅ Connected to Arduino at {arduino_port}")
    except Exception as e:
        print(f"❌ Could not connect to specific port: {e}")
        return None
    
    return ser

def test_basic_communication(ser):
    """Test basic serial communication"""
    print("\n=== Testing Basic Communication ===")
    
    # Wait a moment for Arduino to initialize
    time.sleep(2)
    
    # Clear any existing data
    ser.reset_input_buffer()
    
    # Send test command
    print("Sending TEST command...")
    ser.write(b"TEST\n")
    
    # Wait for response
    time.sleep(1)
    
    # Read response
    if ser.in_waiting > 0:
        response = ser.readline().decode('utf-8').strip()
        print(f"Response: {response}")
        if "OK" in response:
            print("✅ Basic communication working!")
            return True
        else:
            print("❌ Unexpected response")
            return False
    else:
        print("❌ No response received")
        return False

def test_keyboard_function(ser):
    """Test keyboard functionality"""
    print("\n=== Testing Keyboard Function ===")
    
    print("Sending KEYBOARD_TEST command...")
    ser.write(b"KEYBOARD_TEST\n")
    
    # Wait for response
    time.sleep(2)
    
    # Read response
    if ser.in_waiting > 0:
        response = ser.readline().decode('utf-8').strip()
        print(f"Response: {response}")
        if "OK" in response:
            print("✅ Keyboard test completed!")
            return True
        else:
            print("❌ Keyboard test failed")
            return False
    else:
        print("❌ No response from keyboard test")
        return False

def test_mouse_function(ser):
    """Test mouse functionality"""
    print("\n=== Testing Mouse Function ===")
    
    print("Sending MOUSE_TEST command...")
    ser.write(b"MOUSE_TEST\n")
    
    # Wait for response
    time.sleep(2)
    
    # Read response
    if ser.in_waiting > 0:
        response = ser.readline().decode('utf-8').strip()
        print(f"Response: {response}")
        if "OK" in response:
            print("✅ Mouse test completed!")
            return True
        else:
            print("❌ Mouse test failed")
            return False
    else:
        print("❌ No response from mouse test")
        return False

def main():
    print("=== Arduino Nano ESP32 Basic Test ===")
    print("Make sure your Arduino is connected and the test sketch is uploaded!")
    print()
    
    # Test connection
    ser = test_arduino_connection()
    if not ser:
        print("\n❌ Could not establish connection to Arduino")
        print("Please check:")
        print("1. Arduino is connected via USB")
        print("2. Test sketch (simple_arduino_test.ino) is uploaded")
        print("3. No other program is using the serial port")
        return
    
    try:
        # Test basic communication
        basic_ok = test_basic_communication(ser)
        
        if basic_ok:
            # Test keyboard
            keyboard_ok = test_keyboard_function(ser)
            
            # Test mouse
            mouse_ok = test_mouse_function(ser)
            
            print("\n=== Test Results ===")
            print(f"Basic Communication: {'✅ PASS' if basic_ok else '❌ FAIL'}")
            print(f"Keyboard Function: {'✅ PASS' if keyboard_ok else '❌ FAIL'}")
            print(f"Mouse Function: {'✅ PASS' if mouse_ok else '❌ FAIL'}")
            
            if all([basic_ok, keyboard_ok, mouse_ok]):
                print("\n🎉 All tests passed! Your Arduino is working correctly.")
                print("You can now try the full controller: arduino_controller.ino")
            else:
                print("\n⚠️ Some tests failed. Check the Arduino serial monitor for errors.")
        else:
            print("\n❌ Basic communication failed. Check Arduino setup.")
            
    except Exception as e:
        print(f"\n❌ Error during testing: {e}")
    finally:
        ser.close()
        print("\nConnection closed.")

if __name__ == "__main__":
    main()
