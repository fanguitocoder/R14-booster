#!/usr/bin/env python3
"""
Force movement test - bypass GPT detection and test movement system directly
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
    should_perform_heartbeat,
    get_movement_path_from_json,
    execute_movement_plan,
    esp32s3,
    last_movement_plan_time,
    movement_execution_start_time,
    gate_exit_executed
)

def force_movement_test():
    """Force the movement system to run"""
    print("🎮 Force Movement Test")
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
    
    # Step 3: Force movement execution start time
    print("\n⏱️ Step 3: Forcing movement execution timing...")
    import time
    current_time = time.time()
    
    # Set movement execution start time to 20 seconds ago (past the 15s delay)
    global movement_execution_start_time
    movement_execution_start_time = current_time - 20
    print(f"   Set movement_execution_start_time to: {movement_execution_start_time}")
    print(f"   Current time: {current_time}")
    print(f"   Time since start: {current_time - movement_execution_start_time:.1f}s")
    
    # Step 4: Test movement plan timing
    print("\n🔍 Step 4: Testing movement plan timing...")
    should_get_plan = should_get_movement_plan()
    print(f"   Should get movement plan: {should_get_plan}")
    
    if should_get_plan:
        print("   ✅ Movement plan is ready!")
        
        # Step 5: Execute movement plan
        print("\n🎮 Step 5: Executing movement plan...")
        movement_plan = get_movement_path_from_json("gate_exit")
        if movement_plan:
            print(f"   📋 Plan loaded: {movement_plan['strategy']}")
            print(f"   📋 Movements: {len(movement_plan['movements'])} actions")
            
            if esp32s3.connected:
                print("   🎮 Executing with REAL ESP32...")
                try:
                    execute_movement_plan(movement_plan, esp32s3)
                    print("   ✅ Movement plan executed successfully!")
                except Exception as e:
                    print(f"   ❌ Error executing movement plan: {e}")
            else:
                print("   ❌ ESP32 not connected")
        else:
            print("   ❌ Failed to load movement plan")
    else:
        print("   ❌ Movement plan not ready")
        
        # Debug the timing logic
        print("\n🔍 Debugging timing logic...")
        current_time = time.time()
        time_since_start = current_time - movement_execution_start_time
        print(f"   Current time: {current_time}")
        print(f"   Movement execution start time: {movement_execution_start_time}")
        print(f"   Time since start: {time_since_start:.1f}s")
        print(f"   Movement plan delay: 15s")
        print(f"   Passed delay period: {time_since_start >= 15}")
        
        if time_since_start >= 15:
            print(f"   ✅ Delay period passed")
            print(f"   Last movement plan time: {last_movement_plan_time}")
            print(f"   Movement plan interval: 60s")
            if last_movement_plan_time == 0:
                print("   ✅ First movement plan ready")
            else:
                time_since_last = current_time - last_movement_plan_time
                print(f"   Time since last plan: {time_since_last:.1f}s")
                print(f"   Ready for new plan: {time_since_last >= 60}")
    
    # Step 6: Test heartbeat
    print("\n💓 Step 6: Testing heartbeat...")
    should_heartbeat = should_perform_heartbeat()
    print(f"   Should perform heartbeat: {should_heartbeat}")
    
    if should_heartbeat:
        print("   ✅ Heartbeat ready!")
        heartbeat_plan = get_movement_path_from_json("default")
        if heartbeat_plan and esp32s3.connected:
            print("   🎮 Executing heartbeat...")
            try:
                execute_movement_plan(heartbeat_plan, esp32s3)
                print("   ✅ Heartbeat executed!")
            except Exception as e:
                print(f"   ❌ Error executing heartbeat: {e}")
    
    # Step 7: Deactivate AV instance
    print("\n🔧 Step 7: Deactivating AV instance...")
    set_av_instance_state(False)
    print(f"   AV Instance Active: {is_av_instance_active()}")
    
    print("\n" + "=" * 50)
    print("✅ Force Movement Test Completed!")

if __name__ == "__main__":
    force_movement_test()
