#!/usr/bin/env python3
"""
Simple test to verify monitoring system works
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
    esp32s3
)

def test_simple_monitor():
    """Test basic monitoring functionality"""
    print("🧪 Simple Monitor Test")
    print("=" * 50)
    
    # Activate AV instance
    set_av_instance_state(True)
    print(f"✅ AV Instance Active: {is_av_instance_active()}")
    
    # Test movement planning
    print("\n🎯 Testing movement planning...")
    should_get_plan = should_get_movement_plan()
    print(f"Should get movement plan: {should_get_plan}")
    
    if should_get_plan:
        print("🎮 Getting movement plan...")
        movement_plan = get_movement_path_from_json("default")
        
        if movement_plan:
            print(f"✅ Plan loaded: {movement_plan['strategy']}")
            print(f"✅ Movements: {len(movement_plan['movements'])} actions")
            
            # Test execution
            if esp32s3.connected:
                print("🎮 Testing execution...")
                success = execute_movement_plan(movement_plan, esp32s3)
                print(f"Execution result: {success}")
            else:
                print("❌ ESP32 not connected")
        else:
            print("❌ Failed to load plan")
    
    # Deactivate
    set_av_instance_state(False)
    print(f"✅ AV Instance Active: {is_av_instance_active()}")
    
    print("\n" + "=" * 50)
    print("✅ Simple Monitor Test Completed!")

if __name__ == "__main__":
    test_simple_monitor()
