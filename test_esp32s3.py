#!/usr/bin/env python3
"""
ESP32-S3 Test Script
Tests basic communication with Arduino Nano ESP32 (ESP32-S3)
"""

import serial
import time
import sys

def test_esp32s3_connection():
    """Test connection to ESP32-S3"""
    
    try:
        # Connect to ESP32-S3
        ser = serial.Serial('/dev/cu.usbmodem48CA432E0D842', 9600, timeout=3)
        print("✅ Connected to ESP32-S3")
        print("Port: /dev/cu.usbmodem48CA432E0D842")
        print("Baud: 9600")
        return ser
    except Exception as e:
        print(f"❌ Could not connect to ESP32-S3: {e}")
        return None

def wait_for_esp32s3_ready(ser):
    """Wait for ESP32-S3 to be ready"""
    print("Waiting for ESP32-S3 to initialize...")
    
    # Wait for initial messages
    time.sleep(3)
    
    # Look for ready message
    ready = False
    start_time = time.time()
    
    while time.time() - start_time < 10:  # Wait up to 10 seconds
        if ser.in_waiting > 0:
            try:
                line = ser.readline().decode('utf-8').strip()
                if line:
                    print(f"ESP32-S3: {line}")
                    if "ESP32-S3 is working! Ready for commands." in line:
                        ready = True
                        break
            except UnicodeDecodeError:
                pass
        time.sleep(0.1)
    
    if ready:
        print("✅ ESP32-S3 is ready!")
        return True
    else:
        print("❌ ESP32-S3 not responding")
        return False

def test_basic_communication(ser):
    """Test basic serial communication"""
    print("\n=== Testing Basic Communication ===")
    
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

def test_info_command(ser):
    """Test INFO command"""
    print("\n=== Testing INFO Command ===")
    
    print("Sending INFO command...")
    ser.write(b"INFO\n")
    
    # Wait for response
    time.sleep(2)
    
    # Read all available lines
    responses = []
    while ser.in_waiting > 0:
        try:
            line = ser.readline().decode('utf-8').strip()
            if line:
                responses.append(line)
                print(f"Info: {line}")
        except UnicodeDecodeError:
            pass
    
    if responses:
        print("✅ INFO command working!")
        return True
    else:
        print("❌ No response from INFO command")
        return False

def test_echo_command(ser):
    """Test ECHO command"""
    print("\n=== Testing ECHO Command ===")
    
    print("Sending ECHO command...")
    ser.write(b"ECHO\n")
    
    # Wait for response
    time.sleep(1)
    
    # Read response
    if ser.in_waiting > 0:
        response = ser.readline().decode('utf-8').strip()
        print(f"Response: {response}")
        if "OK" in response:
            print("✅ ECHO command working!")
            return True
        else:
            print("❌ Unexpected ECHO response")
            return False
    else:
        print("❌ No response from ECHO command")
        return False

def main():
    print("=== ESP32-S3 Basic Test ===")
    print("Board: Arduino Nano ESP32")
    print("Processor: ESP32-S3")
    print("Make sure the esp32s3_simple_test.ino sketch is uploaded!")
    print()
    
    # Test connection
    ser = test_esp32s3_connection()
    if not ser:
        print("\n❌ Could not establish connection to ESP32-S3")
        print("Please check:")
        print("1. ESP32-S3 is connected via USB")
        print("2. esp32s3_simple_test.ino sketch is uploaded")
        print("3. No other program is using the serial port")
        return
    
    try:
        # Wait for ESP32-S3 to be ready
        if not wait_for_esp32s3_ready(ser):
            print("❌ ESP32-S3 not responding properly")
            return
        
        # Test basic communication
        basic_ok = test_basic_communication(ser)
        
        if basic_ok:
            # Test info command
            info_ok = test_info_command(ser)
            
            # Test echo command
            echo_ok = test_echo_command(ser)
            
            print("\n=== Test Results ===")
            print(f"Basic Communication: {'✅ PASS' if basic_ok else '❌ FAIL'}")
            print(f"INFO Command: {'✅ PASS' if info_ok else '❌ FAIL'}")
            print(f"ECHO Command: {'✅ PASS' if echo_ok else '❌ FAIL'}")
            
            if all([basic_ok, info_ok, echo_ok]):
                print("\n🎉 All tests passed! Your ESP32-S3 is working correctly.")
                print("Next steps:")
                print("1. Try the full controller: arduino_controller.ino")
                print("2. Test keyboard/mouse functionality")
                print("3. Integrate with your R14 Booster project")
            else:
                print("\n⚠️ Some tests failed. Check the Arduino serial monitor for errors.")
        else:
            print("\n❌ Basic communication failed. Check ESP32-S3 setup.")
            
    except Exception as e:
        print(f"\n❌ Error during testing: {e}")
    finally:
        ser.close()
        print("\nConnection closed.")

if __name__ == "__main__":
    main()
