#!/usr/bin/env python3
"""
Optimized monitoring system - screenshots only for button detection
Movement planning uses JSON files, no GPT needed
"""

import sys
import os
import time
import json

# Add the current directory to Python path so we can import describe_image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from describe_image import (
    set_av_instance_state,
    is_av_instance_active,
    should_get_movement_plan,
    get_movement_path_from_json,
    execute_movement_plan,
    esp32s3,
    take_screenshot,
    encode_image_base64,
    cleanup_screenshot,
    get_button_ui_name,
    is_enter_button,
    button_map,
    movement_execution_start_time,
    last_movement_plan_time,
    movement_plan_delay,
    movement_plan_interval,
    should_perform_heartbeat,
    get_heartbeat_movement,
    heartbeat_interval,
    last_heartbeat_time,
    gate_exit_executed,
    situation_cooldown
)

def monitor_display_2_optimized(execute_esp32=True):
    """
    🚨 OPTIMIZED MONITORING - BUTTON DETECTION + JSON MOVEMENT PLANS 🚨
    Continuously monitor display 2 for buttons every 20 seconds
    
    PRIORITY ORDER:
    1. 🚨 BUTTON DETECTION & EXECUTION (ALWAYS FIRST - NO HESITATION!)
    2. 🎮 JSON-based movement planning and execution (NO GPT needed!)
    3. 💓 Heartbeat movements (tertiary priority)
    
    Button pressing takes precedence over everything else!
    Movement planning uses JSON files - NO screenshots sent to GPT!
    """
    import time
    
    # Check ESP32-S3 connection if needed
    if execute_esp32 and not esp32s3.connected:
        print("⚠️ ESP32-S3 not connected, but execute_esp32=True")
        print("🔌 Attempting to connect to ESP32-S3...")
        esp32s3.connect_to_esp32()
        if not esp32s3.connected:
            print("❌ Failed to connect to ESP32-S3, continuing without ESP32 functionality")
            execute_esp32 = False
    
    print("🔄 OPTIMIZED Display 2 Monitor")
    print("=" * 50)
    print("🎯 Screenshots: ONLY for button detection")
    print("🎮 Movement: JSON-based plans (NO GPT needed)")
    print("⏰ Monitoring every 20 seconds...")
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
            
            print("🔍 Analyzing screenshot for buttons ONLY...")
            try:
                base64_img = encode_image_base64(screenshot_path)
                
                # Send to GPT ONLY for button detection
                from describe_image import describe_image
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
                            
                            # 🚨 BUTTON EXECUTION - ALWAYS IMMEDIATE, NO HESITATION! 🚨
                            if button_name in button_map:
                                button_ui_name = get_button_ui_name(button_name)
                                print(f"🎯 Found mapped button '{button_name}' -> '{button_ui_name}'")
                                print(f"🚀 EXECUTING IMMEDIATELY - Button pressing is PRIORITY!")
                                
                                if execute_esp32:
                                    if not esp32s3.connected:
                                        print("❌ ESP32-S3 not connected, skipping button execution")
                                        continue
                                    
                                    if is_enter_button(button_ui_name):
                                        print("🎮 EXECUTING ENTER key press via ESP32-S3...")
                                    else:
                                        print("🎮 EXECUTING WoW command via ESP32-S3...")
                                    
                                    # 🚀 IMMEDIATE EXECUTION - Button gets pressed RIGHT NOW!
                                    esp32s3.send_wow_command(button_ui_name)
                                    print(f"✅ Button '{button_name}' EXECUTED successfully!")
                                    
                                    # Set AV instance flag based on button clicked
                                    if button_name == "Enter Battle":
                                        set_av_instance_state(True)
                                        print("🏰 AV Instance flag activated - player entering battle")
                                    elif button_name == "Leave Battleground":
                                        set_av_instance_state(False)
                                        print("🏰 AV Instance flag deactivated - player leaving battle")
                                else:
                                    if is_enter_button(button_ui_name):
                                        print(f"🎮 Would execute: ENTER key press (ESP32 disabled)")
                                    else:
                                        print(f"🎮 Would execute: /click {button_ui_name} (ESP32 disabled)")
                            else:
                                print(f"ℹ️ Button '{button_name}' not in button_map, skipping execution")
                    else:
                        print("❌ No target buttons found")
                    print(f"Raw JSON: {json_response}")
                except json.JSONDecodeError:
                    print(f"Error parsing JSON response: {json_response}")
                
            except Exception as e:
                print(f"❌ Error analyzing screenshot: {e}")
                # Clean up failed screenshot and continue
                if screenshot_path and os.path.exists(screenshot_path):
                    cleanup_screenshot(screenshot_path)
                time.sleep(20)
                continue
            
            # 🎮 MOVEMENT SYSTEM - JSON-based, NO GPT needed! 🎮
            # Only execute if AV instance is active
            if is_av_instance_active():
                print("🏰 AV Instance is active - Movement system is ENABLED!")
                
                # 🎮 JSON-Based Movement Planning System - NO ChatGPT DEPENDENCY!
                if should_get_movement_plan():
                    # Initialize situation variable to prevent UnboundLocalError
                    situation = "default"
                    print("🎮 Getting new movement plan from JSON paths...")
                    print(f"📊 Current state: cooldown={situation_cooldown}s")
                    print(f"📊 Movement execution start time: {movement_execution_start_time}")
                    print(f"📊 Time since start: {time.time() - movement_execution_start_time:.1f}s")
                    print(f"📊 Movement plan delay: {movement_plan_delay}s")
                    print(f"📊 Last movement plan time: {last_movement_plan_time if hasattr(monitor_display_2_optimized, 'last_movement_plan_time') else 'Not set'}")
                    
                    # 🚪 GATE EXIT PRIORITY: Always execute gate_exit first when entering AV
                    if movement_execution_start_time > 0 and not (hasattr(monitor_display_2_optimized, 'gate_exit_executed') and monitor_display_2_optimized.gate_exit_executed):
                        time_since_start = time.time() - movement_execution_start_time
                        # If this is within the first 30 seconds of entering AV, force gate_exit
                        if time_since_start < 30:
                            print(f"🚪 Forcing gate_exit as first movement (entered AV {time_since_start:.1f}s ago)")
                            situation = "gate_exit"
                        else:
                            # Simple situation rotation without ChatGPT - just cycle through available situations
                            available_situations = ["positioning", "flag_capture", "retreat", "default"]
                            if not hasattr(monitor_display_2_optimized, 'situation_index'):
                                monitor_display_2_optimized.situation_index = 0
                            
                            situation = available_situations[monitor_display_2_optimized.situation_index % len(available_situations)]
                            monitor_display_2_optimized.situation_index += 1
                            print(f"🎯 Using situation: {situation} (JSON path system)")
                    else:
                        # Simple situation rotation without ChatGPT - just cycle through available situations
                        available_situations = ["positioning", "flag_capture", "retreat", "default"]
                        if not hasattr(monitor_display_2_optimized, 'situation_index'):
                            monitor_display_2_optimized.situation_index = 0
                        
                        situation = available_situations[monitor_display_2_optimized.situation_index % len(available_situations)]
                        monitor_display_2_optimized.situation_index += 1
                        print(f"🎯 Using situation: {situation} (JSON path system)")
                    
                    # Use JSON paths directly - NO ChatGPT dependency!
                    movement_plan = get_movement_path_from_json(situation)
                    
                    if movement_plan and execute_esp32:
                        if not esp32s3.connected:
                            print("❌ ESP32-S3 not connected, skipping movement execution")
                        else:
                            print(f"🎮 Executing {situation} movement plan from JSON...")
                            print(f"📋 Plan details: {movement_plan['strategy']}")
                            print(f"📋 Movements: {len(movement_plan['movements'])} actions")
                            
                            success = execute_movement_plan(movement_plan, esp32s3)
                            
                            if success:
                                # Update tracking variables
                                monitor_display_2_optimized.last_movement_plan_time = time.time()
                                
                                # Mark gate_exit as executed if this was the gate_exit situation
                                if situation == "gate_exit":
                                    monitor_display_2_optimized.gate_exit_executed = True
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
                            monitor_display_2_optimized.last_heartbeat_time = time.time()
                            print(f"💓 Heartbeat movement completed - next in {heartbeat_interval}s")
                    elif heartbeat_plan:
                        print("🎮 Would execute heartbeat movement (ESP32 disabled)")
                    else:
                        print("⚠️ Failed to generate heartbeat movement")
                
                # Show countdown to next movement plan
                if not should_get_movement_plan():
                    current_time = time.time()
                    if movement_execution_start_time > 0:
                        time_since_start = current_time - movement_execution_start_time
                        if time_since_start < movement_plan_delay:
                            remaining_delay = movement_plan_delay - time_since_start
                            print(f"⏱️ First movement plan in {remaining_delay:.1f} seconds...")
                        else:
                            time_since_last = current_time - (monitor_display_2_optimized.last_movement_plan_time if hasattr(monitor_display_2_optimized, 'last_movement_plan_time') else 0)
                            remaining_interval = movement_plan_interval - time_since_last
                            print(f"⏱️ Next movement plan in {remaining_interval:.1f} seconds...")
                    
                    # Show heartbeat countdown
                    if should_perform_heartbeat():
                        print(f"💓 Heartbeat movement ready")
                    else:
                        time_since_heartbeat = current_time - (monitor_display_2_optimized.last_heartbeat_time if hasattr(monitor_display_2_optimized, 'last_heartbeat_time') else 0)
                        remaining_heartbeat = heartbeat_interval - time_since_heartbeat
                        print(f"💓 Next heartbeat in {remaining_heartbeat:.1f} seconds...")
            else:
                print("🏰 AV Instance not active - Movement system is DISABLED")
                print("💡 To enable movement system, activate AV instance:")
                print("   python describe_image.py --test-av-instance")
            
            # Clean up screenshot after all uses are complete
            cleanup_screenshot(screenshot_path)
            
            print("\n" + "="*50)
            print("⏰ Waiting 33 seconds...")
            time.sleep(33)
            print()
            
    except KeyboardInterrupt:
        print("\n🛑 Monitoring stopped by user")

if __name__ == "__main__":
    # Check for --in-game flag to set AV instance as active from start
    if "--in-game" in sys.argv:
        print("🏰 --in-game flag detected: Setting AV instance as active from start")
        set_av_instance_state(True)
        print("🏰 AV Instance flag is now ACTIVE - script will execute actions immediately")
    
    monitor_display_2_optimized()
