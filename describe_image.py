import subprocess
import base64
import os
import tempfile
import json
import hashlib
from openai import OpenAI
import serial
import time

# Add caching imports
import pickle
from datetime import datetime, timedelta

# Add configuration at the top
SAVE_SCREENSHOTS = False  # Set to True to keep screenshots
SCREENSHOT_DIR = "screenshots"  # Directory to save screenshots
DEBUG_SCREENSHOTS = True  # Always save to ./images for debugging
DEBUG_DIR = "images"  # Directory for debug screenshots

# Create directories if needed
if SAVE_SCREENSHOTS and not os.path.exists(SCREENSHOT_DIR):
    os.makedirs(SCREENSHOT_DIR)

if DEBUG_SCREENSHOTS and not os.path.exists(DEBUG_DIR):
    os.makedirs(DEBUG_DIR)

def cleanup_old_debug_screenshots(max_files=50):
    """Clean up old debug screenshots to prevent folder from getting too full"""
    if not DEBUG_SCREENSHOTS or not os.path.exists(DEBUG_DIR):
        return
    
    try:
        files = [f for f in os.listdir(DEBUG_DIR) if f.startswith("debug_") and f.endswith(".png")]
        if len(files) > max_files:
            # Sort by modification time and remove oldest
            files_with_time = [(f, os.path.getmtime(os.path.join(DEBUG_DIR, f))) for f in files]
            files_with_time.sort(key=lambda x: x[1])
            
            # Remove oldest files
            files_to_remove = files_with_time[:-max_files]
            for filename, _ in files_to_remove:
                os.remove(os.path.join(DEBUG_DIR, filename))
            
            print(f"🧹 Cleaned up {len(files_to_remove)} old debug screenshots")
    except Exception as e:
        print(f"⚠️ Failed to cleanup old debug screenshots: {e}")

# TODO: Add a button map that will map Button Name -> UI Button Name, 
# Join Battle -> BattlefieldFrameJoinButton
# Enter Battle -> PVPReadyDialogEnterBattleButton
# Leave Battleground -> WorldStateScoreFrameLeaveButton

button_map = {
    "Join Battle": "BattlefieldFrameJoinButton",
    "Enter Battle": "PVPReadyDialogEnterBattleButton",
    "Leave Battleground": "WorldStateScoreFrameLeaveButton",
    "Release Body": "StaticPopup1Button1",aw
    "Cancel Queue": "BattlefieldFrameCancelButton",
    "Queue as Group": "BattlefieldFrameGroupJoinButton",
    "Confirm PvP Queue": "StaticPopup1Button1",
}

def get_button_ui_name(button_name):
    return button_map.get(button_name, button_name)

# Cache functions
def get_cache_key(base64_image):
    """Generate cache key from image data""" 
    return hashlib.md5(base64_image.encode()).hexdigest()

def load_cache():
    """Load cached responses"""
    if os.path.exists(CACHE_FILE):
        try:
            with open(CACHE_FILE, 'rb') as f:
                return pickle.load(f)
        except:
            return {}
    return {}

def save_cache(cache):
    """Save cache to file"""
    try:
        with open(CACHE_FILE, 'wb') as f:
            pickle.dump(cache, f)
    except:
        pass

def is_cache_valid(timestamp):
    """Check if cache entry is still valid"""
    return datetime.now() - timestamp < timedelta(seconds=CACHE_DURATION)

def cleanup_screenshot(screenshot_path):
    """Clean up screenshot based on configuration"""
    
    # Always save to debug directory for inspection
    if DEBUG_SCREENSHOTS:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        debug_filename = f"debug_{timestamp}.png"
        debug_path = os.path.join(DEBUG_DIR, debug_filename)
        
        try:
            import shutil
            shutil.copy2(screenshot_path, debug_path)
            print(f"🔍 Debug screenshot saved: {debug_path}")
            
            # Clean up old debug screenshots
            cleanup_old_debug_screenshots()
        except Exception as e:
            print(f"⚠️ Failed to save debug screenshot: {e}")
    
    # Save to screenshots directory if enabled
    if SAVE_SCREENSHOTS:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"screenshot_{timestamp}.png"
        save_path = os.path.join(SCREENSHOT_DIR, filename)
        
        try:
            import shutil
            shutil.copy2(screenshot_path, save_path)
            print(f"💾 Screenshot saved: {save_path}")
        except Exception as e:
            print(f"⚠️ Failed to save screenshot: {e}")
    
    # Always remove the temp file
    try:
        os.remove(screenshot_path)
    except Exception as e:
        print(f"⚠️ Failed to remove temp screenshot: {e}")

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
                return False
            
            # Filter out non-Arduino devices
            arduino_ports = []
            for port in ports:
                if self.is_arduino_port(port):
                    arduino_ports.append(port)
            
            if not arduino_ports:
                print("❌ No Arduino found.")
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
    
    def send_wow_command(self, button_ui_name):
        """Send WoW Classic command to click button via Arduino"""
        # Send Enter to open chat
        self.send_command("KEY_PRESS:enter")
        time.sleep(0.1)
        
        # Send the /click command
        click_command = f"/click {button_ui_name}"
        self.send_command(f"TYPE_TEXT:{click_command}")
        time.sleep(0.1)
        
        # Send Enter to execute
        self.send_command("KEY_PRESS:enter")
        time.sleep(0.1)
        
        print(f"🎮 Sent WoW command: /click {button_ui_name}")

def click_at_position(x, y):
    """Click at the specified coordinates using AppleScript"""
    try:
        subprocess.run(["osascript", "-e", f'tell application "System Events" to click at {{{x}, {y}}}'])
        return True
    except Exception as e:
        print(f"❌ Error clicking at ({x}, {y}): {e}")
        return False

# Create OpenAI client
client = OpenAI(api_key=os.environ["OPENAI_API_KEY"])

# Initialize Arduino controller
arduino = ArduinoController()

def take_screenshot(display=None):
    # Take screenshot and save it temporarily
    tmp_file = tempfile.NamedTemporaryFile(suffix=".png", delete=False)
    
    if display:
        # Capture specific display
        subprocess.run(["screencapture", "-x", f"-D{display}", tmp_file.name])
    else:
        # Capture main monitor only
        subprocess.run(["screencapture", "-x", "-m", tmp_file.name])
    
    return tmp_file.name

def encode_image_base64(path, compress=True):
    """Encode image to base64 with optional compression"""
    if compress:
        # Use PIL to compress image
        try:
            from PIL import Image
            import io
            
            # Open and compress image
            img = Image.open(path)
            
            # Resize if too large (max 800x600)
            if img.size[0] > 800 or img.size[1] > 600:
                img.thumbnail((800, 600), Image.Resampling.LANCZOS)
            
            # Convert to RGB if needed
            if img.mode in ('RGBA', 'LA', 'P'):
                img = img.convert('RGB')
            
            # Save compressed image to bytes
            buffer = io.BytesIO()
            img.save(buffer, format='JPEG', quality=70, optimize=True)
            buffer.seek(0)
            
            return base64.b64encode(buffer.getvalue()).decode("utf-8")
        except ImportError:
            # Fallback to original method if PIL not available
            with open(path, "rb") as f:
                return base64.b64encode(f.read()).decode("utf-8")
    else:
        # Original method
        with open(path, "rb") as f:
            return base64.b64encode(f.read()).decode("utf-8")

def describe_image(base64_image):
    # Check cache first
    cache = load_cache()
    cache_key = get_cache_key(base64_image)
    
    if cache_key in cache and is_cache_valid(cache[cache_key]['timestamp']):
        print("⚡ Using cached response")
        return cache[cache_key]['response']
    
    print("🔄 Sending to GPT...")
    response = client.chat.completions.create(
        model="gpt-4o-mini",  # Use faster model
        messages=[{
            "role": "user",
            "content": [
                {"type": "text", "text": "Find buttons: Join Battle, Enter Battle, Leave Battleground, Cancel Queue, Queue as Group, Confirm PvP Queue. Return JSON: {\"buttons\": [{\"name\": \"button_name\", \"coordinates\": {\"x\": X, \"y\": Y}}]}"},
                {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{base64_image}"}}
            ]
        }],
        max_tokens=200,  # Reduced from 500
        response_format={"type": "json_object"},
        temperature=0.1  # Low temperature for faster, consistent responses
    )
    
    response_text = response.choices[0].message.content.strip()
    
    # Cache the response
    cache[cache_key] = {
        'response': response_text,
        'timestamp': datetime.now()
    }
    save_cache(cache)
    
    return response_text

import json

def describe_image_from_file(image_path, execute_arduino=True):
    """Describe an image from a file path"""
    print(f"Encoding image: {image_path}")
    base64_img = encode_image_base64(image_path)

    print("Sending to GPT...")
    json_response = describe_image(base64_img)

    print(f"\n🖼️ Button Analysis for {os.path.basename(image_path)}:")
    try:
        data = json.loads(json_response)
        if data.get("buttons"):
            for button in data["buttons"]:
                button_name = button["name"]
                coords = button["coordinates"]
                x, y = coords["x"], coords["y"]
                
                print(f"✅ {button_name}: ({x}, {y})")
                
                # Check if this button is in our button_map
                if button_name in button_map:
                    button_ui_name = get_button_ui_name(button_name)
                    print(f"🎯 Found mapped button '{button_name}' -> '{button_ui_name}'")
                    
                    if execute_arduino:
                        print("🎮 Executing WoW command via Arduino...")
                        # Send command to Arduino to execute the button click
                        arduino.send_wow_command(button_ui_name)
                    else:
                        print(f"🎮 Would execute: /click {button_ui_name}")
                else:
                    print(f"ℹ️ Button '{button_name}' not in button_map, skipping execution")
        else:
            print("❌ No target buttons found in the image")
        print(f"Raw JSON: {json_response}")
    except json.JSONDecodeError:
        print(f"Error parsing JSON response: {json_response}")

def main(execute_arduino=True):
    import sys
    
    if len(sys.argv) > 1:
        # Check if it's a display parameter first
        if sys.argv[1].startswith("--display="):
            try:
                display = int(sys.argv[1].split("=")[1])
                print(f"Taking screenshot of display {display}...")
            except ValueError:
                print("Invalid display number. Using main monitor.")
                display = None
            
            screenshot_path = take_screenshot(display)

            print("Encoding image...")
            base64_img = encode_image_base64(screenshot_path)

            print("Sending to GPT...")
            json_response = describe_image(base64_img)

            print("\n🖼️ Button Analysis for Screenshot:")
            try:
                data = json.loads(json_response)
                if data.get("buttons"):
                    for button in data["buttons"]:
                        button_name = button["name"]
                        coords = button["coordinates"]
                        x, y = coords["x"], coords["y"]
                        
                        print(f"✅ {button_name}: ({x}, {y})")
                        
                        # Check if this button is in our button_map
                        if button_name in button_map:
                            button_ui_name = get_button_ui_name(button_name)
                            print(f"🎯 Found mapped button '{button_name}' -> '{button_ui_name}'")
                            
                            if execute_arduino:
                                print("🎮 Executing WoW command via Arduino...")
                                # Send command to Arduino to execute the button click
                                arduino.send_wow_command(button_ui_name)
                            else:
                                print(f"🎮 Would execute: /click {button_ui_name}")
                        else:
                            print(f"ℹ️ Button '{button_name}' not in button_map, skipping execution")
                else:
                    print("❌ No target buttons found in the screenshot")
                print(f"Raw JSON: {json_response}")
            except json.JSONDecodeError:
                print(f"Error parsing JSON response: {json_response}")

            cleanup_screenshot(screenshot_path)
        else:
            # If image path provided as argument
            image_path = sys.argv[1]
            if not os.path.exists(image_path):
                print(f"Error: Image file '{image_path}' not found.")
                return
            describe_image_from_file(image_path, execute_arduino)
    else:
        # Default: take screenshot of main monitor
        print("Taking screenshot of main monitor...")
        screenshot_path = take_screenshot()

        print("Encoding image...")
        base64_img = encode_image_base64(screenshot_path)

        print("Sending to GPT...")
        json_response = describe_image(base64_img)

        print("\n🖼️ Button Analysis for Screenshot:")
        try:
            data = json.loads(json_response)
            if data.get("buttons"):
                for button in data["buttons"]:
                    button_name = button["name"]
                    coords = button["coordinates"]
                    x, y = coords["x"], coords["y"]
                    
                    print(f"✅ {button_name}: ({x}, {y})")
                    
                    # Check if this button is in our button_map
                    if button_name in button_map:
                        button_ui_name = get_button_ui_name(button_name)
                        print(f"🎯 Found mapped button '{button_name}' -> '{button_ui_name}'")
                        
                        if execute_arduino:
                            print("🎮 Executing WoW command via Arduino...")
                            # Send command to Arduino to execute the button click
                            arduino.send_wow_command(button_ui_name)
                        else:
                            print(f"🎮 Would execute: /click {button_ui_name}")
                    else:
                        print(f"ℹ️ Button '{button_name}' not in button_map, skipping execution")
            else:
                print("❌ No target buttons found in the screenshot")
            print(f"Raw JSON: {json_response}")
        except json.JSONDecodeError:
            print(f"Error parsing JSON response: {json_response}")

        cleanup_screenshot(screenshot_path)

def monitor_display_2(execute_arduino=True):
    """Continuously monitor display 2 for buttons every 20 seconds"""
    import time
    
    print("🔄 Display 2 Monitor")
    print("=" * 40)
    print("Monitoring display 2 every 20 seconds...")
    print("Press Ctrl+C to stop")
    print()
    
    try:
        while True:
            print(f"📸 Taking screenshot at {time.strftime('%H:%M:%S')}...")
            
            # Take screenshot of display 2
            screenshot_path = take_screenshot(display=2)
            
            print("Encoding image...")
            base64_img = encode_image_base64(screenshot_path)
            
            print("Sending to GPT...")
            json_response = describe_image(base64_img)
            
            print(f"\n🖼️ Button Analysis for Display 2 ({time.strftime('%H:%M:%S')}):")
            try:
                data = json.loads(json_response)
                if data.get("buttons"):
                    for button in data["buttons"]:
                        button_name = button["name"]
                        coords = button["coordinates"]
                        x, y = coords["x"], coords["y"]
                        
                        print(f"✅ {button_name}: ({x}, {y})")
                        
                        # Check if this button is in our button_map
                        if button_name in button_map:
                            button_ui_name = get_button_ui_name(button_name)
                            print(f"🎯 Found mapped button '{button_name}' -> '{button_ui_name}'")
                            
                            if execute_arduino:
                                print("🎮 Executing WoW command via Arduino...")
                                # Send command to Arduino to execute the button click
                                arduino.send_wow_command(button_ui_name)
                            else:
                                print(f"🎮 Would execute: /click {button_ui_name}")
                        else:
                            print(f"ℹ️ Button '{button_name}' not in button_map, skipping execution")
                else:
                    print("❌ No target buttons found")
                print(f"Raw JSON: {json_response}")
            except json.JSONDecodeError:
                print(f"Error parsing JSON response: {json_response}")
            
            # Clean up screenshot
            cleanup_screenshot(screenshot_path)
            
            print("\n" + "="*50)
            print("⏰ Waiting 20 seconds...")
            time.sleep(20)
            print()
            
    except KeyboardInterrupt:
        print("\n🛑 Monitoring stopped by user")

if __name__ == "__main__":
    import sys
    
    # Check for --no-arduino flag to disable Arduino execution
    execute_arduino = True
    if "--no-arduino" in sys.argv:
        execute_arduino = False
        sys.argv.remove("--no-arduino")
        print("⚠️ Arduino execution disabled (--no-arduino flag)")
    
    # Check for --save-screenshots flag to keep screenshots
    if "--save-screenshots" in sys.argv:
        global SAVE_SCREENSHOTS
        SAVE_SCREENSHOTS = True
        sys.argv.remove("--save-screenshots")
        print("💾 Screenshot saving enabled")
    
    # Check for --no-debug flag to disable debug screenshots
    if "--no-debug" in sys.argv:
        global DEBUG_SCREENSHOTS
        DEBUG_SCREENSHOTS = False
        sys.argv.remove("--no-debug")
        print("🔍 Debug screenshots disabled")
    
    if len(sys.argv) > 1 and sys.argv[1] == "--monitor":
        monitor_display_2(execute_arduino)
    else:
        main(execute_arduino)
