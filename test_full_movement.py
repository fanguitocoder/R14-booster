#!/usr/bin/env python3
"""
Test full movement execution flow
"""

import sys
import os
import time

# Add the current directory to Python path so we can import describe_image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from describe_image import (
    set_av_instance_state,
    is_av_instance_active,
    should_get_movement_plan,
    get_movement_path_from_json,
    execute_movement_plan,
    esp32s3,
    movement_execution_start_time,
    last_movement_plan_time,
    movement_plan_delay,
    movement_plan_interval
)

def test_full_movement():
    """Test the complete movement execution flow"""
    print("🎮 Full Movement Execution Test")
    print("=" * 50)
    
    # Step 1: Check ESP32 connection
    print("🔌 Step 1: Checking ESP32 connection...")
    print(f"   ESP32 connected: {esp32s3.connected}")
    if not esp32s3.connected:
        print("   🔌 Attempting to connect...")
        esp32s3.connect_to_esp32()
        print(f"   ESP32 connected after attempt: {esp32s3.connected}")
    
    # Step 2: Activate AV instance
    print("\n🔧 Step 2: Activating AV instance...")
    set_av_instance_state(True)
    print(f"   AV Instance Active: {is_av_instance_active()}")
    print(f"   Movement execution start time: {movement_execution_start_time}")
    
    # Step 3: Wait for movement plan to be ready
    print("\n⏱️ Step 3: Waiting for movement plan to be ready...")
    start_wait = time.time()
    max_wait = 20  # Wait up to 20 seconds
    
    while time.time() - start_wait < max_wait:
        current_time = time.time()
        time_since_start = current_time - movement_execution_start_time
        should_get_plan = should_get_movement_plan()
        
        print(f"   Time since start: {time_since_start:.1f}s")
        print(f"   Should get movement plan: {should_get_plan}")
        
        if should_get_plan:
            print("   ✅ Movement plan is ready!")
            break
        
        if time_since_start < movement_plan_delay:
            remaining = movement_plan_delay - time_since_start
            print(f"   ⏳ Still in delay period, {remaining:.1f}s remaining")
        else:
            print(f"   ⏳ Delay passed, waiting for interval")
        
        time.sleep(2)
    
    # Step 4: Execute movement plan
    if should_get_plan:
        print("\n🎮 Step 4: Executing movement plan...")
        
        # Get gate_exit plan
        movement_plan = get_movement_path_from_json("gate_exit")
        if movement_plan:
            print(f"   📋 Plan loaded: {movement_plan['strategy']}")
            print(f"   📋 Movements: {len(movement_plan['movements'])} actions")
            
            if esp32s3.connected:
                print("   🎮 Executing with REAL ESP32...")
                try:
                    success = execute_movement_plan(movement_plan, esp32s3)
                    if success:
                        print("   ✅ Movement plan executed successfully!")
                    else:
                        print("   ❌ Movement plan execution failed!")
                except Exception as e:
                    print(f"   ❌ Error executing movement plan: {e}")
                    import traceback
                    traceback.print_exc()
            else:
                print("   ❌ ESP32 not connected")
        else:
            print("   ❌ Failed to load movement plan")
    else:
        print("   ❌ Movement plan not ready after waiting")
    
    # Step 5: Deactivate AV instance
    print("\n🔧 Step 5: Deactivating AV instance...")
    set_av_instance_state(False)
    print(f"   AV Instance Active: {is_av_instance_active()}")
    
    print("\n" + "=" * 50)
    print("✅ Full Movement Execution Test Completed!")

if __name__ == "__main__":
    test_full_movement()
