import subprocess
import tempfile
import os
import json
import time
import base64
import serial
from openai import OpenAI

# Create OpenAI client
client = OpenAI(api_key=os.environ["OPENAI_API_KEY"])

class ArduinoController:
    def __init__(self, port="/dev/tty.usbmodem*", baudrate=9600):
        self.port = port
        self.baudrate = baudrate
        self.serial_connection = None
        self.connect_to_arduino()
    
    def connect_to_arduino(self):
        """Connect to Arduino via serial"""
        try:
            # Find Arduino port
            import glob
            ports = glob.glob(self.port)
            
            if not ports:
                print("❌ No Arduino found. Please check connection.")
                print("Available USB devices:")
                self.list_usb_devices()
                return False
            
            # Filter out non-Arduino devices
            arduino_ports = []
            for port in ports:
                if self.is_arduino_port(port):
                    arduino_ports.append(port)
            
            if not arduino_ports:
                print("❌ No Arduino found. Available devices:")
                self.list_usb_devices()
                return False
            
            port = arduino_ports[0]
            self.serial_connection = serial.Serial(port, self.baudrate, timeout=1)
            time.sleep(2)  # Wait for Arduino to reset
            print(f"✅ Connected to Arduino on {port}")
            return True
        except Exception as e:
            print(f"❌ Failed to connect to Arduino: {e}")
            return False
    
    def is_arduino_port(self, port):
        """Check if a port is likely an Arduino"""
        try:
            # Try to connect and send a test command
            test_serial = serial.Serial(port, self.baudrate, timeout=1)
            time.sleep(1)
            test_serial.write(b"TEST\n")
            response = test_serial.readline().decode().strip()
            test_serial.close()
            
            # If we get a response, it might be an Arduino
            return "Arduino" in response or "OK" in response
        except:
            return False
    
    def list_usb_devices(self):
        """List all USB devices"""
        try:
            result = subprocess.run(["system_profiler", "SPUSBDataType"], 
                                  capture_output=True, text=True)
            if result.returncode == 0:
                lines = result.stdout.split('\n')
                for line in lines:
                    if 'Product ID:' in line or 'Vendor ID:' in line or 'Serial Number:' in line:
                        print(f"  {line.strip()}")
        except:
            print("  Could not retrieve USB device list")
    
    def send_command(self, command):
        """Send command to Arduino"""
        if not self.serial_connection:
            print("❌ Not connected to Arduino")
            return False
        
        try:
            self.serial_connection.write(f"{command}\n".encode())
            response = self.serial_connection.readline().decode().strip()
            print(f"📡 Arduino response: {response}")
            return True
        except Exception as e:
            print(f"❌ Error sending command: {e}")
            return False
    
    def click_mouse(self, x, y):
        """Send mouse click command to Arduino"""
        command = f"MOUSE_CLICK:{x},{y}"
        return self.send_command(command)
    
    def press_key(self, key):
        """Send key press command to Arduino"""
        command = f"KEY_PRESS:{key}"
        return self.send_command(command)
    
    def press_key_sequence(self, keys):
        """Send sequence of key presses"""
        for key in keys:
            if self.press_key(key):
                time.sleep(0.1)  # Small delay between keys
            else:
                return False
        return True

def take_screenshot(display=None):
    """Take a screenshot and return the file path"""
    tmp_file = tempfile.NamedTemporaryFile(suffix=".png", delete=False)
    
    if display:
        subprocess.run(["screencapture", "-x", f"-D{display}", tmp_file.name])
    else:
        subprocess.run(["screencapture", "-x", "-m", tmp_file.name])
    
    return tmp_file.name

def encode_image_base64(path):
    """Encode image to base64"""
    with open(path, "rb") as f:
        return base64.b64encode(f.read()).decode("utf-8")

def detect_buttons(base64_image):
    """Detect buttons using GPT-4 Vision with comprehensive WoW Classic button mapping"""
    try:
        # Get important buttons to look for
        important_buttons = get_high_priority_buttons() + get_medium_priority_buttons()
        button_list = ", ".join([f"'{btn}'" for btn in important_buttons])
        
        response = client.chat.completions.create(
            model="gpt-4o",
            messages=[{
                "role": "user",
                "content": [
                    {"type": "text", "text": f"Analyze this screenshot and identify the following important WoW Classic Era buttons if they are visible: {button_list}. For each button found, estimate its screen coordinates (X,Y) where a mouse click would be effective. Return your response in valid JSON format with this structure: {{\"buttons\": [{{\"name\": \"button_name\", \"coordinates\": {{\"x\": X, \"y\": Y}}, \"visible\": true/false}}]}}. Only include buttons that are actually visible in the image. If no buttons are found, return {{\"buttons\": []}}."},
                    {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{base64_image}"}}
                ]
            }],
            max_tokens=500,
            response_format={"type": "json_object"}
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        print(f"Error detecting buttons: {e}")
        return '{"buttons": []}'

from wow_classic_buttons import get_button_action as wow_get_button_action, get_button_ui_name, is_important_button, get_high_priority_buttons, get_medium_priority_buttons

def get_button_action(button_name):
    """Get the appropriate action for a button using the comprehensive map"""
    action_info = wow_get_button_action(button_name)
    
    # Map the action to Arduino commands
    if action_info["type"] == "key_press":
        return {"type": "key_press", "action": action_info.get("key", "enter")}
    else:
        return {"type": "mouse_click", "action": "click"}

def monitor_and_control_with_arduino(arduino, display=2, interval=10):
    """Monitor for buttons and control via Arduino"""
    print(f"🤖 Arduino Control Monitor - Display {display}")
    print("=" * 50)
    print(f"Monitoring display {display} every {interval} seconds...")
    print("Will send commands to Arduino when buttons are detected")
    print("Press Ctrl+C to stop")
    print()
    
    try:
        while True:
            print(f"📸 Taking screenshot at {time.strftime('%H:%M:%S')}...")
            
            # Take screenshot
            screenshot_path = take_screenshot(display)
            
            # Encode image
            base64_img = encode_image_base64(screenshot_path)
            
            # Detect buttons
            print("🔍 Analyzing for buttons...")
            result = detect_buttons(base64_img)
            
            try:
                data = json.loads(result)
                if data.get("buttons"):
                    for button in data["buttons"]:
                        button_name = button["name"]
                        coords = button["coordinates"]
                        x, y = coords["x"], coords["y"]
                        
                        print(f"🎯 Found '{button_name}' at ({x}, {y})")
                        
                        # Get action for this button
                        action_info = get_button_action(button_name)
                        
                        if action_info["type"] == "mouse_click":
                            print(f"🖱️ Sending mouse click to Arduino at ({x}, {y})")
                            if arduino.click_mouse(x, y):
                                print(f"✅ Successfully sent mouse click for '{button_name}'")
                            else:
                                print(f"❌ Failed to send mouse click for '{button_name}'")
                                
                        elif action_info["type"] == "key_press":
                            key = action_info["action"]
                            print(f"⌨️ Sending key press '{key}' to Arduino")
                            if arduino.press_key(key):
                                print(f"✅ Successfully sent key press '{key}' for '{button_name}'")
                            else:
                                print(f"❌ Failed to send key press '{key}' for '{button_name}'")
                else:
                    print("❌ No buttons detected")
                    
            except json.JSONDecodeError:
                print(f"Error parsing response: {result}")
            
            # Clean up screenshot
            os.remove(screenshot_path)
            
            print("\n" + "="*50)
            print(f"⏰ Waiting {interval} seconds...")
            time.sleep(interval)
            print()
            
    except KeyboardInterrupt:
        print("\n🛑 Monitoring stopped by user")

def main():
    import sys
    
    # Initialize Arduino controller
    arduino = ArduinoController()
    
    if len(sys.argv) > 1:
        if sys.argv[1] == "--test":
            # Test Arduino connection
            print("🧪 Testing Arduino connection...")
            if arduino.send_command("TEST"):
                print("✅ Arduino connection working!")
            else:
                print("❌ Arduino connection failed!")
                
        elif sys.argv[1] == "--monitor":
            display = 2
            interval = 10
            
            if len(sys.argv) > 2:
                try:
                    display = int(sys.argv[2])
                except ValueError:
                    pass
            
            if len(sys.argv) > 3:
                try:
                    interval = int(sys.argv[3])
                except ValueError:
                    pass
            
            monitor_and_control_with_arduino(arduino, display, interval)
            
        elif sys.argv[1] == "--click":
            # Test mouse click
            if len(sys.argv) < 4:
                print("Usage: python arduino_controller.py --click <x> <y>")
                return
            
            x, y = int(sys.argv[2]), int(sys.argv[3])
            print(f"🖱️ Testing mouse click at ({x}, {y})")
            arduino.click_mouse(x, y)
            
        elif sys.argv[1] == "--key":
            # Test key press
            if len(sys.argv) < 3:
                print("Usage: python arduino_controller.py --key <key>")
                return
            
            key = sys.argv[2]
            print(f"⌨️ Testing key press: {key}")
            arduino.press_key(key)
            
        else:
            # Test single image
            image_path = sys.argv[1]
            if not os.path.exists(image_path):
                print(f"Error: Image file '{image_path}' not found.")
                return
            
            base64_img = encode_image_base64(image_path)
            result = detect_buttons(base64_img)
            
            try:
                data = json.loads(result)
                if data.get("buttons"):
                    for button in data["buttons"]:
                        print(f"🎯 Found '{button['name']}' at ({button['coordinates']['x']}, {button['coordinates']['y']})")
                else:
                    print("❌ No buttons detected")
            except json.JSONDecodeError:
                print(f"Error parsing response: {result}")
    else:
        # Default: monitor display 2
        monitor_and_control_with_arduino(arduino)

if __name__ == "__main__":
    main() 