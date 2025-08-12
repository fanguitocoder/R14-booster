#!/usr/bin/env python3
"""
Test movement planning logic without ESP32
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
    movement_execution_start_time,
    last_movement_plan_time,
    movement_plan_delay,
    movement_plan_interval
)

def test_movement_logic():
    """Test movement planning logic without ESP32"""
    print("🧠 Movement Logic Test")
    print("=" * 50)
    
    # Step 1: Check initial state
    print("🔍 Step 1: Initial state")
    print(f"   AV Instance Active: {is_av_instance_active()}")
    print(f"   Movement execution start time: {movement_execution_start_time}")
    print(f"   Last movement plan time: {last_movement_plan_time}")
    print(f"   Movement plan delay: {movement_plan_delay}s")
    print(f"   Movement plan interval: {movement_plan_interval}s")
    
    # Step 2: Activate AV instance
    print("\n🔧 Step 2: Activating AV instance...")
    set_av_instance_state(True)
    print(f"   AV Instance Active: {is_av_instance_active()}")
    print(f"   Movement execution start time: {movement_execution_start_time}")
    
    # Step 3: Test movement plan timing
    print("\n⏱️ Step 3: Testing movement plan timing...")
    for i in range(10):
        current_time = time.time()
        time_since_start = current_time - movement_execution_start_time
        should_get_plan = should_get_movement_plan()
        
        print(f"   Iteration {i+1}:")
        print(f"     Current time: {current_time}")
        print(f"     Time since start: {time_since_start:.1f}s")
        print(f"     Should get movement plan: {should_get_plan}")
        
        if should_get_plan:
            print("     ✅ Movement plan is ready!")
            break
        
        # Wait 2 seconds between checks
        time.sleep(2)
    
    # Step 4: Test movement plan loading
    print("\n📋 Step 4: Testing movement plan loading...")
    test_situations = ["gate_exit", "default", "positioning", "flag_capture", "retreat"]
    
    for situation in test_situations:
        print(f"\n   Testing situation: {situation}")
        movement_plan = get_movement_path_from_json(situation)
        
        if movement_plan:
            print(f"     ✅ Plan loaded successfully")
            print(f"     Strategy: {movement_plan['strategy']}")
            print(f"     Movements: {len(movement_plan['movements'])} actions")
            
            # Show first few movements
            for i, movement in enumerate(movement_plan['movements'][:3]):
                print(f"       {i+1}. {movement}")
        else:
            print(f"     ❌ Failed to load plan")
    
    # Step 5: Deactivate AV instance
    print("\n🔧 Step 5: Deactivating AV instance...")
    set_av_instance_state(False)
    print(f"   AV Instance Active: {is_av_instance_active()}")
    
    print("\n" + "=" * 50)
    print("✅ Movement Logic Test Completed!")

if __name__ == "__main__":
    test_movement_logic()
