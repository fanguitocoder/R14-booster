#!/usr/bin/env python3
"""
Simple test script to test the movement system
This script manually sets the AV instance state and tests the movement system
"""

import sys
import os

# Add the current directory to Python path so we can import describe_image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from describe_image import (
    set_av_instance_state, 
    is_av_instance_active, 
    get_movement_path_from_json,
    execute_movement_plan,
    load_movement_paths
)

def test_movement_system():
    """Test the complete movement system"""
    print("🎮 Testing Complete Movement System")
    print("=" * 50)
    
    # Step 1: Check current state
    print("🔍 Step 1: Checking current state...")
    print(f"   AV Instance Active: {is_av_instance_active()}")
    
    # Step 2: Manually activate AV instance
    print("\n🔧 Step 2: Manually activating AV instance...")
    set_av_instance_state(True)
    print(f"   AV Instance Active: {is_av_instance_active()}")
    
    # Step 3: Load movement paths
    print("\n📁 Step 3: Loading movement paths...")
    paths = load_movement_paths()
    if paths:
        print(f"   ✅ Loaded {len(paths)} movement paths:")
        for situation in paths.keys():
            print(f"      - {situation}")
    else:
        print("   ❌ No movement paths loaded")
        return
    
    # Step 4: Test gate exit movement
    print("\n🚪 Step 4: Testing gate exit movement...")
    gate_plan = get_movement_path_from_json("gate_exit")
    if gate_plan:
        print(f"   ✅ Gate exit plan loaded: {gate_plan['strategy']}")
        print(f"   📋 Movements: {len(gate_plan['movements'])} actions")
        
        # Create mock ESP32 for testing
        class MockESP32Controller:
            def __init__(self):
                self.connected = True
            def press_key(self, key):
                print(f"      🎮 [MOCK] Pressing key: {key}")
            def release_key(self, key):
                print(f"      🎮 [MOCK] Releasing key: {key}")
            def send_chat_command(self, message):
                print(f"      🎮 [MOCK] Sending chat: {message}")
        
        mock_esp32 = MockESP32Controller()
        
        # Execute the movement plan
        print("   🎮 Executing gate exit movement (MOCK)...")
        execute_movement_plan(gate_plan, mock_esp32)
        print("   ✅ Gate exit movement completed")
    else:
        print("   ❌ Gate exit plan not found")
    
    # Step 5: Test other movements
    print("\n🎯 Step 5: Testing other movement types...")
    test_situations = ["flag_capture", "retreat", "positioning", "default"]
    
    for situation in test_situations:
        if situation in paths:
            plan = get_movement_path_from_json(situation)
            if plan:
                print(f"   ✅ {situation}: {plan['strategy']}")
                print(f"      Movements: {len(plan['movements'])} actions")
            else:
                print(f"   ❌ {situation}: Plan not found")
        else:
            print(f"   ❌ {situation}: Path not loaded")
    
    # Step 6: Deactivate AV instance
    print("\n🔧 Step 6: Deactivating AV instance...")
    set_av_instance_state(False)
    print(f"   AV Instance Active: {is_av_instance_active()}")
    
    print("\n" + "=" * 50)
    print("✅ Movement System Test Completed!")
    print("\n💡 To use this in the main system:")
    print("   1. Run: python describe_image.py --test-av-instance")
    print("   2. Then run the main monitoring: python describe_image.py")
    print("   3. The system will now detect you're in an AV instance")

if __name__ == "__main__":
    test_movement_system()
