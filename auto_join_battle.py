import subprocess
import tempfile
import os
import json
import time
import base64
from openai import OpenAI

# Create OpenAI client
client = OpenAI(api_key=os.environ["OPENAI_API_KEY"])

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

def detect_join_battle_button(base64_image):
    """Detect Join Battle button using GPT-4 Vision"""
    try:
        response = client.chat.completions.create(
            model="gpt-4o",
            messages=[{
                "role": "user",
                "content": [
                    {"type": "text", "text": "Look for a 'Join Battle' button in this screenshot. If found, return the exact coordinates where to click it. Return JSON format: {\"found\": true/false, \"coordinates\": {\"x\": X, \"y\": Y}} or {\"found\": false} if not found."},
                    {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{base64_image}"}}
                ]
            }],
            max_tokens=200,
            response_format={"type": "json_object"}
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        print(f"Error detecting button: {e}")
        return '{"found": false}'

def click_at_position(x, y):
    """Click at the specified coordinates"""
    try:
        subprocess.run(["osascript", "-e", f'tell application "System Events" to click at {{{x}, {y}}}'])
        return True
    except Exception as e:
        print(f"❌ Error clicking at ({x}, {y}): {e}")
        return False

def monitor_and_click_join_battle(display=2, interval=10):
    """Monitor for Join Battle button and click it when found"""
    print(f"🎯 Auto Join Battle Monitor - Display {display}")
    print("=" * 50)
    print(f"Monitoring display {display} every {interval} seconds...")
    print("Will automatically click 'Join Battle' when detected")
    print("Press Ctrl+C to stop")
    print()
    
    try:
        while True:
            print(f"📸 Taking screenshot at {time.strftime('%H:%M:%S')}...")
            
            # Take screenshot
            screenshot_path = take_screenshot(display)
            
            # Encode image
            base64_img = encode_image_base64(screenshot_path)
            
            # Detect Join Battle button
            print("🔍 Analyzing for 'Join Battle' button...")
            result = detect_join_battle_button(base64_img)
            
            try:
                data = json.loads(result)
                if data.get("found", False):
                    coords = data["coordinates"]
                    x, y = coords["x"], coords["y"]
                    
                    print(f"🎯 Found 'Join Battle' button at ({x}, {y})")
                    print("🖱️ Clicking button...")
                    
                    if click_at_position(x, y):
                        print("✅ Successfully clicked 'Join Battle' button!")
                    else:
                        print("❌ Failed to click button")
                        
                else:
                    print("❌ 'Join Battle' button not found")
                    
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
    
    if len(sys.argv) > 1:
        if sys.argv[1] == "--monitor":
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
            
            monitor_and_click_join_battle(display, interval)
        else:
            # Test single image
            image_path = sys.argv[1]
            if not os.path.exists(image_path):
                print(f"Error: Image file '{image_path}' not found.")
                return
            
            base64_img = encode_image_base64(image_path)
            result = detect_join_battle_button(base64_img)
            
            try:
                data = json.loads(result)
                if data.get("found", False):
                    coords = data["coordinates"]
                    print(f"🎯 Found 'Join Battle' button at ({coords['x']}, {coords['y']})")
                else:
                    print("❌ 'Join Battle' button not found")
            except json.JSONDecodeError:
                print(f"Error parsing response: {result}")
    else:
        # Default: monitor display 2
        monitor_and_click_join_battle()

if __name__ == "__main__":
    main() 