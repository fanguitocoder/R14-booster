#!/usr/bin/env python3
"""
Simple ESP32 USB HID Test Script
Tests basic keyboard functionality
"""

import serial
import time
import sys

class SimpleHIDTester:
    def __init__(self, port=None):
        self.port = port or self.auto_detect_port()
        self.serial = None
        
    def auto_detect_port(self):
        """Auto-detect Arduino port"""
        import glob
        import os
        
        # Common port patterns
        patterns = [
            '/dev/cu.usbserial*',      # macOS
            '/dev/cu.usbmodem*',       # macOS
            '/dev/cu.debug-console*',  # macOS debug
            '/dev/ttyUSB*',            # Linux
            '/dev/ttyACM*',            # Linux
            'COM*'                     # Windows
        ]
        
        for pattern in patterns:
            ports = glob.glob(pattern)
            if ports:
                return sorted(ports)[0]  # Return first found port
        
        return None
    
    def connect(self):
        """Connect to Arduino"""
        try:
            self.serial = serial.Serial(
                port=self.port,
                baudrate=9600,
                timeout=1
            )
            print(f"Connected to Arduino on {self.port}")
            return True
        except Exception as e:
            print(f"Failed to connect: {e}")
            return False
    
    def disconnect(self):
        """Disconnect from Arduino"""
        if self.serial:
            self.serial.close()
            print("Disconnected from Arduino")
    
    def send_command(self, command, delay=1):
        """Send command with optional delay"""
        if not self.serial:
            print("Not connected!")
            return False
            
        print(f"Sending: {command}")
        self.serial.write(f"{command}\n".encode())
        time.sleep(delay)
        
        # Read response
        response = ""
        while self.serial.in_waiting:
            line = self.serial.readline().decode().strip()
            if line:
                response += line + "\n"
                print(f"  {line}")
        
        return True
    
    def test_basic_functionality(self):
        """Test basic functionality"""
        print("\n=== BASIC FUNCTIONALITY TESTS ===")
        
        # Test connection
        self.send_command("TEST")
        time.sleep(1)
        
        # Show status
        self.send_command("STATUS")
        time.sleep(1)
        
        # Test key press
        print("\n--- Testing Key Press ---")
        self.send_command("KEY:W")
        time.sleep(2)  # Hold for 2 seconds
        
        # Release key
        self.send_command("RELEASE")
        time.sleep(1)
        
        print("\nBasic tests completed!")
    
    def test_keyboard(self):
        """Test keyboard functionality"""
        print("\n=== KEYBOARD TESTS ===")
        
        keys = ['W', 'A', 'S', 'D', ' ']  # Test common keys
        
        for key in keys:
            print(f"\n--- Testing Key: {key} ---")
            self.send_command(f"KEY:{key}")
            time.sleep(1)
            self.send_command("RELEASE")
            time.sleep(1)
        
        print("\nKeyboard tests completed!")
    
    def interactive_mode(self):
        """Interactive mode for manual testing"""
        print("\n=== INTERACTIVE MODE ===")
        print("Type commands directly (or 'quit' to exit):")
        print("Available commands: TEST, STATUS, KEY:X, RELEASE")
        
        while True:
            try:
                command = input("> ").strip()
                if command.lower() in ['quit', 'exit', 'q']:
                    break
                
                if command:
                    self.send_command(command)
                    
            except KeyboardInterrupt:
                break
            except EOFError:
                break
        
        print("Exiting interactive mode")

def main():
    print("Simple ESP32 USB HID Test Script")
    print("=" * 40)
    
    # Auto-detect port
    tester = SimpleHIDTester()
    
    if not tester.port:
        print("No Arduino port found!")
        print("Please specify port manually or check USB connection")
        sys.exit(1)
    
    print(f"Auto-detected port: {tester.port}")
    
    # Connect
    if not tester.connect():
        print("Failed to connect!")
        sys.exit(1)
    
    try:
        # Wait for Arduino to initialize
        print("Waiting for Arduino to initialize...")
        time.sleep(5)
        
        # Clear any initial output
        while tester.serial.in_waiting:
            line = tester.serial.readline().decode().strip()
            if line:
                print(f"  {line}")
        
        print("\nChoose test mode:")
        print("1. Basic functionality tests")
        print("2. Keyboard tests")
        print("3. Interactive mode")
        print("4. Exit")
        
        while True:
            try:
                choice = input("\nEnter choice (1-4): ").strip()
                
                if choice == '1':
                    tester.test_basic_functionality()
                elif choice == '2':
                    tester.test_keyboard()
                elif choice == '3':
                    tester.interactive_mode()
                elif choice == '4':
                    break
                else:
                    print("Invalid choice. Please enter 1-4.")
                    
            except KeyboardInterrupt:
                break
            except EOFError:
                break
    
    finally:
        tester.disconnect()

if __name__ == "__main__":
    main()
