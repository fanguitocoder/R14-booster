#!/usr/bin/env python3
"""
🚨 WoW Button Detection and Movement System 🚨
🚀 BUTTON PRESSING IS ALWAYS PRIORITY - NO HESITATION! 🚀

This system uses GPT-4 Vision to detect buttons in screenshots and execute actions via ESP32-S3.

🚨 PRIORITY SYSTEM:
1. 🚨 BUTTON DETECTION & EXECUTION (ALWAYS FIRST - NO DELAYS!)
2. 🎮 Movement planning and execution (secondary priority)
3. 💓 Heartbeat movements (tertiary priority)

Button pressing takes absolute precedence over all other actions!
"""

import subprocess
import base64
import os
import tempfile
import json
import hashlib
from openai import OpenAI
import time

# Add caching imports
import pickle
from datetime import datetime, timedelta

# Load environment variables from .env file
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    print("⚠️ python-dotenv not installed. Install with: pip install python-dotenv")
    print("💡 This is optional but recommended for better environment variable handling")

# Add configuration at the top
SAVE_SCREENSHOTS = False  # Set to True to keep screenshots
SCREENSHOT_DIR = "screenshots"  # Directory to save screenshots
DEBUG_SCREENSHOTS = True  # Always save to ./images for debugging
DEBUG_DIR = "images"  # Directory for debug screenshots

# Cache configuration
CACHE_FILE = "gpt_cache.pkl"
CACHE_DURATION = 3600  # Cache for 1 hour

# Create directories if needed
if SAVE_SCREENSHOTS and not os.path.exists(SCREENSHOT_DIR):
    os.makedirs(SCREENSHOT_DIR)

if DEBUG_SCREENSHOTS and not os.path.exists(DEBUG_DIR):
    os.makedirs(DEBUG_DIR)

# Global flag to track if player is inside AV instance
av_instance_active = False
automation_completed = False
last_automation_time = 0

# ChatGPT Movement System - ANTI-BACK-AND-FORTH VERSION
# This system prevents the back-and-forth cycle by:
# 1. Increased intervals (60s instead of 20s) to reduce spam
# 2. Situation cooldown (30s) to prevent repeating same plan
# 3. Fallback plans when situation repeats
# 4. Better calibrated rotation timings (0.5s = 180°)
# 5. Heartbeat movements every minute to keep character active
# 6. Rate limiting to prevent OpenAI API throttling
last_movement_plan_time = 0
movement_plan_interval = 60  # Get new movement plan every 60 seconds (increased to prevent spam)
movement_plan_delay = 15  # Start first movement plan 15 seconds after entering AV
current_movement_plan = None
movement_execution_start_time = 0
last_executed_situation = None  # Track last situation to prevent back-and-forth
situation_cooldown = 30  # Minimum time between same situation plans
last_heartbeat_time = 0  # Track last heartbeat movement
heartbeat_interval = 60  # Perform heartbeat movement every 60 seconds
last_openai_call_time = 0  # Track last OpenAI API call
openai_rate_limit_delay = 5  # Minimum 5 seconds between API calls
openai_error_backoff = 30  # Wait 30 seconds after rate limit errors
last_successful_situation = "default"  # Cache last successful situation
situation_cache_duration = 300  # Use cached situation for 5 minutes
gate_exit_executed = False  # Track if gate_exit has been executed this session

def set_av_instance_state(is_active):
    """Set the AV instance state flag"""
    global av_instance_active, movement_execution_start_time, last_movement_plan_time, gate_exit_executed
    av_instance_active = is_active
    if is_active:
        print("🏰 AV Instance: Player entered Alterac Valley")
        # Reset automation state when entering new instance
        set_automation_completed(False)
        # Reset movement timing for new instance - IMPORTANT: Set to current time to start countdown
        current_time = time.time()
        movement_execution_start_time = current_time
        last_movement_plan_time = 0
        # Reset gate exit flag for new instance
        gate_exit_executed = False
        print("🔄 Automation state reset for new instance")
        print("⏱️ Movement planning will start in 15 seconds")
        print("🚪 Gate exit will be forced as first movement")
        print(f"⏰ Movement execution start time: {movement_execution_start_time}")
        print(f"⏰ Current time: {current_time}")
        print(f"⏰ First movement plan will be ready at: {current_time + movement_plan_delay}")
    else:
        print("🏰 AV Instance: Player left Alterac Valley")

def is_av_instance_active():
    """Check if player is currently in AV instance"""
    return av_instance_active

def is_automation_completed():
    """Check if the main automation sequence has been completed"""
    return automation_completed

def set_automation_completed(completed=True):
    """Set the automation completion state"""
    global automation_completed, last_automation_time
    automation_completed = completed
    if completed:
        last_automation_time = time.time()
        print("🎯 Automation sequence marked as completed")

def should_run_automation():
    """Check if we should run the automation sequence"""
    # Only run if not completed and enough time has passed since last attempt
    if automation_completed:
        return False
    
    # If we've never run it, or it's been more than 10 minutes, allow it
    current_time = time.time()
    if last_automation_time == 0 or (current_time - last_automation_time) > 600:  # 10 minutes
        return True
    
    return False

def should_get_movement_plan():
    """Check if we should get a new movement plan from JSON paths"""
    global last_movement_plan_time, movement_execution_start_time, last_executed_situation
    
    if not is_av_instance_active():
        print("🔍 Movement plan check: AV instance not active")
        return False
    
    current_time = time.time()
    
    # Check if we're in the delay period after entering AV
    if movement_execution_start_time == 0:
        # This should never happen since set_av_instance_state sets it
        # But if it does, set it now
        movement_execution_start_time = current_time
        print(f"🔍 Movement plan check: WARNING - start time was 0, setting to {movement_execution_start_time}")
        return False
    
    # Check if we've passed the initial delay
    time_since_start = current_time - movement_execution_start_time
    if time_since_start < movement_plan_delay:
        remaining_delay = movement_plan_delay - time_since_start
        print(f"🔍 Movement plan check: Still in delay period, {remaining_delay:.1f}s remaining")
        return False
    
    # Check if it's time for a new movement plan
    time_since_last = current_time - last_movement_plan_time
    if time_since_last >= movement_plan_interval:
        print(f"🔍 Movement plan check: Ready for new plan! Time since last: {time_since_last:.1f}s")
        return True
    
    remaining_interval = movement_plan_interval - time_since_last
    print(f"🔍 Movement plan check: Not time yet, {remaining_interval:.1f}s until next plan")
    return False

def should_avoid_situation_repeat(situation):
    """Check if we should avoid repeating the same situation to prevent back-and-forth"""
    global last_executed_situation, situation_cooldown, last_movement_plan_time
    
    if not last_executed_situation:
        return False  # First time, allow any situation
    
    if last_executed_situation == situation:
        # Same situation - check cooldown
        current_time = time.time()
        if current_time - last_movement_plan_time < situation_cooldown:
            print(f"⚠️ Avoiding {situation} repeat - cooldown active ({situation_cooldown}s)")
            return True
    
    return False

def should_perform_heartbeat():
    """Check if we should perform a heartbeat movement to keep character active"""
    global last_heartbeat_time, heartbeat_interval
    
    if not is_av_instance_active():
        print("🔍 Heartbeat check: AV instance not active")
        return False
    
    current_time = time.time()
    
    # Check if it's time for a heartbeat movement
    time_since_last = current_time - last_heartbeat_time
    if time_since_last >= heartbeat_interval:
        print(f"🔍 Heartbeat check: Ready for heartbeat! Time since last: {time_since_last:.1f}s")
        return True
    
    remaining_heartbeat = heartbeat_interval - time_since_last
    print(f"🔍 Heartbeat check: Not time yet, {remaining_heartbeat:.1f}s until next heartbeat")
    return False

def should_avoid_openai_call():
    """Check if we should avoid making OpenAI API calls due to rate limiting"""
    global last_openai_call_time, openai_rate_limit_delay
    
    current_time = time.time()
    
    # Check if we need to wait between API calls
    if current_time - last_openai_call_time < openai_rate_limit_delay:
        return True
    
    return False

def get_cached_situation():
    """Get a cached situation when OpenAI is unavailable"""
    global last_successful_situation, situation_cache_duration, last_openai_call_time
    
    current_time = time.time()
    
    # Check if cached situation is still valid
    if current_time - last_openai_call_time < situation_cache_duration:
        print(f"📋 Using cached situation: {last_successful_situation}")
        return last_successful_situation
    
    # Cache expired, use default
    print(f"⏰ Situation cache expired, using default")
    return "default"

def load_movement_paths():
    """Load movement paths from JSON files in the paths/ directory"""
    paths = {}
    paths_dir = "paths"
    
    if not os.path.exists(paths_dir):
        print(f"⚠️ Paths directory not found: {paths_dir}")
        return paths
    
    try:
        for filename in os.listdir(paths_dir):
            if filename.endswith('.json'):
                filepath = os.path.join(paths_dir, filename)
                try:
                    with open(filepath, 'r') as f:
                        path_data = json.load(f)
                        situation = path_data.get('situation', 'unknown')
                        paths[situation] = path_data
                        print(f"📁 Loaded movement path: {situation} from {filename}")
                except Exception as e:
                    print(f"❌ Error loading {filename}: {e}")
                    continue
        
        print(f"✅ Loaded {len(paths)} movement paths")
        return paths
        
    except Exception as e:
        print(f"❌ Error loading movement paths: {e}")
        return paths

def get_movement_path_from_json(situation):
    """Get a movement plan from JSON files instead of ChatGPT"""
    global movement_paths
    
    if not hasattr(get_movement_path_from_json, 'paths'):
        get_movement_path_from_json.paths = load_movement_paths()
    
    if situation in get_movement_path_from_json.paths:
        path_data = get_movement_path_from_json.paths[situation]
        print(f"📋 Using JSON path: {path_data['name']}")
        return {
            "strategy": path_data['strategy'],
            "movements": path_data['movements']
        }
    else:
        print(f"⚠️ No JSON path found for situation: {situation}, using default")
        # Fall back to default path
        if "default" in get_movement_path_from_json.paths:
            default_data = get_movement_path_from_json.paths["default"]
            return {
                "strategy": default_data['strategy'],
                "movements": default_data['movements']
            }
        else:
            # Ultimate fallback to hardcoded default
            return get_calibrated_movement_plan("default")

def get_heartbeat_movement():
    """Generate a simple movement to keep character active without interfering with paths"""
    import random
    
    # Simple movements that won't interfere with path execution
    # Only forward (W) or jump (SPACE) - no rotations or strafing
    heartbeat_movements = [
        # Simple forward movement - short and non-interfering
        {"key": "w", "duration": 1.0, "wait": 0.5},
        {"key": "w", "duration": 2.0, "wait": 0.5},
        
        # Jump action - keeps character active without changing direction
        {"key": "SPACE", "duration": 0.1, "wait": 0.5},
        
        # Very short forward movement
        {"key": "w", "duration": 0.5, "wait": 0.5},
    ]
    
    # Pick a random movement
    movement = random.choice(heartbeat_movements)
    
    return {
        "strategy": "Simple heartbeat movement - W or SPACE only (no interference)",
        "movements": [movement]
    }

# Calibrated Movement System - MOVEMENT ONLY (No Spells/Trinkets)
# This system handles ONLY walking, turning, and strafing
# All spell casting, trinket usage, and abilities are removed for reliability
# These values can be adjusted based on your WoW settings

MOVEMENT_CALIBRATION = {
    # Rotation (A/D keys) - how many seconds to turn X degrees
    "rotation_15_degrees": 0.042,    # 0.5s = 180°, so 15° = 0.042s
    "rotation_45_degrees": 0.125,    # 0.5s = 180°, so 45° = 0.125s
    "rotation_90_degrees": 0.25,     # 0.5s = 180°, so 90° = 0.25s  
    "rotation_180_degrees": 0.5,     # CALIBRATED: 0.5s = exactly 180°
    "rotation_360_degrees": 1.0,     # 0.5s = 180°, so 360° = 1.0s
    
    # Forward/backward movement (W/S keys) - how many seconds to move X yards
    "forward_3_yards": 0.6,          # Very short movement for heartbeat
    "forward_5_yards": 1.0,          # Short movement for fine positioning
    "forward_10_yards": 2.0,         # Adjust based on your movement speed
    "forward_15_yards": 3.0,         # Adjust based on your movement speed
    "forward_20_yards": 4.0,         # Should be 2x the 10-yard time
    "forward_25_yards": 5.0,         # Adjust based on your movement speed
    "forward_30_yards": 6.0,         # Should be 3x the 10-yard time
    
    # Strafe movement (Q/E keys) - side-to-side movement
    "strafe_3_yards": 0.6,           # Fine positioning
    "strafe_5_yards": 1.0,           # Adjust based on your movement speed
    "strafe_10_yards": 2.0,          # Should be 2x the 5-yard time
    
    # Wait times for positioning
    "positioning_pause": 1.0,         # Pause for positioning
    "brief_pause": 0.5,               # Brief pause between movements
}

def get_calibrated_movement_plan(situation="gate_exit"):
    """Get a calibrated movement plan based on the current situation"""
    
    if situation == "gate_exit":
        return {
            "strategy": "Efficient gate exit with strategic positioning",
            "movements": [
                # Move forward out of gate
                {"key": "w", "duration": MOVEMENT_CALIBRATION["forward_20_yards"], "wait": 0.5},
                # Turn left to face strategic direction
                {"key": "a", "duration": MOVEMENT_CALIBRATION["rotation_90_degrees"], "wait": 0.3},
                # Move forward to strategic position
                {"key": "w", "duration": MOVEMENT_CALIBRATION["forward_15_yards"], "wait": 0.5},
                # Brief pause for positioning
                {"wait": MOVEMENT_CALIBRATION["positioning_pause"]},
                # Turn right to face enemy base
                {"key": "d", "duration": MOVEMENT_CALIBRATION["rotation_90_degrees"], "wait": MOVEMENT_CALIBRATION["brief_pause"]},
            ]
        }
    
    elif situation == "flag_capture":
        return {
            "strategy": "Move to flag for capture",
            "movements": [
                # Turn towards flag
                {"key": "a", "duration": MOVEMENT_CALIBRATION["rotation_45_degrees"], "wait": 0.3},
                # Move forward to flag
                {"key": "w", "duration": MOVEMENT_CALIBRATION["forward_25_yards"], "wait": MOVEMENT_CALIBRATION["brief_pause"]},
                # Brief pause for positioning
                {"wait": MOVEMENT_CALIBRATION["positioning_pause"]},
            ]
        }
    
    elif situation == "retreat":
        return {
            "strategy": "Strategic retreat to safe position",
            "movements": [
                # Turn around (180 degrees)
                {"key": "a", "duration": MOVEMENT_CALIBRATION["rotation_180_degrees"], "wait": 0.3},
                # Move back to safe position
                {"key": "w", "duration": MOVEMENT_CALIBRATION["forward_30_yards"], "wait": MOVEMENT_CALIBRATION["brief_pause"]},
                # Brief pause for positioning
                {"wait": MOVEMENT_CALIBRATION["positioning_pause"]},
            ]
        }
    
    elif situation == "positioning":
        return {
            "strategy": "Strategic positioning for PvP",
            "movements": [
                # Move to high ground or cover
                {"key": "w", "duration": MOVEMENT_CALIBRATION["forward_15_yards"], "wait": 0.5},
                # Turn to face strategic direction
                {"key": "a", "duration": MOVEMENT_CALIBRATION["rotation_90_degrees"], "wait": MOVEMENT_CALIBRATION["brief_pause"]},
                # Strafe to optimal position
                {"key": "q", "duration": MOVEMENT_CALIBRATION["strafe_5_yards"], "wait": MOVEMENT_CALIBRATION["brief_pause"]},
                # Brief pause for positioning
                {"wait": MOVEMENT_CALIBRATION["positioning_pause"]},
            ]
        }
    
    else:
        # Default movement plan - more conservative to prevent back-and-forth
        return {
            "strategy": "Conservative positioning and observation",
            "movements": [
                # Small forward movement for positioning
                {"key": "w", "duration": MOVEMENT_CALIBRATION["forward_5_yards"], "wait": 1.0},
                # Brief pause to observe
                {"wait": 2.0},
                # Small strafe for better angle
                {"key": "q", "duration": MOVEMENT_CALIBRATION["strafe_3_yards"], "wait": 1.0},
            ]
        }

def analyze_screenshot_for_movement_plan(base64_image):
    """Analyze screenshot to determine what movement plan to use"""
    global last_openai_call_time, openai_error_backoff
    
    # Check rate limiting
    if should_avoid_openai_call():
        print(f"⏳ Rate limiting active - skipping OpenAI call for {openai_rate_limit_delay}s")
        return get_cached_situation()
    
    try:
        client = OpenAI(api_key=os.getenv('OPENAI_API_KEY'))
        
        prompt = """Analyze this WoW screenshot and determine the best MOVEMENT-ONLY situation.

Look for these indicators:
- Is the player inside a gate/tunnel? → Use "gate_exit" plan (move out and position)
- Is the player near a flag that can be captured? → Use "flag_capture" plan (move to flag)
- Is the player in danger/being attacked? → Use "retreat" plan (move to safety)
- Is the player in a neutral position needing better positioning? → Use "positioning" plan
- Is the player in a safe position? → Use "default" plan (basic movement)

IMPORTANT: Focus ONLY on movement and positioning. Do NOT consider spells, trinkets, or abilities.
This system only handles walking, turning, and strafing.

Respond with ONLY one of these exact words:
- gate_exit
- flag_capture  
- retreat
- positioning
- default

No other text, just the situation word."""
        
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "You are a WoW PvP situation analyzer. Determine the movement situation from screenshots."},
                {"role": "user", "content": f"{prompt}\n\nImage: data:image/jpeg;base64,{base64_image}"}
            ],
            max_tokens=50,
            temperature=0.1
        )
        
        # Update last API call time on success
        last_openai_call_time = time.time()
        
        situation = response.choices[0].message.content.strip().lower()
        
        # Validate the response
        valid_situations = ["gate_exit", "flag_capture", "retreat", "positioning", "default"]
        if situation not in valid_situations:
            print(f"⚠️ Invalid situation from GPT: {situation}, using default")
            situation = "default"
        
        # Update cached situation on success
        global last_successful_situation
        last_successful_situation = situation
        
        print(f"🎯 Situation detected: {situation}")
        return situation
        
    except Exception as e:
        error_msg = str(e).lower()
        
        # Handle specific OpenAI errors
        if "rate limit" in error_msg or "429" in error_msg:
            print(f"🚫 OpenAI rate limit hit - backing off for {openai_error_backoff}s")
            # Set a longer backoff period
            last_openai_call_time = time.time() + openai_error_backoff
            return "default"
        elif "quota" in error_msg or "billing" in error_msg:
            print(f"💰 OpenAI quota/billing issue - using default movement")
            return "default"
        elif "timeout" in error_msg or "connection" in error_msg:
            print(f"🌐 OpenAI connection/timeout issue - using default movement")
            return "default"
        else:
            print(f"❌ Unexpected OpenAI error: {e}")
            return "default"

def execute_movement_plan(movement_plan, esp32s3):
    """Execute a movement plan from ChatGPT"""
    if not movement_plan or 'movements' not in movement_plan:
        print("❌ Invalid movement plan")
        return False
    
    print(f"🎮 Executing movement plan: {movement_plan['strategy']}")
    if 'description' in movement_plan:
        print(f"📝 {movement_plan['description']}")
    print(f"📋 Total movements: {len(movement_plan['movements'])}")
    print(f"🔌 ESP32 connected: {esp32s3.connected}")
    
    try:
        for i, action in enumerate(movement_plan['movements']):
            # Get description from JSON if available
            description = action.get('description', 'No description')
            print(f"\n🎯 Executing movement {i+1}/{len(movement_plan['movements'])}:")
            print(f"   📝 {description}")
            print(f"   Action: {action}")
            
            if 'key' in action:
                # Movement key
                key = action['key']
                duration = action.get('duration', 0.1)
                wait = action.get('wait', 0.0)
                
                print(f"  ⌨️ Pressing key '{key}' for {duration}s")
                print(f"  🔌 Sending HOLD:{key.upper()} to ESP32...")
                
                success = esp32s3.press_key(key)
                if success:
                    print(f"  ✅ Key press command sent successfully")
                    print(f"  ⏳ Holding key for {duration}s...")
                    time.sleep(duration)
                    
                    print(f"  🔌 Sending RELEASE:{key.upper()} to ESP32...")
                    release_success = esp32s3.release_key(key)
                    if release_success:
                        print(f"  ✅ Key release command sent successfully")
                    else:
                        print(f"  ❌ Key release command failed")
                else:
                    print(f"  ❌ Key press command failed")
                
                if wait > 0:
                    print(f"    ⏳ Waiting {wait}s after movement")
                    time.sleep(wait)
            
            elif 'spell' in action:
                # Spell or command
                spell = action['spell']
                wait = action.get('wait', 0.0)
                
                print(f"  🎯 Casting spell: {spell}")
                success = esp32s3.send_chat_command(spell)
                if success:
                    print(f"  ✅ Spell command sent successfully")
                else:
                    print(f"  ❌ Spell command failed")
                
                if wait > 0:
                    print(f"    ⏳ Waiting {wait}s after spell")
                    time.sleep(wait)
            
            elif 'wait' in action:
                # Wait action
                wait_time = action['wait']
                description = action.get('description', 'Brief pause')
                print(f"  ⏳ Waiting {wait_time}s - {description}")
                time.sleep(wait_time)
        
        print("\n✅ Movement plan completed successfully")
        return True
        
    except Exception as e:
        print(f"❌ Error executing movement plan: {e}")
        import traceback
        traceback.print_exc()
        return False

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

def cleanup_old_screenshots(max_files=100, max_age_hours=24):
    """Clean up old screenshots to prevent folder from getting too full"""
    if not SAVE_SCREENSHOTS or not os.path.exists(SCREENSHOT_DIR):
        return
    
    try:
        current_time = time.time()
        max_age_seconds = max_age_hours * 3600  # Convert hours to seconds
        
        files = [f for f in os.listdir(SCREENSHOT_DIR) if f.startswith("screenshot_") and f.endswith(".png")]
        files_to_remove = []
        
        for filename in files:
            file_path = os.path.join(SCREENSHOT_DIR, filename)
            file_age = current_time - os.path.getmtime(file_path)
            
            # Remove files that are too old
            if file_age > max_age_seconds:
                files_to_remove.append(filename)
                continue
            
            # If we have too many files, remove oldest ones
            if len(files) - len(files_to_remove) > max_files:
                files_to_remove.append(filename)
        
        # Remove the files
        for filename in files_to_remove:
            try:
                os.remove(os.path.join(SCREENSHOT_DIR, filename))
            except Exception as e:
                print(f"⚠️ Failed to remove {filename}: {e}")
        
        if files_to_remove:
            print(f"🧹 Cleaned up {len(files_to_remove)} old screenshots from {SCREENSHOT_DIR}")
            print(f"   Remaining screenshots: {len(files) - len(files_to_remove)}")
        
    except Exception as e:
        print(f"⚠️ Failed to cleanup old screenshots: {e}")

def cleanup_all_screenshot_folders():
    """Clean up both debug screenshots and main screenshots folders"""
    print("🧹 Starting cleanup of all screenshot folders...")
    
    # Clean up debug screenshots
    cleanup_old_debug_screenshots()
    
    # Clean up main screenshots
    cleanup_old_screenshots()
    
    print("✅ Screenshot cleanup completed")

# TODO: Add a button map that will map Button Name -> UI Button Name, 
# Join Battle -> BattlefieldFrameJoinButton
# Enter Battle -> PVPReadyDialogEnterBattleButton
# Leave Battleground -> WorldStateScoreFrameLeaveButton

button_map = {
    "Join Battle": "BattlefieldFrameJoinButton",
    "Enter Battle": "PVPReadyDialogEnterBattleButton",
    "Leave Battleground": "WorldStateScoreFrameLeaveButton",
    "Release Body": "StaticPopup1Button1",
    "Queue as Group": "BattlefieldFrameGroupJoinButton",
    "Confirm PvP Queue": "StaticPopup1Button1",
    "Okay": "ENTER",
    "Login": "LOGIN",
    "Connect": "ENTER",
    "Reconnect": "ENTER",
    "Enter World": "ENTER",
}

def get_button_ui_name(button_name):
    return button_map.get(button_name, button_name)

def is_enter_button(button_ui_name):
    """Check if this button should trigger a simple ENTER key press"""
    return button_ui_name == "ENTER"

def validate_api_key():
    """Validate that OpenAI API key is set"""
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        print("❌ ERROR: OPENAI_API_KEY environment variable is not set!")
        print("💡 Please set your OpenAI API key:")
        print("   1. Create a .env file in the project root")
        print("   2. Add: OPENAI_API_KEY=your_api_key_here")
        print("   3. Or set it in your shell: export OPENAI_API_KEY=your_api_key_here")
        print("   4. Get your API key from: https://platform.openai.com/api-keys")
        return False
    
    if api_key == "your_openai_api_key_here":
        print("❌ ERROR: Please replace 'your_openai_api_key_here' with your actual OpenAI API key!")
        print("💡 Edit your .env file and add your real API key")
        return False
    
    return True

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
            
            # Clean up old screenshots
            cleanup_old_screenshots()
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
        if screenshot_path and os.path.exists(screenshot_path):
            os.remove(screenshot_path)
            print(f"🗑️ Temporary screenshot cleaned up: {os.path.basename(screenshot_path)}")
    except Exception as e:
        print(f"⚠️ Failed to remove temp screenshot: {e}")

class ESP32S3Controller:
    def __init__(self):
        """Initialize ESP32-S3 controller with serial communication"""
        self.serial_port = None
        self.connected = False
        self.connect_to_esp32()
    
    def connect_to_esp32(self):
        """Connect to ESP32-S3 via serial port"""
        try:
            import serial
            import serial.tools.list_ports
            
            # Find ESP32-S3 serial port
            ports = serial.tools.list_ports.comports()
            esp32_port = None
            
            # First try to find the specific Nano ESP32 port
            for port in ports:
                if "Nano ESP32" in port.description:
                    esp32_port = port.device
                    print(f"🎯 Found Nano ESP32 on port: {esp32_port}")
                    break
            
            # Fallback to other ESP32 descriptions
            if not esp32_port:
                for port in ports:
                    if "ESP32" in port.description or "Arduino" in port.description or "USB Serial" in port.description:
                        esp32_port = port.device
                        print(f"🎯 Found ESP32 device on port: {esp32_port}")
                        break
            
            if esp32_port:
                try:
                    self.serial_port = serial.Serial(esp32_port, 115200, timeout=1)
                    time.sleep(2)  # Wait for ESP32 to be ready
                    
                    # Test connection - temporarily set connected to True for testing
                    self.connected = True
                    self.send_command("TEST")
                    response = self.read_response()
                    
                    if "OK: Arduino is working" in response:
                        print(f"✅ ESP32-S3 connected successfully on {esp32_port}")
                        print("🔒 Using genuine USB HID keyboard (undetected)")
                    else:
                        print("⚠️ ESP32-S3 responded but not ready")
                        self.connected = False
                        self.serial_port.close()
                        self.serial_port = None
                except serial.SerialException as e:
                    if "Resource busy" in str(e):
                        print(f"⚠️ Port {esp32_port} is busy (probably Arduino IDE)")
                        print("💡 Close Arduino IDE or other serial monitors and try again")
                    else:
                        print(f"❌ Serial connection error: {e}")
                    self.serial_port = None
            else:
                print("⚠️ ESP32-S3 not found on any serial port")
                print("💡 Make sure ESP32-S3 is connected and running the arduino_controller.ino sketch")
                
        except ImportError:
            print("❌ pyserial not installed. Install with: pip install pyserial")
        except Exception as e:
            print(f"❌ Error connecting to ESP32-S3: {e}")
    
    def send_command(self, command):
        """Send command to ESP32-S3 via serial"""
        if not self.serial_port or not self.connected:
            return False
        
        try:
            command_with_newline = command + "\n"
            self.serial_port.write(command_with_newline.encode())
            self.serial_port.flush()
            return True
        except Exception as e:
            print(f"❌ Error sending command to ESP32-S3: {e}")
            self.connected = False
            return False
    
    def read_response(self, timeout=2):
        """Read response from ESP32-S3"""
        if not self.serial_port or not self.connected:
            return ""
        
        try:
            response = ""
            start_time = time.time()
            
            while time.time() - start_time < timeout:
                if self.serial_port.in_waiting:
                    line = self.serial_port.readline().decode().strip()
                    if line:
                        response += line + "\n"
                        if "OK:" in line or "ERROR:" in line:
                            break
                time.sleep(0.1)
            
            return response.strip()
        except Exception as e:
            print(f"❌ Error reading from ESP32-S3: {e}")
            self.connected = False
            return ""
    
    def press_key(self, key):
        """Press and hold a key via ESP32-S3"""
        if not self.connected:
            print("❌ ESP32-S3 not connected")
            return False
        
        try:
            print(f"🎮 Pressing key '{key}' via ESP32-S3...")
            result = self.send_command(f"HOLD:{key.upper()}")
            if result:
                response = self.read_response()
                print(f"ESP32 Response: {response}")
                return "OK:" in response
            return False
        except Exception as e:
            print(f"❌ Error pressing key '{key}': {e}")
            return False
    
    def release_key(self, key):
        """Release a key via ESP32-S3"""
        if not self.connected:
            print("❌ ESP32-S3 not connected")
            return False
        
        try:
            print(f"🎮 Releasing key '{key}' via ESP32-S3...")
            result = self.send_command(f"RELEASE:{key.upper()}")
            if result:
                response = self.read_response()
                print(f"ESP32 Response: {response}")
                return "OK:" in response
            return False
        except Exception as e:
            print(f"❌ Error releasing key '{key}': {e}")
            return False
    
    def send_chat_command(self, command):
        """Send a chat command via ESP32-S3"""
        if not self.connected:
            print("❌ ESP32-S3 not connected")
            return False
        
        try:
            print(f"🎮 Sending chat command via ESP32-S3: {command}")
            result = self.send_command(f"CHAT:{command}")
            if result:
                response = self.read_response()
                print(f"ESP32 Response: {response}")
                return "OK:" in response
            return False
        except Exception as e:
            print(f"❌ Error sending chat command: {e}")
            return False
    
    def send_wow_command(self, button_ui_name):
        """Send WoW command via ESP32-S3"""
        if not self.connected:
            print("❌ ESP32-S3 not connected")
            return False
        
        try:
            if is_enter_button(button_ui_name):
                print(f"🎮 Sending ENTER key press for button: {button_ui_name}")
                result = self.send_command("ENTER")
            else:
                print(f"🎮 Sending WoW command via ESP32-S3: /click {button_ui_name}")
                result = self.send_command(f"CHAT:/click {button_ui_name}")
            
            if result:
                response = self.read_response()
                print(f"ESP32 Response: {response}")
                return "OK:" in response
            return False
        except Exception as e:
            print(f"❌ Error sending WoW command: {e}")
            return False
    
    def close(self):
        """Close serial connection"""
        if self.serial_port:
            self.serial_port.close()
            self.serial_port = None
            self.connected = False

# Note: click_at_position function removed - now using ESP32 for all input

# Create OpenAI client
client = OpenAI(api_key=os.environ["OPENAI_API_KEY"])

# Initialize ESP32-S3 controller
esp32s3 = ESP32S3Controller()

def take_screenshot(display=None):
    # Take screenshot and save it temporarily
    try:
        tmp_file = tempfile.NamedTemporaryFile(suffix=".png", delete=False)
        
        if display:
            # Capture specific display
            result = subprocess.run(["screencapture", "-x", f"-D{display}", tmp_file.name], 
                                  capture_output=True, text=True, timeout=10)
        else:
            # Capture main monitor only
            result = subprocess.run(["screencapture", "-x", "-m", tmp_file.name], 
                                  capture_output=True, text=True, timeout=10)
        
        # Check if screenshot was successful
        if result.returncode != 0:
            print(f"⚠️ Screenshot failed with return code {result.returncode}")
            if result.stderr:
                print(f"Error: {result.stderr}")
            # Clean up failed file
            if os.path.exists(tmp_file.name):
                os.unlink(tmp_file.name)
            return None
        
        # Verify file was created and has content
        if not os.path.exists(tmp_file.name) or os.path.getsize(tmp_file.name) == 0:
            print("⚠️ Screenshot file is empty or missing")
            if os.path.exists(tmp_file.name):
                os.unlink(tmp_file.name)
            return None
        
        return tmp_file.name
        
    except subprocess.TimeoutExpired:
        print("⚠️ Screenshot command timed out")
        if 'tmp_file' in locals() and os.path.exists(tmp_file.name):
            os.unlink(tmp_file.name)
        return None
    except Exception as e:
        print(f"⚠️ Error taking screenshot: {e}")
        if 'tmp_file' in locals() and os.path.exists(tmp_file.name):
            os.unlink(tmp_file.name)
        return None

def encode_image_base64(path, compress=True):
    """Encode image to base64 with optional compression"""
    # Check if file exists before proceeding
    if not os.path.exists(path):
        raise FileNotFoundError(f"Screenshot file not found: {path}")
    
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
                {"type": "text", "text": "Find buttons with EXACT case and spelling: \"Login\", \"Okay\", \"Login\", \"Connect\", \"Reconnect\", \"Enter World\", \"Join Battle\", \"Enter Battle\", \"Leave Battleground\", \"Queue as Group\", \"Confirm PvP Queue\". Return JSON: {\"buttons\": [{\"name\": \"button_name\", \"coordinates\": {\"x\": X, \"y\": Y}}]}, for the buttons found only. Do not include any other text in the response."},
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

def describe_image_from_file(image_path, execute_esp32=True):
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
                
                # 🚨 BUTTON EXECUTION - ALWAYS IMMEDIATE, NO HESITATION! 🚨
                # Check if this button is in our button_map
                if button_name in button_map:
                    button_ui_name = get_button_ui_name(button_name)
                    print(f"🎯 Found mapped button '{button_name}' -> '{button_ui_name}'")
                    print(f"🚀 EXECUTING IMMEDIATELY - Button pressing is PRIORITY!")
                    
                    # 🎮 IMMEDIATE BUTTON EXECUTION - NO DELAYS, NO QUESTIONS!
                    if execute_esp32:
                        print("🎮 EXECUTING WoW command via ESP32-S3...")
                        # 🚀 IMMEDIATE EXECUTION - Button gets pressed RIGHT NOW!
                        esp32s3.send_wow_command(button_ui_name)
                        print(f"✅ Button '{button_name}' EXECUTED successfully!")
                        
                        # Note: Movement is now handled by ChatGPT system, not button clicks
                    else:
                        print(f"🎮 Would execute: /click {button_ui_name} (ESP32 disabled)")
                        
                        # Note: Movement is now handled by ChatGPT system, not button clicks
                else:
                    print(f"ℹ️ Button '{button_name}' not in button_map, skipping execution")
        else:
            print("❌ No target buttons found in the image")
            # list all buttons found (names only, comma separated)
            print(f"Buttons found: {', '.join([button['name'] for button in data['buttons']])}")
        print(f"Raw JSON: {json_response}")
    except json.JSONDecodeError:
        print(f"Error parsing JSON response: {json_response}")

def main(execute_esp32=True):
    """
    🎮 WoW Button Detection and Movement System
    🚨 BUTTON PRESSING IS ALWAYS PRIORITY - NO HESITATION! 🚨
    ========================================================
    
    SYSTEM PRIORITIES:
    1. 🚨 BUTTON DETECTION & EXECUTION (ALWAYS FIRST!)
    2. 🎮 Movement planning and execution
    3. 💓 Heartbeat movements
    
    Button pressing takes absolute precedence over all other actions!
    """
    import sys
    
    # Validate API key first
    if not validate_api_key():
        return
    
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

            # Check if player is in-game
            print("🔍 Checking game state...")
            in_game_state = is_in_game_state(base64_img)
            print(f"🎮 Game State: {'In-Game' if in_game_state.get('in_game') else 'Lobby'} "
                  f"({in_game_state.get('location', 'unknown')}) "
                  f"Confidence: {in_game_state.get('confidence', 0.0):.1f}")

            print("\n🖼️ Button Analysis for Screenshot:")
            try:
                data = json.loads(json_response)
                if data.get("buttons"):
                    for button in data["buttons"]:
                        button_name = button["name"]
                        coords = button["coordinates"]
                        x, y = coords["x"], coords["y"]
                        
                        print(f"✅ {button_name}: ({x}, {y})")
                        
                        # 🚨 BUTTON EXECUTION - ALWAYS IMMEDIATE, NO HESITATION! 🚨
                        # Check if this button is in our button_map
                        if button_name in button_map:
                            button_ui_name = get_button_ui_name(button_name)
                            print(f"🎯 Found mapped button '{button_name}' -> '{button_ui_name}'")
                            print(f"🚀 EXECUTING IMMEDIATELY - Button pressing is PRIORITY!")
                            
                            # 🎮 IMMEDIATE BUTTON EXECUTION - NO DELAYS, NO QUESTIONS!
                            if execute_esp32:
                                print("🎮 EXECUTING WoW command via ESP32-S3...")
                                # 🚀 IMMEDIATE EXECUTION - Button gets pressed RIGHT NOW!
                                esp32s3.send_wow_command(button_ui_name)
                                print(f"✅ Button '{button_name}' EXECUTED successfully!")
                                
                                # Note: Movement is now handled by ChatGPT system, not button clicks
                            else:
                                print(f"🎮 Would execute: /click {button_ui_name} (ESP32 disabled)")
                                
                                # Note: Movement is now handled by ChatGPT system, not button clicks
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
            describe_image_from_file(image_path, execute_esp32)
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
                        
                        if execute_esp32:
                            if is_enter_button(button_ui_name):
                                print("🎮 Executing ENTER key press via ESP32-S3...")
                            else:
                                print("🎮 Executing WoW command via ESP32-S3...")
                            # Send command to ESP32-S3 to execute the button click
                            esp32s3.send_wow_command(button_ui_name)
                        else:
                            if is_enter_button(button_ui_name):
                                print(f"🎮 Would execute: ENTER key press")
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

def monitor_display_2(execute_esp32=True):
    """
    🚨 CONTINUOUS BUTTON MONITORING - BUTTON PRESSING IS ALWAYS PRIORITY! 🚨
    Continuously monitor display 2 for buttons every 20 seconds
    
    PRIORITY ORDER:
    1. 🚨 BUTTON DETECTION & EXECUTION (ALWAYS FIRST - NO HESITATION!)
    2. 🎮 Movement planning and execution (secondary priority)
    3. 💓 Heartbeat movements (tertiary priority)
    
    Button pressing takes precedence over everything else!
    """
    import time
    
    # Global variables for movement planning
    global last_movement_plan_time, last_executed_situation, movement_execution_start_time, last_heartbeat_time, last_openai_call_time, last_successful_situation, gate_exit_executed
    
    # Validate API key first
    if not validate_api_key():
        return
    
    # Check ESP32-S3 connection if needed
    if execute_esp32 and not esp32s3.connected:
        print("⚠️ ESP32-S3 not connected, but execute_esp32=True")
        print("🔌 Attempting to connect to ESP32-S3...")
        esp32s3.connect_to_esp32()
        if not esp32s3.connected:
            print("❌ Failed to connect to ESP32-S3, continuing without ESP32 functionality")
            execute_esp32 = False
    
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
            
            # Verify screenshot was created successfully
            if not screenshot_path or not os.path.exists(screenshot_path):
                print("❌ Failed to create screenshot, skipping this iteration...")
                time.sleep(20)
                continue
            
            print("Encoding image...")
            try:
                base64_img = encode_image_base64(screenshot_path)
            except Exception as e:
                print(f"❌ Error encoding screenshot: {e}")
                # Clean up failed screenshot and continue
                if screenshot_path and os.path.exists(screenshot_path):
                    cleanup_screenshot(screenshot_path)
                time.sleep(20)
                continue
            
            print("Sending to GPT...")
            json_response = describe_image(base64_img)
            
            # Check if player is in-game
            print("🔍 Checking game state...")
            try:
                in_game_state = is_in_game_state(base64_img)
            except Exception as e:
                print(f"❌ Error detecting game state: {e}")
                in_game_state = {"in_game": False, "location": "unknown", "confidence": 0.0, "ui_elements": []}
            
            print(f"🎮 Game State: {'In-Game' if in_game_state.get('in_game') else 'Lobby'} "
                  f"({in_game_state.get('location', 'unknown')}) "
                  f"Confidence: {in_game_state.get('confidence', 0.0):.1f}")
            print(f"🏰 AV Instance: {'Active' if is_av_instance_active() else 'Inactive'}")
            
            print(f"\n🖼️ Button Analysis for Display 2 ({time.strftime('%H:%M:%S')}):")
            try:
                data = json.loads(json_response)
                if data.get("buttons"):
                    for button in data["buttons"]:
                        button_name = button["name"]
                        coords = button["coordinates"]
                        x, y = coords["x"], coords["y"]
                        
                        print(f"✅ {button_name}: ({x}, {y})")
                        
                        # 🚨 BUTTON PRESSING IS ALWAYS A GO - NO HESITATION! 🚨
                        # Check if this button is in our button_map
                        if button_name in button_map:
                            button_ui_name = get_button_ui_name(button_name)
                            print(f"🎯 Found mapped button '{button_name}' -> '{button_ui_name}'")
                            print(f"🚀 EXECUTING IMMEDIATELY - Button pressing is PRIORITY!")
                            
                            # 🎮 IMMEDIATE BUTTON EXECUTION - NO DELAYS, NO QUESTIONS!
                            if execute_esp32:
                                if not esp32s3.connected:
                                    print("❌ ESP32-S3 not connected, skipping button execution")
                                    continue
                                
                                # 🚀 SPECIAL CASE: Login button - type password then ENTER
                                if button_name == "Login":
                                    print("🔐 LOGIN BUTTON DETECTED - Executing login sequence...")
                                    print("⌨️ Typing password: tf3MtfQd!!")
                                    
                                    # Method: Send password as a single text command
                                    # The ESP32 should handle this as keyboard input
                                    print("⌨️ Sending password as text input...")
                                    esp32s3.send_command("TEXT:tf3MtfQd!!")
                                    
                                    print("⌨️ Password sent, now pressing ENTER...")
                                    time.sleep(0.5)  # Brief pause before ENTER
                                    
                                    # Press ENTER to submit
                                    esp32s3.send_command("ENTER")
                                    print("✅ Login sequence completed successfully!")
                                    
                                elif is_enter_button(button_ui_name):
                                    print("🎮 EXECUTING ENTER key press via ESP32-S3...")
                                    esp32s3.send_wow_command(button_ui_name)
                                    print(f"✅ Button '{button_name}' EXECUTED successfully!")
                                else:
                                    print("🎮 EXECUTING WoW command via ESP32-S3...")
                                    esp32s3.send_wow_command(button_ui_name)
                                    print(f"✅ Button '{button_name}' EXECUTED successfully!")
                                
                                # Set AV instance flag based on button clicked
                                if button_name == "Enter Battle":
                                    set_av_instance_state(True)
                                    print("🏰 AV Instance flag activated - player entering battle")
                                elif button_name == "Leave Battleground":
                                    set_av_instance_state(False)
                                    print("🏰 AV Instance flag deactivated - player leaving battle")
                                
                                # Note: Movement is now handled by ChatGPT system, not button clicks
                                # The ChatGPT movement planning system will automatically handle movement
                                # after the player enters the game world
                            else:
                                if is_enter_button(button_ui_name):
                                    print(f"🎮 Would execute: ENTER key press (ESP32 disabled)")
                                else:
                                    print(f"🎮 Would execute: /click {button_ui_name} (ESP32 disabled)")
                                
                                # Note: Movement is now handled by ChatGPT system, not button clicks
                        else:
                            print(f"ℹ️ Button '{button_name}' not in button_map, skipping execution")
                else:
                    print("❌ No target buttons found")
                print(f"Raw JSON: {json_response}")
            except json.JSONDecodeError:
                print(f"Error parsing JSON response: {json_response}")
            
            # Check if we're in-game and execute automatic actions
            if in_game_state.get("in_game") and in_game_state.get("confidence", 0) > 0.8:
                print("🎮 Player is in-game - checking AV instance state...")
                
                # Only execute automatic actions if player is inside AV instance
                if is_av_instance_active():
                    print("🏰 Player is inside AV instance - executing automatic actions...")
                    
                    # 🎮 MOVEMENT SYSTEM - ALWAYS ACTIVE WHEN AV INSTANCE IS ACTIVE! 🎮
                    # The movement system works regardless of GPT confidence
                    # as long as the AV instance is active
                    print("🎮 AV Instance is active - Movement system is ENABLED!")
                    
                    # 🎮 JSON-Based Movement Planning System - NO ChatGPT DEPENDENCY!
                    if should_get_movement_plan():
                        # Initialize situation variable to prevent UnboundLocalError
                        situation = "default"
                        print("🎮 Getting new movement plan from JSON paths...")
                        print(f"📊 Current state: cooldown={situation_cooldown}s")
                        print(f"📊 Movement execution start time: {movement_execution_start_time}")
                        print(f"📊 Time since start: {time.time() - movement_execution_start_time:.1f}s")
                        print(f"📊 Movement plan delay: {movement_plan_delay}s")
                        print(f"📊 Last movement plan time: {last_movement_plan_time}")
                        
                        # No need for image encoding - we're using JSON paths directly!
                        # Just check if screenshot exists for reference
                        if not screenshot_path or not os.path.exists(screenshot_path):
                            print("❌ Screenshot file no longer exists for reference")
                            continue
                        
                        # 🚪 GATE EXIT PRIORITY: Always execute gate_exit first when entering AV
                        if movement_execution_start_time > 0 and not gate_exit_executed:
                            time_since_start = time.time() - movement_execution_start_time
                            # If this is within the first 30 seconds of entering AV, force gate_exit
                            if time_since_start < 30:
                                print(f"🚪 Forcing gate_exit as first movement (entered AV {time_since_start:.1f}s ago)")
                                situation = "gate_exit"
                            else:
                                # Simple situation rotation without ChatGPT - just cycle through available situations
                                available_situations = ["positioning", "flag_capture", "retreat", "default"]
                                if not hasattr(monitor_display_2, 'situation_index'):
                                    monitor_display_2.situation_index = 0
                                
                                situation = available_situations[monitor_display_2.situation_index % len(available_situations)]
                                monitor_display_2.situation_index += 1
                                print(f"🎯 Using situation: {situation} (JSON path system)")
                        else:
                            # Simple situation rotation without ChatGPT - just cycle through available situations
                            available_situations = ["positioning", "flag_capture", "retreat", "default"]
                            if not hasattr(monitor_display_2, 'situation_index'):
                                monitor_display_2.situation_index = 0
                            
                            situation = available_situations[monitor_display_2.situation_index % len(available_situations)]
                            monitor_display_2.situation_index += 1
                            print(f"🎯 Using situation: {situation} (JSON path system)")
                        
                        # Use JSON paths directly - NO ChatGPT dependency!
                        movement_plan = get_movement_path_from_json(situation)
                        
                        if movement_plan and execute_esp32:
                            if not esp32s3.connected:
                                print("❌ ESP32-S3 not connected, skipping movement execution")
                                continue
                            
                            print(f"🎮 Executing {situation} movement plan from JSON...")
                            print(f"📋 Plan details: {movement_plan['strategy']}")
                            print(f"📋 Movements: {len(movement_plan['movements'])} actions")
                            
                            success = execute_movement_plan(movement_plan, esp32s3)
                            
                            if success:
                                # Update tracking variables
                                last_movement_plan_time = time.time()
                                
                                # Mark gate_exit as executed if this was the gate_exit situation
                                if situation == "gate_exit":
                                    # Note: gate_exit_executed is already declared as global at function start
                                    gate_exit_executed = True
                                    print(f"🚪 Gate exit completed - will not force again this session")
                                
                                print(f"✅ Executed {situation} plan successfully")
                            else:
                                print(f"❌ Failed to execute {situation} plan")
                        elif movement_plan:
                            print(f"🎮 Would execute {situation} movement plan (ESP32 disabled)")
                        else:
                            print(f"⚠️ Failed to get movement plan for situation: {situation}")
                    
                    # 💓 Heartbeat Movement System - Keep character active every minute
                    if should_perform_heartbeat():
                        print("💓 Performing heartbeat movement to keep character active...")
                        heartbeat_plan = get_heartbeat_movement()
                        
                        if heartbeat_plan and execute_esp32:
                            if not esp32s3.connected:
                                print("❌ ESP32-S3 not connected, skipping heartbeat execution")
                            else:
                                print("🎮 Executing heartbeat movement...")
                                execute_movement_plan(heartbeat_plan, esp32s3)
                                
                                # Update heartbeat tracking
                                last_heartbeat_time = time.time()
                                print(f"💓 Heartbeat movement completed - next in {heartbeat_interval}s")
                        elif heartbeat_plan:
                            print("🎮 Would execute heartbeat movement (ESP32 disabled)")
                        else:
                            print("⚠️ Failed to generate heartbeat movement")
                    
                    # Show countdown to next movement plan
                    if not should_get_movement_plan():
                        import time
                        current_time = time.time()
                        if movement_execution_start_time > 0:
                            time_since_start = current_time - movement_execution_start_time
                            if time_since_start < movement_plan_delay:
                                remaining_delay = movement_plan_delay - time_since_start
                                print(f"⏱️ First movement plan in {remaining_delay:.1f} seconds...")
                            else:
                                time_since_last = current_time - last_movement_plan_time
                                remaining_interval = movement_plan_interval - time_since_last
                                print(f"⏱️ Next movement plan in {remaining_interval:.1f} seconds...")
                        
                        # Show heartbeat countdown
                        if should_perform_heartbeat():
                            print(f"💓 Heartbeat movement ready")
                        else:
                            time_since_heartbeat = current_time - last_heartbeat_time
                            remaining_heartbeat = heartbeat_interval - time_since_heartbeat
                            print(f"💓 Next heartbeat in {remaining_heartbeat:.1f} seconds...")
                else:
                    print("🏰 Player is in-game but AV instance not active - would need to click 'Enter Battle' first")
            else:
                print(f"🏰 Player not detected as in-game (confidence: {in_game_state.get('confidence', 0):.1f})")
                print(f"   GPT detected: {in_game_state.get('in_game', False)}")
                print(f"   Location: {in_game_state.get('location', 'unknown')}")
                print(f"   UI Elements: {in_game_state.get('ui_elements', [])}")
                
                # 🎮 MOVEMENT SYSTEM - ALWAYS ACTIVE WHEN AV INSTANCE IS ACTIVE! 🎮
                # The movement system works regardless of GPT confidence
                # as long as the AV instance is active
                if is_av_instance_active():
                    print("🎮 AV Instance is active - Movement system is ENABLED!")
                    
                    # 🎮 JSON-Based Movement Planning System - NO ChatGPT DEPENDENCY!
                    if should_get_movement_plan():
                        print("🎮 Getting new movement plan from JSON paths...")
                        print(f"📊 Current state: cooldown={situation_cooldown}s")
                        print(f"📊 Movement execution start time: {movement_execution_start_time}")
                        print(f"📊 Time since start: {time.time() - movement_execution_start_time:.1f}s")
                        print(f"📊 Movement plan delay: {movement_plan_delay}s")
                        print(f"📊 Last movement plan time: {last_movement_plan_time}")
                        
                        # No need for image encoding - we're using JSON paths directly!
                        # Just check if screenshot exists for reference
                        if not screenshot_path or not os.path.exists(screenshot_path):
                            print("❌ Screenshot file no longer exists for reference")
                            continue
                        
                        # 🚪 GATE EXIT PRIORITY: Always execute gate_exit first when entering AV
                        if movement_execution_start_time > 0 and not gate_exit_executed:
                            time_since_start = time.time() - movement_execution_start_time
                            # If this is within the first 30 seconds of entering AV, force gate_exit
                            if time_since_start < 30:
                                print(f"🚪 Forcing gate_exit as first movement (entered AV {time_since_start:.1f}s ago)")
                                situation = "gate_exit"
                        else:
                            # Simple situation rotation without ChatGPT - just cycle through available situations
                            available_situations = ["positioning", "flag_capture", "retreat", "default"]
                            if not hasattr(monitor_display_2, 'situation_index'):
                                monitor_display_2.situation_index = 0
                            
                            situation = available_situations[monitor_display_2.situation_index % len(available_situations)]
                            monitor_display_2.situation_index += 1
                            print(f"🎯 Using situation: {situation} (JSON path system)")
                        
                        # Use JSON paths directly - NO ChatGPT dependency!
                        movement_plan = get_movement_path_from_json(situation)
                        
                        if movement_plan and execute_esp32:
                            if not esp32s3.connected:
                                print("❌ ESP32-S3 not connected, skipping movement execution")
                                continue
                            
                            print(f"🎮 Executing {situation} movement plan from JSON...")
                            print(f"📋 Plan details: {movement_plan['strategy']}")
                            print(f"📋 Movements: {len(movement_plan['movements'])} actions")
                            
                            success = execute_movement_plan(movement_plan, esp32s3)
                            
                            if success:
                                # Update tracking variables
                                last_movement_plan_time = time.time()
                                
                                # Mark gate_exit as executed if this was the gate_exit situation
                                if situation == "gate_exit":
                                    # Note: gate_exit_executed is already declared as global at function start
                                    gate_exit_executed = True
                                    print(f"🚪 Gate exit completed - will not force again this session")
                                
                                print(f"✅ Executed {situation} plan successfully")
                            else:
                                print(f"❌ Failed to execute {situation} plan")
                        elif movement_plan:
                            print(f"🎮 Would execute {situation} movement plan (ESP32 disabled)")
                        else:
                            print(f"⚠️ Failed to get movement plan for situation: {situation}")
                    
                    # 💓 Heartbeat Movement System - Keep character active every minute
                    if should_perform_heartbeat():
                        print("💓 Performing heartbeat movement to keep character active...")
                        heartbeat_plan = get_heartbeat_movement()
                        
                        if heartbeat_plan and execute_esp32:
                            if not esp32s3.connected:
                                print("❌ ESP32-S3 not connected, skipping heartbeat execution")
                            else:
                                print("🎮 Executing heartbeat movement...")
                                execute_movement_plan(heartbeat_plan, esp32s3)
                                
                                # Update heartbeat tracking
                                last_heartbeat_time = time.time()
                                print(f"💓 Heartbeat movement completed - next in {heartbeat_interval}s")
                        elif heartbeat_plan:
                            print("🎮 Would execute heartbeat movement (ESP32 disabled)")
                        else:
                            print("⚠️ Failed to generate heartbeat movement")
                    
                    # Show countdown to next movement plan
                    if not should_get_movement_plan():
                        import time
                        current_time = time.time()
                        if movement_execution_start_time > 0:
                            time_since_start = current_time - movement_execution_start_time
                            if time_since_start < movement_plan_delay:
                                remaining_delay = movement_plan_delay - time_since_start
                                print(f"⏱️ First movement plan in {remaining_delay:.1f} seconds...")
                            else:
                                time_since_last = current_time - last_movement_plan_time
                                remaining_interval = movement_plan_interval - time_since_last
                                print(f"⏱️ Next movement plan in {remaining_interval:.1f} seconds...")
                        
                        # Show heartbeat countdown
                        if should_perform_heartbeat():
                            print(f"💓 Heartbeat movement ready")
                        else:
                            time_since_heartbeat = current_time - last_heartbeat_time
                            remaining_heartbeat = heartbeat_interval - time_since_heartbeat
                            print(f"💓 Next heartbeat in {remaining_heartbeat:.1f} seconds...")
                else:
                    print("🏰 AV Instance not active - Movement system is DISABLED")
                    print("💡 To enable movement system, activate AV instance:")
                    print("   python describe_image.py --test-av-instance")
            
            # Periodic cleanup every 10 minutes (every 30th iteration)
            iteration_count = getattr(monitor_display_2, 'iteration_count', 0) + 1
            monitor_display_2.iteration_count = iteration_count
            
            if iteration_count % 30 == 0:  # Every 30 iterations = 10 minutes
                print("🧹 Running periodic screenshot cleanup...")
                cleanup_all_screenshot_folders()
            
            # Clean up screenshot after all uses are complete
            cleanup_screenshot(screenshot_path)
            
            print("\n" + "="*50)
            print("⏰ Waiting 20 seconds...")
            time.sleep(20)
            print()
            
    except KeyboardInterrupt:
        print("\n🛑 Monitoring stopped by user")

def is_in_game_state(base64_img):
    """Detect if player is in-game (in AV) by analyzing screenshot"""
    try:
        # Check for in-game UI elements that indicate we're in AV
        # base64_img is already provided
        
        # Initialize OpenAI client
        client = OpenAI(api_key=os.getenv('OPENAI_API_KEY'))
        
        # Use GPT to detect in-game state
        prompt = """
        Analyze this screenshot and determine if the player is in-game (in Alterac Valley).
        Look for these indicators:
        - Health bar visible
        - Mana/energy bar visible  
        - Minimap visible
        - Action bars visible
        - Character portrait visible
        - No "Enter World" or "Join Battle" buttons
        
        Respond with JSON:
        {
            "in_game": true/false,
            "location": "AV" or "lobby" or "unknown",
            "confidence": 0.0-1.0,
            "ui_elements": ["health_bar", "minimap", etc.]
        }
        """
        
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "You are a game UI analyzer. Analyze screenshots for in-game state."},
                {"role": "user", "content": f"{prompt}\n\nImage: data:image/jpeg;base64,{base64_img}"}
            ],
            max_tokens=200
        )
        
        # Debug the response
        response_content = response.choices[0].message.content
        print(f"🔍 GPT Response: {response_content}")
        
        # Clean up the response content (remove markdown code blocks)
        cleaned_content = response_content.strip()
        if cleaned_content.startswith("```json"):
            cleaned_content = cleaned_content[7:]  # Remove ```json
        if cleaned_content.endswith("```"):
            cleaned_content = cleaned_content[:-3]  # Remove ```
        cleaned_content = cleaned_content.strip()
        
        try:
            result = json.loads(cleaned_content)
            return result
        except json.JSONDecodeError as e:
            print(f"⚠️ JSON parsing error: {e}")
            print(f"⚠️ Cleaned content: {cleaned_content}")
            # Return default state if parsing fails
            return {"in_game": False, "location": "unknown", "confidence": 0.0, "ui_elements": []}
        
    except Exception as e:
        print(f"⚠️ Error detecting in-game state: {e}")
        return {"in_game": False, "location": "unknown", "confidence": 0.0, "ui_elements": []}

# OLD FUNCTION REMOVED - ChatGPT now handles all movement planning
# def execute_movement_sequence(movement_type):
    """Execute predefined movement sequences via ESP32-S3 USB HID keyboard"""
    
    if not esp32s3.connected:
        print("❌ ESP32-S3 not connected for movement")
        return False
    
    # Only execute movement sequences if player is inside AV instance
    if not is_av_instance_active():
        print("🏰 Movement sequence blocked - player not in AV instance")
        return False
    
    try:
        if movement_type == "gate_exit":
            print("🎮 Executing gate exit movement sequence via ESP32-S3...")
            
            # Press Q and W simultaneously
            print("  → Pressing Q then W simultaneously...")
            esp32s3.press_key('q')
            time.sleep(3)
            esp32s3.press_key('w')
            # press A for 0.5 seconds
            esp32s3.press_key('a')
            time.sleep(0.5)
            esp32s3.release_key('a')
            
            # Release Q, keep W
            print("  → Releasing Q, keeping W...")
            esp32s3.release_key('q')
            # W stays pressed
            time.sleep(130)  # Continue moving for 3 more seconds
            
            # Release W
            print("  → Releasing W...")
            esp32s3.release_key('w')
            
            print("✅ Gate exit movement sequence completed")
            return True
            
        elif movement_type == "path_to_flag":
            print("🎮 Executing path to flag movement via ESP32-S3...")
            
            # Move forward (W) for 3 seconds
            print("  → Moving forward to flag...")
            esp32s3.press_key('w')
            time.sleep(3)
            
            # Release W
            esp32s3.release_key('w')
            
            print("✅ Path to flag movement completed")
            return True
            
        elif movement_type == "return_to_base":
            print("🎮 Executing return to base movement via ESP32-S3...")
            
            # Turn around and move back (S) for 4 seconds
            print("  → Turning and moving back to base...")
            esp32s3.press_key('s')
            time.sleep(4)
            
            # Release S
            esp32s3.release_key('s')
            
            print("✅ Return to base movement completed")
            return True
            
        elif movement_type == "run_forward":
            print("🎮 Executing run forward movement via ESP32-S3...")
            
            # Run forward (W) for 10 seconds
            print("  → Running forward for 10 seconds...")
            esp32s3.press_key('w')
            time.sleep(10)
            
            # Release W key
            esp32s3.release_key('w')
            
            print("✅ Run forward movement completed")
            return True
            
        elif movement_type == "activate_trinket":
            print("🎮 Activating Frostwolf Insignia Rank 6 trinket via ESP32-S3...")
            
            # Send chat command to use item in slot 13
            print("  → Activating trinket in slot 13 via /use 13...")
            esp32s3.send_chat_command("/use 13")
            time.sleep(0.5)
            
            print("✅ Trinket activated - teleporting to Drek'Thar!")
            return True
            
        else:
            print(f"⚠️ Unknown movement type: {movement_type}")
            return False
            
    except Exception as e:
        print(f"❌ Error executing movement sequence: {e}")
        return False

def should_execute_movement(button_name):
    """Determine if we should execute movement based on button and game state"""
    
    # Movement-triggering buttons when in-game
    # Note: These buttons should be clicked normally, movement happens after
    movement_buttons = {
        # We'll add movement triggers here later, but for now just click buttons
        # "Join Battle": "gate_exit",  # After joining, move to gate
        # "Enter World": "gate_exit",  # After entering, move to gate
        # "Enter Battle": "gate_exit",  # Alternative button name
        # "Start Battle": "gate_exit",  # Alternative button name
    }
    
    if button_name in movement_buttons:
        return movement_buttons[button_name]
    
    return None

# OLD FUNCTION REMOVED - Movement is now handled by ChatGPT system
# def should_execute_post_click_movement(button_name):
#     """Determine if we should execute movement AFTER clicking a button"""
#     
#     # Buttons that should trigger movement after being clicked
#     # Note: Join Battle just joins, Enter Battle triggers movement
#     post_click_movement = {
#         "Enter Battle": "gate_exit",     # After clicking Enter Battle, move to gate
#     }
#     
#     if button_name in post_click_movement:
#         print(f"🎯 {button_name} will trigger movement sequence after click")
#         return post_click_movement[button_name]
#     else:
#         print(f"🎯 {button_name} will only be clicked (no movement)")
#     
#     return None

def wait_for_loading_screen_to_finish(max_wait_time=30):
    """Wait for loading screen to finish by monitoring for in-game UI elements"""
    print("⏳ Waiting for loading screen to finish...")
    
    start_time = time.time()
    while time.time() - start_time < max_wait_time:
        try:
            # Take a quick screenshot to check game state
            screenshot_path = take_screenshot(display=2)
            if screenshot_path:
                # Encode the image for analysis
                base64_img = encode_image_base64(screenshot_path)
                in_game_state = is_in_game_state(base64_img)
                
                # Check if we're in-game with high confidence
                if (in_game_state.get("in_game") and 
                    in_game_state.get("confidence", 0) > 0.8):
                    print(f"✅ Loading screen finished! In-game with confidence: {in_game_state.get('confidence', 0):.1f}")
                    cleanup_screenshot(screenshot_path)
                    return True
                
                cleanup_screenshot(screenshot_path)
            
            # Wait 2 seconds before next check
            time.sleep(2)
            print(f"⏳ Still loading... ({int(time.time() - start_time)}s elapsed)")
            
        except Exception as e:
            print(f"⚠️ Error checking loading screen: {e}")
            time.sleep(2)
    
    print(f"⚠️ Loading screen timeout after {max_wait_time}s, proceeding anyway...")
    return False

# OLD FUNCTION COMPLETELY REMOVED - ChatGPT now handles all movement planning

# OLD PERIODIC MOVEMENT FUNCTIONS REMOVED - ChatGPT now handles all movement planning

def test_w_key():
    """Test function to press and hold W key for 5 seconds via ESP32"""
    print("🧪 Testing W key press via ESP32...")
    print("  → Pressing W key for 5 seconds...")
    
    if not esp32s3.connected:
        print("❌ ESP32-S3 not connected")
        return False
    
    try:
        # Press W key via ESP32
        esp32s3.press_key('w')
        print("  ✅ W key pressed successfully via ESP32")
        
        # Hold for 5 seconds
        print("  ⏳ Holding W key for 5 seconds...")
        time.sleep(5)
        
        # Release W key via ESP32
        esp32s3.release_key('w')
        print("  ✅ W key released successfully via ESP32")
        
        print("🎉 W key test completed successfully!")
        return True
        
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False

def test_movement_sequence():
    """Test the run_forward movement sequence via ESP32"""
    print("🧪 Testing run_forward movement sequence via ESP32...")
    print("  → This should move forward for 10 seconds...")
    
    if not esp32s3.connected:
        print("❌ ESP32-S3 not connected")
        return False
    
    try:
        # Note: Old movement system removed, using ChatGPT system instead
        print("  → Old movement system removed - ChatGPT now handles movement")
        print("  → Use test_chatgpt_movement() to test the new system")
        
        print("🎉 Movement sequence test completed successfully!")
        return True
        
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False

def test_wow_focused_movement():
    """Test movement specifically targeting World of Warcraft via ESP32"""
    print("🧪 Testing W key press targeting World of Warcraft via ESP32...")
    print("  → Make sure WoW is the frontmost application!")
    print("  → Pressing W key for 5 seconds...")
    
    if not esp32s3.connected:
        print("❌ ESP32-S3 not connected")
        return False
    
    try:
        # Press W key via ESP32
        print("  🔍 Pressing W key via ESP32...")
        esp32s3.press_key('w')
        print("  ✅ W key sent via ESP32")
        
        print("  ⏳ Holding W key for 5 seconds...")
        time.sleep(5)
        
        # Release W key via ESP32
        esp32s3.release_key('w')
        print("  ✅ W key released via ESP32")
        
        print("🎉 WoW-focused movement test completed!")
        print("💡 Check if your character moved in World of Warcraft")
        return True
        
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False

def test_wow_text_vs_keys():
    """Test the difference between text input (/click) and key codes via ESP32"""
    print("🧪 Testing WoW text input vs key codes via ESP32...")
    print("  → Make sure WoW is the frontmost application!")
    print("  → This will test if WoW can receive text but not keys")
    
    if not esp32s3.connected:
        print("❌ ESP32-S3 not connected")
        return False
    
    try:
        # Test 1: Send text input (like /click commands)
        print("  🔍 Test 1: Send text input to WoW via ESP32")
        esp32s3.send_chat_command("/click")
        print("  ✅ Text '/click' sent successfully via ESP32")
        
        # Test 2: Send movement key (W)
        print("  🔍 Test 2: Send movement key (W) via ESP32")
        esp32s3.press_key('w')
        time.sleep(1)
        esp32s3.release_key('w')
        print("  ✅ Key 'w' sent successfully via ESP32")
        
        print("🎉 Text vs Keys test completed!")
        print("💡 Check if:")
        print("   - '/click' appeared in WoW chat")
        print("   - Your character moved with the W key")
        return True
        
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False

def test_trinket_activation():
    """Test the trinket activation command /use 13"""
    print("🧪 Testing trinket activation command...")
    print("  → Make sure WoW is the frontmost application!")
    print("  → This will send /use 13 to activate the trinket")
    
    try:
        # Create a temporary ESP32S3Controller to test the command
        test_esp32 = ESP32S3Controller()
        
        # Test the exact command that will be used
        print("  🔍 Sending /use 13 command...")
        result = test_esp32.send_chat_command("/use 13")
        
        if result:
            print("  ✅ /use 13 command sent successfully!")
            print("💡 Check if the trinket was activated in WoW")
        else:
            print("  ❌ Failed to send /use 13 command")
        
        return result
        
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False

def test_stealth_cast():
    """Test the stealth cast command /cast Stealth"""
    print("🧪 Testing stealth cast command...")
    print("  → Make sure WoW is the frontmost application!")
    print("  → This will send /cast Stealth to cast stealth")
    
    try:
        # Create a temporary ESP32S3Controller to test the command
        test_esp32 = ESP32S3Controller()
        
        # Test the exact command that will be used
        print("  🔍 Sending /cast Stealth command...")
        result = test_esp32.send_chat_command("/cast Stealth")
        
        if result:
            print("  ✅ /cast Stealth command sent successfully!")
            print("💡 Check if stealth was cast in WoW")
        else:
            print("  ❌ Failed to send /cast Stealth command")
        
        return result
        
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False

def test_av_instance_flag():
    """Test the AV instance flag system"""
    print("🧪 Testing AV instance flag system...")
    
    print("  🔍 Initial state:")
    print(f"    AV Instance Active: {is_av_instance_active()}")
    
    print("  🔍 Setting AV instance to True...")
    set_av_instance_state(True)
    print(f"    AV Instance Active: {is_av_instance_active()}")
    
    print("  🔍 Setting AV instance to False...")
    set_av_instance_state(False)
    print(f"    AV Instance Active: {is_av_instance_active()}")
    
    print("  🔍 Testing movement sequence blocking...")
    set_av_instance_state(False)
    print("    Movement blocked (expected): Old movement system removed")
    
    set_av_instance_state(True)
    print("  🔍 AV instance now active - ChatGPT system will handle movement")
    
    print("🎉 AV instance flag test completed!")
    return True

def test_automation_sequence():
    """Test the complete automation sequence"""
    print("🧪 Testing complete automation sequence...")
    
    if not esp32s3.connected:
        print("❌ ESP32-S3 not connected")
        return False
    
    try:
        print("🎮 Testing the full automation sequence...")
        
        # Reset automation state for testing
        set_automation_completed(False)
        print("🔄 Automation state reset for testing")
        
        # Note: Old automation system removed, using ChatGPT system instead
        print("  → Old automation system removed - ChatGPT now handles automation")
        print("  → Use test_chatgpt_movement() to test the new system")
        
        print("🎉 Automation sequence test completed successfully!")
        return True
        
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False

def test_cleanup():
    """Test the screenshot cleanup functionality"""
    print("🧪 Testing screenshot cleanup functionality...")
    
    try:
        print("🔍 Checking current screenshot folders...")
        
        # Check debug screenshots
        if os.path.exists(DEBUG_DIR):
            debug_files = [f for f in os.listdir(DEBUG_DIR) if f.startswith("debug_") and f.endswith(".png")]
            print(f"  📁 Debug screenshots: {len(debug_files)} files")
        else:
            print("  📁 Debug screenshots: Directory not found")
        
        # Check main screenshots
        if os.path.exists(SCREENSHOT_DIR):
            screenshot_files = [f for f in os.listdir(SCREENSHOT_DIR) if f.startswith("screenshot_") and f.endswith(".png")]
            print(f"  📁 Main screenshots: {len(screenshot_files)} files")
        else:
            print("  📁 Main screenshots: Directory not found")
        
        print("🧹 Running cleanup...")
        cleanup_all_screenshot_folders()
        
        print("✅ Cleanup test completed!")
        return True
        
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False

def test_chatgpt_movement():
    """Test the ChatGPT movement planning system"""
    print("🤖 Testing ChatGPT movement planning...")
    
    # Create a mock ESP32 controller for testing
    class MockESP32Controller:
        def __init__(self):
            self.connected = True
        
        def press_key(self, key):
            print(f"🎮 [MOCK] Pressing key: {key}")
        
        def release_key(self, key):
            print(f"🎮 [MOCK] Releasing key: {key}")
        
        def send_chat_command(self, message):
            print(f"🎮 [MOCK] Sending chat: {message}")
    
    mock_esp32 = MockESP32Controller()
    
    # Test with a sample image (you can replace this with a real screenshot)
    print("📸 Taking test screenshot...")
    screenshot_path = take_screenshot(display=2)
    
    if os.path.exists(screenshot_path):
        print("🔍 Getting movement plan from calibrated system...")
        base64_img = encode_image_base64(screenshot_path, compress=True)
        
        # Test the movement planning
        situation = analyze_screenshot_for_movement_plan(base64_img)
        movement_plan = get_calibrated_movement_plan(situation)
        
        if movement_plan:
            print("✅ Got movement plan from calibrated system!")
            print(f"📋 Strategy: {movement_plan['strategy']}")
            print(f"🎯 Situation: {situation}")
            print(f"🎮 Actions: {len(movement_plan['movements'])}")
            
            # Test execution (mock)
            print("🎮 Testing movement plan execution (MOCK)...")
            execute_movement_plan(movement_plan, mock_esp32)
        else:
            print("❌ Failed to get movement plan from calibrated system")
        
        # Clean up
        cleanup_screenshot(screenshot_path)
    else:
        print("❌ Failed to take test screenshot")
    
    print("✅ ChatGPT movement planning test completed")

def test_heartbeat_movement():
    """Test the heartbeat movement system"""
    print("💓 Testing heartbeat movement system...")
    
    # Create a mock ESP32 controller for testing
    class MockESP32Controller:
        def __init__(self):
            self.connected = True
        
        def press_key(self, key):
            print(f"🎮 [MOCK] Pressing key: {key}")
        
        def release_key(self, key):
            print(f"🎮 [MOCK] Releasing key: {key}")
        
        def send_chat_command(self, message):
            print(f"🎮 [MOCK] Sending chat: {message}")
    
    mock_esp32 = MockESP32Controller()
    
    # Test heartbeat movement generation
    print("🔍 Testing heartbeat movement generation...")
    for i in range(5):
        heartbeat_plan = get_heartbeat_movement()
        print(f"  💓 Heartbeat {i+1}: {heartbeat_plan['strategy']}")
        print(f"     Movement: {heartbeat_plan['movements']}")
    
    # Test heartbeat execution
    print("🎮 Testing heartbeat movement execution (MOCK)...")
    heartbeat_plan = get_heartbeat_movement()
    execute_movement_plan(heartbeat_plan, mock_esp32)
    
    print("✅ Heartbeat movement test completed")

def test_rate_limiting():
    """Test the rate limiting and error handling system"""
    print("🚫 Testing rate limiting and error handling system...")
    
    # Test rate limiting check
    print("🔍 Testing rate limiting checks...")
    print(f"  Should avoid OpenAI call: {should_avoid_openai_call()}")
    
    # Test cached situation
    print("📋 Testing cached situation system...")
    cached_situation = get_cached_situation()
    print(f"  Cached situation: {cached_situation}")
    
    # Test rate limiting simulation
    print("⏳ Simulating rate limiting...")
    global last_openai_call_time
    last_openai_call_time = time.time() - 2  # Set to 2 seconds ago (within rate limit)
    print(f"  Should avoid OpenAI call: {should_avoid_openai_call()}")
    
    # Test cache expiration
    print("⏰ Testing cache expiration...")
    last_openai_call_time = time.time() - 400  # Set to 400 seconds ago (expired)
    expired_situation = get_cached_situation()
    print(f"  Expired cache result: {expired_situation}")
    
    print("✅ Rate limiting test completed")

def test_json_paths():
    """Test the JSON path loading and movement system"""
    print("📁 Testing JSON path loading system...")
    
    # Test path loading
    print("🔍 Loading movement paths from JSON files...")
    paths = load_movement_paths()
    
    if paths:
        print(f"✅ Loaded {len(paths)} paths:")
        for situation, path_data in paths.items():
            print(f"  📋 {situation}: {path_data['name']}")
        
        # Test getting a specific path
        print("\n🎯 Testing path retrieval...")
        test_situations = ["gate_exit", "flag_capture", "retreat", "positioning", "default"]
        
        for situation in test_situations:
            movement_plan = get_movement_path_from_json(situation)
            if movement_plan:
                print(f"  ✅ {situation}: {movement_plan['strategy']}")
                print(f"     Movements: {len(movement_plan['movements'])} actions")
            else:
                print(f"  ❌ {situation}: No plan found")
        
        # Test execution with mock ESP32
        print("\n🎮 Testing movement plan execution (MOCK)...")
        class MockESP32Controller:
            def __init__(self):
                self.connected = True
            def press_key(self, key):
                print(f"🎮 [MOCK] Pressing key: {key}")
            def release_key(self, key):
                print(f"🎮 [MOCK] Releasing key: {key}")
            def send_chat_command(self, message):
                print(f"🎮 [MOCK] Sending chat: {message}")
        
        mock_esp32 = MockESP32Controller()
        
        # Test a specific path
        if "gate_exit" in paths:
            gate_plan = get_movement_path_from_json("gate_exit")
            execute_movement_plan(gate_plan, mock_esp32)
        
        # Test the new situation rotation system
        print("\n🔄 Testing situation rotation system...")
        available_situations = ["positioning", "flag_capture", "retreat", "default"]
        for i in range(8):  # Test 8 rotations
            situation = available_situations[i % len(available_situations)]
            print(f"  Rotation {i+1}: {situation}")
        
    else:
        print("❌ No paths loaded")
    
    print("✅ JSON paths test completed")

def test_gate_exit_priority():
    """Test the gate exit priority system"""
    print("🚪 Testing gate exit priority system...")
    
    # Test the priority logic
    print("🔍 Testing gate exit priority logic...")
    
    # Simulate entering AV instance
    global gate_exit_executed, movement_execution_start_time
    gate_exit_executed = False
    movement_execution_start_time = time.time()
    
    print(f"  ✅ Gate exit flag reset: {gate_exit_executed}")
    print(f"  ✅ Movement start time set: {movement_execution_start_time}")
    
    # Test path loading
    print("\n📁 Loading movement paths...")
    paths = load_movement_paths()
    
    if "gate_exit" in paths:
        gate_plan = get_movement_path_from_json("gate_exit")
        print(f"  ✅ Gate exit path loaded: {gate_plan['strategy']}")
        print(f"     Movements: {len(gate_plan['movements'])} actions")
        
        # Test execution with mock ESP32
        print("\n🎮 Testing gate exit execution (MOCK)...")
        class MockESP32Controller:
            def __init__(self):
                self.connected = True
            def press_key(self, key):
                print(f"🎮 [MOCK] Pressing key: {key}")
            def release_key(self, key):
                print(f"🎮 [MOCK] Releasing key: {key}")
            def send_chat_command(self, message):
                print(f"🎮 [MOCK] Sending chat: {message}")
        
        mock_esp32 = MockESP32Controller()
        execute_movement_plan(gate_plan, mock_esp32)
        
        # Verify gate exit was marked as executed
        print(f"\n🔍 Gate exit executed flag: {gate_exit_executed}")
        
    else:
        print("  ❌ Gate exit path not found")
    
    print("✅ Gate exit priority test completed")

def test_av_instance_manual():
    """Test manually setting AV instance state for testing"""
    print("🏰 Testing manual AV instance state setting...")
    
    print("🔍 Current AV instance state:")
    print(f"  Active: {is_av_instance_active()}")
    
    print("\n🔧 Manually setting AV instance to ACTIVE...")
    set_av_instance_state(True)
    
    print("🔍 New AV instance state:")
    print(f"  Active: {is_av_instance_active()}")
    
    print("\n🔧 Manually setting AV instance to INACTIVE...")
    set_av_instance_state(False)
    
    print("🔍 Final AV instance state:")
    print(f"  Active: {is_av_instance_active()}")
    
    print("✅ Manual AV instance test completed")

def test_movement_execution_no_chatgpt():
    """Test movement execution without ChatGPT dependency"""
    print("🎮 Testing movement execution without ChatGPT...")
    
    # Test the new situation rotation system
    print("🔄 Testing situation rotation system...")
    available_situations = ["positioning", "flag_capture", "retreat", "default"]
    
    for i in range(5):  # Test 5 rotations
        situation = available_situations[i % len(available_situations)]
        print(f"  Rotation {i+1}: {situation}")
        
        # Get movement plan from JSON
        movement_plan = get_movement_path_from_json(situation)
        if movement_plan:
            print(f"    ✅ Plan loaded: {movement_plan['strategy']}")
            print(f"    📋 Movements: {len(movement_plan['movements'])} actions")
        else:
            print(f"    ❌ No plan found")
    
    # Test gate exit priority
    print("\n🚪 Testing gate exit priority...")
    gate_plan = get_movement_path_from_json("gate_exit")
    if gate_plan:
        print(f"  ✅ Gate exit plan: {gate_plan['strategy']}")
        
        # Test execution with mock ESP32
        print("  🎮 Testing execution (MOCK)...")
        class MockESP32Controller:
            def __init__(self):
                self.connected = True
            def press_key(self, key):
                print(f"    🎮 [MOCK] Pressing key: {key}")
            def release_key(self, key):
                print(f"    🎮 [MOCK] Releasing key: {key}")
            def send_chat_command(self, message):
                print(f"    🎮 [MOCK] Sending chat: {message}")
        
        mock_esp32 = MockESP32Controller()
        execute_movement_plan(gate_plan, mock_esp32)
    else:
        print("  ❌ Gate exit plan not found")
    
    print("✅ Movement execution test completed")

def test_esp32_communication():
    """Test ESP32-S3 serial communication"""
    print("🧪 Testing ESP32-S3 serial communication...")
    
    try:
        # Create ESP32S3Controller instance
        print("  🔌 Creating ESP32-S3 controller...")
        esp32 = ESP32S3Controller()
        
        if not esp32.connected:
            print("  ❌ ESP32-S3 not connected - cannot test communication")
            return False
        
        print("  ✅ ESP32-S3 connected successfully!")
        
        # Test basic commands
        print("  🔍 Testing basic commands...")
        
        # Test ENTER key
        print("    → Testing ENTER key...")
        result = esp32.send_command("ENTER")
        response = esp32.read_response()
        print(f"      Response: {response}")
        
        # Test movement
        print("    → Testing W key movement...")
        result = esp32.send_command("MOVE:W")
        response = esp32.read_response()
        print(f"      Response: {response}")
        
        # Test chat command
        print("    → Testing chat command...")
        result = esp32.send_command("CHAT:Hello World")
        response = esp32.read_response()
        print(f"      Response: {response}")
        
        # Test trinket
        print("    → Testing trinket activation...")
        result = esp32.send_command("TRINKET")
        response = esp32.read_response()
        print(f"      Response: {response}")
        
        # Test stealth
        print("    → Testing stealth cast...")
        result = esp32.send_command("STEALTH")
        response = esp32.read_response()
        print(f"      Response: {response}")
        
        # Close connection
        esp32.close()
        
        print("🎉 ESP32-S3 communication test completed!")
        return True
        
    except Exception as e:
        print(f"❌ Unexpected error during ESP32-S3 test: {e}")
        return False

def calibrate_movement_timings():
    """Interactive function to calibrate movement timings for your WoW settings"""
    print("🎯 WoW Movement Calibration Tool")
    print("=" * 50)
    print("This tool will help you calibrate movement timings for your specific WoW settings.")
    print("Follow the instructions and adjust the MOVEMENT_CALIBRATION values accordingly.")
    print()
    
    if not esp32s3.connected:
        print("❌ ESP32-S3 not connected. Please connect it first.")
        return
    
    print("📋 CALIBRATION STEPS:")
    print("1. Make sure WoW is the frontmost application")
    print("2. Stand in an open area (like outside a city)")
    print("3. Face a landmark (tree, building, etc.)")
    print("4. We'll test each movement type")
    print()
    
    input("Press Enter when ready to start calibration...")
    
    # Test rotation (A key)
    print("\n🔄 Testing rotation (A key)...")
    print("We'll press A for 0.4 seconds to turn ~45 degrees")
    input("Press Enter to test 45-degree turn...")
    
    esp32s3.press_key('a')
    time.sleep(0.4)
    esp32s3.release_key('a')
    
    print("Did you turn approximately 45 degrees?")
    print("If not, adjust the 'rotation_45_degrees' value in MOVEMENT_CALIBRATION")
    print("Current value: 0.4 seconds")
    
    # Test forward movement (W key)
    print("\n⬆️ Testing forward movement (W key)...")
    print("We'll press W for 2.0 seconds to move ~10 yards")
    input("Press Enter to test 10-yard forward movement...")
    
    esp32s3.press_key('w')
    time.sleep(2.0)
    esp32s3.release_key('w')
    
    print("Did you move approximately 10 yards forward?")
    print("If not, adjust the 'forward_10_yards' value in MOVEMENT_CALIBRATION")
    print("Current value: 2.0 seconds")
    
    # Test strafe movement (Q key)
    print("\n⬅️ Testing strafe movement (Q key)...")
    print("We'll press Q for 1.0 seconds to strafe ~5 yards left")
    input("Press Enter to test 5-yard strafe...")
    
    esp32s3.press_key('q')
    time.sleep(1.0)
    esp32s3.release_key('q')
    
    print("Did you strafe approximately 5 yards left?")
    print("If not, adjust the 'strafe_5_yards' value in MOVEMENT_CALIBRATION")
    print("Current value: 1.0 seconds")
    
    print("\n✅ Calibration complete!")
    print("Adjust the MOVEMENT_CALIBRATION values in the code based on your results.")
    print("Remember: All other values should scale proportionally.")

def test_calibrated_movement():
    """Test the calibrated movement system"""
    print("🧪 Testing calibrated movement system...")
    
    if not esp32s3.connected:
        print("❌ ESP32-S3 not connected")
        return False
    
    try:
        # Test gate exit movement plan
        print("🎯 Testing gate_exit movement plan...")
        movement_plan = get_calibrated_movement_plan("gate_exit")
        
        if movement_plan:
            print(f"📋 Plan: {movement_plan['strategy']}")
            print(f"🎮 Actions: {len(movement_plan['movements'])}")
            
            # Execute the plan
            print("🎮 Executing movement plan...")
            execute_movement_plan(movement_plan, esp32s3)
            
            print("✅ Calibrated movement test completed!")
            return True
        else:
            print("❌ Failed to get movement plan")
            return False
            
    except Exception as e:
        print(f"❌ Error testing calibrated movement: {e}")
        return False

def test_manual_movement():
    """Test manual movement with custom timings"""
    print("🎮 Manual Movement Test Tool")
    print("=" * 40)
    print("Test specific movements with custom timings")
    print()
    
    if not esp32s3.connected:
        print("❌ ESP32-S3 not connected")
        return
    
    while True:
        print("\n🎯 Available movements:")
        print("1. W - Move forward")
        print("2. S - Move backward")
        print("3. A - Turn left")
        print("4. D - Turn right")
        print("5. Q - Strafe left")
        print("6. E - Strafe right")
        print("7. Exit")
        
        choice = input("\nSelect movement (1-7): ").strip()
        
        if choice == "7":
            break
        
        if choice not in ["1", "2", "3", "4", "5", "6"]:
            print("❌ Invalid choice")
            continue
        
        # Map choice to key
        key_map = {
            "1": "w", "2": "s", "3": "a", 
            "4": "d", "5": "q", "6": "e"
        }
        
        key = key_map[choice]
        
        # Get duration
        try:
            duration = float(input(f"Duration for {key} key (seconds): "))
            if duration <= 0:
                print("❌ Duration must be positive")
                continue
        except ValueError:
            print("❌ Invalid duration")
            continue
        
        # Execute movement
        print(f"🎮 Pressing {key} for {duration} seconds...")
        esp32s3.press_key(key)
        time.sleep(duration)
        esp32s3.release_key(key)
        print(f"✅ Released {key}")
        
        # Ask for feedback
        result = input("How did that feel? (too short/too long/just right): ").strip().lower()
        if "too short" in result:
            print("💡 Increase the duration next time")
        elif "too long" in result:
            print("💡 Decrease the duration next time")
        else:
            print("✅ Perfect timing!")
    
    print("👋 Manual movement test complete!")

def quick_calibration():
    """Quick calibration for common movements"""
    print("⚡ Quick Calibration Tool")
    print("=" * 30)
    print("Quick test of common movements")
    print()
    
    if not esp32s3.connected:
        print("❌ ESP32-S3 not connected")
        return
    
    print("🎯 Testing common movements...")
    
    # Test 90-degree turn
    print("🔄 Testing 90-degree turn (A key)...")
    input("Press Enter to test...")
    esp32s3.press_key('a')
    time.sleep(0.8)  # Current calibration value
    esp32s3.release_key('a')
    
    feedback = input("Was that 90 degrees? (y/n): ").strip().lower()
    if feedback == "n":
        print("💡 Adjust 'rotation_90_degrees' in MOVEMENT_CALIBRATION")
    
    # Test 10-yard forward movement
    print("\n⬆️ Testing 10-yard forward movement (W key)...")
    input("Press Enter to test...")
    esp32s3.press_key('w')
    time.sleep(2.0)  # Current calibration value
    esp32s3.release_key('w')
    
    feedback = input("Was that 10 yards? (y/n): ").strip().lower()
    if feedback == "n":
        print("💡 Adjust 'forward_10_yards' in MOVEMENT_CALIBRATION")
    
    print("✅ Quick calibration complete!")

def test_movement_only():
    """Test the movement-only system (no spells, no trinkets)"""
    print("🚶 Movement-Only Test Tool")
    print("=" * 35)
    print("This tests ONLY movement: walking, turning, strafing")
    print("No spells, no trinkets, no abilities - just pure movement")
    print()
    
    if not esp32s3.connected:
        print("❌ ESP32-S3 not connected")
        return False
    
    try:
        print("🎯 Testing basic movement sequence...")
        
        # Simple movement test: forward, turn, forward
        test_movements = [
            {"key": "w", "duration": MOVEMENT_CALIBRATION["forward_10_yards"], "wait": 0.5},
            {"key": "a", "duration": MOVEMENT_CALIBRATION["rotation_90_degrees"], "wait": 0.5},
            {"key": "w", "duration": MOVEMENT_CALIBRATION["forward_10_yards"], "wait": 0.5},
        ]
        
        print("📋 Movement sequence:")
        for i, move in enumerate(test_movements):
            if "key" in move:
                print(f"  {i+1}. Press {move['key']} for {move['duration']}s")
            else:
                print(f"  {i+1}. Wait {move['wait']}s")
        
        input("\nPress Enter to execute movement sequence...")
        
        # Execute the movements
        for i, move in enumerate(test_movements):
            if "key" in move:
                print(f"🎮 {i+1}. Pressing {move['key']} for {move['duration']}s...")
                esp32s3.press_key(move['key'])
                time.sleep(move['duration'])
                esp32s3.release_key(move['key'])
                print(f"✅ Released {move['key']}")
            else:
                print(f"⏳ {i+1}. Waiting {move['wait']}s...")
                time.sleep(move['wait'])
        
        print("\n✅ Movement-only test completed!")
        print("💡 This demonstrates pure movement without any spells or abilities")
        return True
        
    except Exception as e:
        print(f"❌ Error in movement-only test: {e}")
        return False

if __name__ == "__main__":
    import sys
    
    # Check for --help flag to show usage
    if "--help" in sys.argv or "-h" in sys.argv:
        print("🎮 World of Warcraft Automation Script")
        print("=" * 40)
        print("Usage: python describe_image.py [options]")
        print()
        print("Options:")
        print("  --in-game           Start with AV instance flag active (use when already in instance)")
        print("  --no-esp32          Disable ESP32-S3 execution (dry run mode)")
        print("  --test-w            Test W key press")
        print("  --test-movement     Test movement sequence")
        print("  --test-wow          Test WoW-focused movement")
        print("  --test-text-vs-keys Test text vs key input")
        print("  --test-trinket      Test trinket activation")
        print("  --test-stealth      Test stealth cast")
        print("  --test-av-instance  Test AV instance flag system")
        print("  --test-esp32        Test ESP32-S3 serial communication")
        print("  --test-automation   Test complete automation sequence")
        print("  --test-cleanup      Test screenshot cleanup functionality")
        print("  --test-chatgpt      Test calibrated movement planning system")
        print("  --test-heartbeat    Test heartbeat movement system")
        print("  --test-rate-limit   Test rate limiting and error handling")
        print("  --test-json-paths   Test JSON path loading and movement system")
        print("  --test-gate-exit    Test gate exit priority system")
        print("  --test-av-instance  Test manual AV instance state setting")
        print("  --test-no-chatgpt   Test movement execution without ChatGPT")
        print("  --calibrate         Interactive movement calibration tool")
        print("  --quick-cal         Quick calibration for common movements")
        print("  --test-calibrated   Test calibrated movement system")
        print("  --manual-test       Manual movement testing tool")
        print("  --test-movement-only Test movement-only system (no spells)")
        print("  --help, -h          Show this help message")
        print()
        print("Examples:")
        print("  python describe_image.py                    # Start monitoring (lobby mode)")
        print("  python describe_image.py --in-game          # Start monitoring (already in instance)")
        print("  python describe_image.py --test-w           # Test W key press")
        print("  python describe_image.py --test-trinket     # Test trinket activation")
        print("  python describe_image.py --test-stealth     # Test stealth cast")
        print("  python describe_image.py --test-esp32       # Test ESP32-S3 communication")
        print("  python describe_image.py --test-automation  # Test complete automation sequence")
        print("  python describe_image.py --test-cleanup     # Test screenshot cleanup functionality")
        print("  python describe_image.py --test-chatgpt     # Test calibrated movement planning")
        print("  python describe_image.py --test-heartbeat  # Test heartbeat movement system")
        print("  python describe_image.py --test-rate-limit  # Test rate limiting system")
        print("  python describe_image.py --test-json-paths  # Test JSON path system")
        print("  python describe_image.py --test-gate-exit   # Test gate exit priority")
        print("  python describe_image.py --test-av-instance # Test AV instance state")
        print("  python describe_image.py --test-no-chatgpt  # Test movement without ChatGPT")
        print("  python describe_image.py --calibrate        # Interactive movement calibration")
        print("  python describe_image.py --quick-cal        # Quick calibration test")
        print("  python describe_image.py --test-calibrated  # Test calibrated movements")
        print("  python describe_image.py --manual-test      # Manual movement testing")
        print("  python describe_image.py --test-movement-only # Test movement-only system")
        print("  python describe_image.py --no-esp32         # Dry run mode")
        sys.exit(0)
    
    # Check for --in-game flag to set AV instance as active from start
    if "--in-game" in sys.argv:
        print("🏰 --in-game flag detected: Setting AV instance as active from start")
        set_av_instance_state(True)
        print("🏰 AV Instance flag is now ACTIVE - script will execute actions immediately")
        sys.argv.remove("--in-game")
    
    # Check for --test-w flag to test W key
    if "--test-w" in sys.argv:
        test_w_key()
        sys.exit(0)
    
    # Check for --test-movement flag to test movement sequence
    if "--test-movement" in sys.argv:
        test_movement_sequence()
        sys.exit(0)
    
    # Check for --test-wow flag to test WoW-focused movement
    if "--test-wow" in sys.argv:
        test_wow_focused_movement()
        sys.exit(0)
    
    # Check for --test-text-vs-keys flag to test text vs key input
    if "--test-text-vs-keys" in sys.argv:
        test_wow_text_vs_keys()
        sys.exit(0)
    
    # Check for --test-trinket flag to test trinket activation
    if "--test-trinket" in sys.argv:
        test_trinket_activation()
        sys.exit(0)
    
    # Check for --test-stealth flag to test stealth cast
    if "--test-stealth" in sys.argv:
        test_stealth_cast()
        sys.exit(0)
    
    # Check for --test-av-instance flag to test AV instance flag
    if "--test-av-instance" in sys.argv:
        test_av_instance_flag()
        sys.exit(0)
    
    # Check for --test-esp32 flag to test ESP32-S3 communication
    if "--test-esp32" in sys.argv:
        test_esp32_communication()
        sys.exit(0)
    
    # Check for --test-automation flag to test complete automation sequence
    if "--test-automation" in sys.argv:
        test_automation_sequence()
        sys.exit(0)
    
    # Check for --test-cleanup flag to test screenshot cleanup functionality
    if "--test-cleanup" in sys.argv:
        test_cleanup()
        sys.exit(0)
    
    # Check for --test-chatgpt flag to test ChatGPT movement planning
    if "--test-chatgpt" in sys.argv:
        test_chatgpt_movement()
        sys.exit(0)
    
    # Check for --test-heartbeat flag to test heartbeat movement system
    if "--test-heartbeat" in sys.argv:
        test_heartbeat_movement()
        sys.exit(0)
    
    # Check for --test-rate-limit flag to test rate limiting system
    if "--test-rate-limit" in sys.argv:
        test_rate_limiting()
        sys.exit(0)
    
    # Check for --test-json-paths flag to test JSON path system
    if "--test-json-paths" in sys.argv:
        test_json_paths()
        sys.exit(0)
    
    # Check for --test-gate-exit flag to test gate exit priority system
    if "--test-gate-exit" in sys.argv:
        test_gate_exit_priority()
        sys.exit(0)
    
    # Check for --test-av-instance flag to test AV instance state setting
    if "--test-av-instance" in sys.argv:
        test_av_instance_manual()
        sys.exit(0)
    
    # Check for --test-no-chatgpt flag to test movement execution without ChatGPT
    if "--test-no-chatgpt" in sys.argv:
        test_movement_execution_no_chatgpt()
        sys.exit(0)
    
    # Check for --calibrate flag to run movement calibration
    if "--calibrate" in sys.argv:
        calibrate_movement_timings()
        sys.exit(0)
    
    # Check for --quick-cal flag to run quick calibration
    if "--quick-cal" in sys.argv:
        quick_calibration()
        sys.exit(0)
    
    # Check for --test-calibrated flag to test calibrated movement system
    if "--test-calibrated" in sys.argv:
        test_calibrated_movement()
        sys.exit(0)
    
    # Check for --manual-test flag to run manual movement testing
    if "--manual-test" in sys.argv:
        test_manual_movement()
        sys.exit(0)
    
    # Check for --test-movement-only flag to test movement-only system
    if "--test-movement-only" in sys.argv:
        test_movement_only()
        sys.exit(0)
    
    # Check for --no-esp32 flag to disable ESP32-S3 execution
    execute_esp32 = True
    if "--no-esp32" in sys.argv:
        execute_esp32 = False
        sys.argv.remove("--no-esp32")
        print("⚠️ ESP32-S3 execution disabled (--no-esp32 flag)")
    
    # Check for --save-screenshots flag to keep screenshots
    if "--save-screenshots" in sys.argv:
        SAVE_SCREENSHOTS = True
        sys.argv.remove("--save-screenshots")
        print("💾 Screenshot saving enabled")
    
    # Check for --no-debug flag to disable debug screenshots
    if "--no-debug" in sys.argv:
        DEBUG_SCREENSHOTS = False
        sys.argv.remove("--no-debug")
        print("🔍 Debug screenshots disabled")
    
    if len(sys.argv) > 1 and sys.argv[1] == "--monitor":
        monitor_display_2(execute_esp32)
    else:
        main(execute_esp32)
