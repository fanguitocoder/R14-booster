#!/usr/bin/env python3
"""
Test script to verify movement plan descriptions are displayed
"""

import sys
import os
import json

# Add the current directory to Python path so we can import describe_image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from describe_image import (
    get_movement_path_from_json,
    execute_movement_plan,
    esp32s3
)

def test_movement_descriptions():
    """Test that movement plan descriptions are displayed during execution"""
    print("🧪 Testing Movement Plan Descriptions")
    print("=" * 50)
    
    # Test gate_exit movement plan
    print("🎯 Testing gate_exit movement plan:")
    movement_plan = get_movement_path_from_json("gate_exit")
    
    if movement_plan:
        print(f"✅ Loaded movement plan successfully")
        print(f"🎮 Strategy: {movement_plan['strategy']}")
        print(f"📋 Movements: {len(movement_plan['movements'])}")
        
        # Show what descriptions will be displayed
        print("\n📋 Movement descriptions that will be shown:")
        for i, action in enumerate(movement_plan['movements']):
            description = action.get('description', 'No description')
            action_type = 'key' if 'key' in action else 'spell' if 'spell' in action else 'wait'
            print(f"  {i+1}. {action_type.upper()}: {description}")
        
        # Test execution (without ESP32 if not connected)
        print(f"\n🔌 ESP32 Connected: {esp32s3.connected}")
        if esp32s3.connected:
            print("🚀 Executing movement plan to show descriptions...")
            success = execute_movement_plan(movement_plan, esp32s3)
            print(f"✅ Execution result: {success}")
        else:
            print("⚠️ ESP32 not connected - descriptions will show but no execution")
            print("💡 Connect ESP32 to see full execution with descriptions")
    else:
        print("❌ Failed to load gate_exit movement plan")
    
    print("\n" + "=" * 50)
    print("✅ Description Test Completed!")

if __name__ == "__main__":
    test_movement_descriptions()
