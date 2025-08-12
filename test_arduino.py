#!/usr/bin/env python3
"""
Arduino Controller Test Script
Sends commands to Arduino with delays for WoW focus time
"""

import serial
import time
import sys

class ArduinoTester:
    def __init__(self, port='/dev/ttyUSB0', baudrate=9600):
        """Initialize Arduino connection"""
        try:
            self.serial = serial.Serial(port, baudrate, timeout=1)
            time.sleep(2)  # Wait for Arduino to reset
            print(f"Connected to Arduino on {port}")
        except serial.SerialException as e:
            print(f"Error connecting to Arduino: {e}")
            print("Available ports:")
            self.list_ports()
            sys.exit(1)
    
    def list_ports(self):
        """List available serial ports"""
        import serial.tools.list_ports
        ports = serial.tools.list_ports.comports()
        for port in ports:
            print(f"  {port.device}: {port.description}")
    
    def send_command(self, command, focus_delay=3):
        """Send command with focus delay"""
        print(f"\n--- Testing: {command} ---")
        print(f"Sending command in {focus_delay} seconds...")
        print("Switch to WoW NOW!")
        
        # Countdown
        for i in range(focus_delay, 0, -1):
            print(f"  {i}...")
            time.sleep(1)
        
        # Send command
        print(f"Sending: {command}")
        self.serial.write(f"{command}\n".encode())
        
        # Read response
        time.sleep(0.5)
        while self.serial.in_waiting:
            response = self.serial.readline().decode().strip()
            if response:
                print(f"Arduino: {response}")
        
        print("Command completed!")
    
    def test_basic_commands(self):
        """Test basic functionality"""
        print("\n=== BASIC FUNCTIONALITY TESTS ===")
        
        # Test connection
        self.send_command("TEST", focus_delay=2)
        
        # Test movement
        self.send_command("MOVE:W", focus_delay=3)
        self.send_command("MOVE:A", focus_delay=3)
        self.send_command("MOVE:S", focus_delay=3)
        self.send_command("MOVE:D", focus_delay=3)
        
        # Test key presses
        self.send_command("ENTER", focus_delay=3)
        self.send_command("ESCAPE", focus_delay=3)
        self.send_command("SPACE", focus_delay=3)
    
    def test_movement_system(self):
        """Test movement hold/release system"""
        print("\n=== MOVEMENT SYSTEM TESTS ===")
        
        # Test hold and release
        self.send_command("HOLD:W", focus_delay=3)
        time.sleep(2)  # Hold for 2 seconds
        self.send_command("RELEASE:W", focus_delay=1)
        
        self.send_command("HOLD:A", focus_delay=3)
        time.sleep(2)  # Hold for 2 seconds
        self.send_command("RELEASE:A", focus_delay=1)
    
    def test_chat_commands(self):
        """Test chat and WoW-specific commands"""
        print("\n=== CHAT COMMAND TESTS ===")
        
        # Test chat
        self.send_command("CHAT:Hello World!", focus_delay=3)
        
        # Test WoW commands
        self.send_command("TRINKET", focus_delay=3)
        self.send_command("STEALTH", focus_delay=3)
    
    def test_mouse_commands(self):
        """Test mouse functionality"""
        print("\n=== MOUSE COMMAND TESTS ===")
        
        # Test mouse clicks at different positions
        self.send_command("MOUSE_CLICK:100,100", focus_delay=3)
        self.send_command("MOUSE_CLICK:200,200", focus_delay=3)
        self.send_command("MOUSE_CLICK:300,300", focus_delay=3)
    
    def interactive_mode(self):
        """Interactive command mode"""
        print("\n=== INTERACTIVE MODE ===")
        print("Type commands manually. Type 'quit' to exit.")
        print("Commands will have 3-second focus delay.")
        
        while True:
            try:
                command = input("\nEnter command: ").strip()
                if command.lower() == 'quit':
                    break
                if command:
                    self.send_command(command, focus_delay=3)
            except KeyboardInterrupt:
                break
            except Exception as e:
                print(f"Error: {e}")
    
    def close(self):
        """Close serial connection"""
        if hasattr(self, 'serial'):
            self.serial.close()
            print("\nArduino connection closed")

def main():
    """Main test function"""
    print("Arduino Controller Test Script")
    print("=" * 40)
    
    # Try to detect port automatically
    import serial.tools.list_ports
    ports = serial.tools.list_ports.comports()
    
    if not ports:
        print("No serial ports found!")
        return
    
    # Use first available port
    port = ports[0].device
    print(f"Auto-detected port: {port}")
    
    # Create tester
    tester = ArduinoTester(port=port)
    
    try:
        while True:
            print("\nChoose test mode:")
            print("1. Basic functionality tests")
            print("2. Movement system tests")
            print("3. Chat command tests")
            print("4. Mouse command tests")
            print("5. Interactive mode")
            print("6. Exit")
            
            choice = input("\nEnter choice (1-6): ").strip()
            
            if choice == '1':
                tester.test_basic_commands()
            elif choice == '2':
                tester.test_movement_system()
            elif choice == '3':
                tester.test_chat_commands()
            elif choice == '4':
                tester.test_mouse_commands()
            elif choice == '5':
                tester.interactive_mode()
            elif choice == '6':
                break
            else:
                print("Invalid choice. Please enter 1-6.")
                
    except KeyboardInterrupt:
        print("\nTest interrupted by user")
    finally:
        tester.close()

if __name__ == "__main__":
    main()
