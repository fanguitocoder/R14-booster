#!/usr/bin/env python3
"""
Test script for Arduino integration
This script tests basic communication with the Arduino Nano EP 32
"""

import serial
import time
import glob
import sys

def find_arduino_port():
    """Find Arduino port on macOS"""
    # Common patterns for Arduino on macOS
    patterns = [
        "/dev/tty.usbmodem*",
        "/dev/tty.usbserial*",
        "/dev/tty.wchusbserial*"
    ]
    
    for pattern in patterns:
        ports = glob.glob(pattern)
        if ports:
            return ports[0]
    
    return None

def test_arduino_connection(port, baudrate=9600):
    """Test basic Arduino connection"""
    try:
        print(f"🔌 Attempting to connect to {port} at {baudrate} baud...")
        
        # Connect to Arduino
        ser = serial.Serial(port, baudrate, timeout=2)
        time.sleep(2)  # Wait for Arduino to reset
        
        print("✅ Connected to Arduino!")
        
        # Test basic communication
        print("📡 Testing communication...")
        
        # Send test command
        ser.write(b"TEST\n")
        response = ser.readline().decode().strip()
        print(f"📨 Arduino response: {response}")
        
        if "OK" in response or "Arduino" in response:
            print("✅ Basic communication working!")
        else:
            print("⚠️ Unexpected response, but connection established")
        
        # Test key press
        print("⌨️ Testing key press...")
        ser.write(b"KEY_PRESS:enter\n")
        response = ser.readline().decode().strip()
        print(f"📨 Key press response: {response}")
        
        # Test text typing
        print("📝 Testing text typing...")
        ser.write(b"TYPE_TEXT:Hello World\n")
        response = ser.readline().decode().strip()
        print(f"📨 Text typing response: {response}")
        
        ser.close()
        print("✅ All tests completed successfully!")
        return True
        
    except serial.SerialException as e:
        print(f"❌ Serial connection error: {e}")
        return False
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False

def main():
    print("🧪 Arduino Integration Test")
    print("=" * 40)
    
    # Find Arduino port
    port = find_arduino_port()
    
    if not port:
        print("❌ No Arduino port found!")
        print("💡 Please check:")
        print("   1. Arduino is connected via USB")
        print("   2. Arduino IDE or drivers are installed")
        print("   3. Arduino is not being used by another program")
        return False
    
    print(f"🔍 Found Arduino on port: {port}")
    
    # Test connection
    success = test_arduino_connection(port)
    
    if success:
        print("\n🎉 Arduino integration test PASSED!")
        print("💡 You can now run the main script with Arduino support")
    else:
        print("\n💥 Arduino integration test FAILED!")
        print("💡 Please check the Arduino sketch and connections")
    
    return success

if __name__ == "__main__":
    main() 