#!/usr/bin/env python3
"""
WoW Movement Player
Loads and executes recorded movement sequences via ESP32 controller
"""

import json
import os
import time
from datetime import datetime

class MovementPlayer:
    def __init__(self, esp32_controller):
        self.esp32 = esp32_controller
        self.sequences_dir = "movement_sequences"
        self.current_sequence = None
        
    def load_sequence(self, sequence_name):
        """Load a movement sequence from file"""
        if not os.path.exists(self.sequences_dir):
            print(f"❌ Sequences directory not found: {self.sequences_dir}")
            return False
        
        # Find the sequence file
        files = [f for f in os.listdir(self.sequences_dir) if f.endswith('.json')]
        sequence_file = None
        
        for file in files:
            if file.startswith(sequence_name + '_'):
                sequence_file = file
                break
        
        if not sequence_file:
            print(f"❌ Sequence '{sequence_name}' not found")
            return False
        
        filepath = os.path.join(self.sequences_dir, sequence_file)
        
        try:
            with open(filepath, 'r') as f:
                self.current_sequence = json.load(f)
            
            print(f"📋 Loaded sequence: {self.current_sequence['name']}")
            print(f"⏱️ Duration: {self.current_sequence['total_duration']:.3f} seconds")
            print(f"🎯 Actions: {len(self.current_sequence['actions'])}")
            return True
            
        except Exception as e:
            print(f"❌ Error loading sequence: {e}")
            return False
    
    def execute_sequence(self, sequence_name=None):
        """Execute a movement sequence"""
        if sequence_name and not self.load_sequence(sequence_name):
            return False
        
        if not self.current_sequence:
            print("❌ No sequence loaded")
            return False
        
        if not self.esp32.connected:
            print("❌ ESP32 not connected")
            return False
        
        print(f"🎮 Executing movement sequence: {self.current_sequence['name']}")
        print(f"⏱️ Total duration: {self.current_sequence['total_duration']:.3f} seconds")
        print("🎯 Starting execution in 3 seconds...")
        time.sleep(3)
        
        start_time = time.time()
        last_timestamp = 0
        
        try:
            for i, action in enumerate(self.current_sequence['actions']):
                # Wait for the correct timing
                current_time = time.time() - start_time
                action_time = action['timestamp']
                
                if current_time < action_time:
                    wait_time = action_time - current_time
                    time.sleep(wait_time)
                
                # Execute the action
                self._execute_action(action)
                
                # Progress indicator
                progress = (i + 1) / len(self.current_sequence['actions']) * 100
                print(f"📊 Progress: {progress:.1f}% ({i+1}/{len(self.current_sequence['actions'])})")
            
            print("✅ Movement sequence completed successfully!")
            return True
            
        except KeyboardInterrupt:
            print("\n⏹️ Movement sequence interrupted by user")
            return False
        except Exception as e:
            print(f"❌ Error executing movement sequence: {e}")
            return False
    
    def _execute_action(self, action):
        """Execute a single action"""
        action_type = action['type']
        value = action['value']
        timestamp = action['timestamp']
        
        print(f"🎯 {timestamp:6.3f}s - {action_type}: {value}")
        
        try:
            if action_type == 'key_press':
                self.esp32.press_key(value)
            elif action_type == 'key_release':
                self.esp32.release_key(value)
            elif action_type == 'mouse_click':
                # For now, we'll skip mouse actions as they're not supported by ESP32
                print(f"⚠️ Mouse actions not supported by ESP32, skipping: {action_type}")
            else:
                print(f"⚠️ Unknown action type: {action_type}")
                
        except Exception as e:
            print(f"❌ Error executing action {action_type}: {value} - {e}")
    
    def list_available_sequences(self):
        """List all available movement sequences"""
        if not os.path.exists(self.sequences_dir):
            print(f"📁 No sequences directory found: {self.sequences_dir}")
            return []
        
        files = [f for f in os.listdir(self.sequences_dir) if f.endswith('.json')]
        sequences = []
        
        for file in files:
            try:
                filepath = os.path.join(self.sequences_dir, file)
                with open(filepath, 'r') as f:
                    data = json.load(f)
                sequences.append({
                    'name': data['name'],
                    'duration': data['total_duration'],
                    'actions': len(data['actions']),
                    'created': data['created']
                })
            except:
                continue
        
        return sequences
    
    def preview_sequence(self, sequence_name):
        """Preview a movement sequence without executing it"""
        if not self.load_sequence(sequence_name):
            return False
        
        print(f"\n📋 Movement Sequence Preview: {self.current_sequence['name']}")
        print(f"📅 Created: {self.current_sequence['created']}")
        print(f"⏱️ Duration: {self.current_sequence['total_duration']:.3f} seconds")
        print(f"🎯 Total Actions: {len(self.current_sequence['actions'])}")
        print("\n📝 Action Breakdown:")
        
        for i, action in enumerate(self.current_sequence['actions']):
            print(f"  {i+1:3d}. {action['timestamp']:6.3f}s - {action['type']}: {action['value']}")
        
        return True

def main():
    """Main function for testing the movement player"""
    print("🎮 WoW Movement Player")
    print("=" * 40)
    print("This script loads and executes recorded movement sequences")
    print("Note: Requires ESP32 controller to be connected")
    print()
    
    # For testing without ESP32, we'll create a mock controller
    class MockESP32Controller:
        def __init__(self):
            self.connected = True
        
        def press_key(self, key):
            print(f"🎮 [MOCK] Pressing key: {key}")
        
        def release_key(self, key):
            print(f"🎮 [MOCK] Releasing key: {key}")
    
    # Use mock controller for testing
    mock_esp32 = MockESP32Controller()
    player = MovementPlayer(mock_esp32)
    
    while True:
        print("\nOptions:")
        print("  1. List available sequences")
        print("  2. Preview a sequence")
        print("  3. Execute a sequence (MOCK)")
        print("  4. Exit")
        
        choice = input("\nEnter your choice (1-4): ").strip()
        
        if choice == '1':
            sequences = player.list_available_sequences()
            if sequences:
                print(f"\n📁 Found {len(sequences)} movement sequences:")
                for seq in sequences:
                    print(f"  📋 {seq['name']} ({seq['duration']:.1f}s, {seq['actions']} actions)")
            else:
                print("📁 No movement sequences found")
        
        elif choice == '2':
            sequence_name = input("Enter sequence name to preview: ").strip()
            if sequence_name:
                player.preview_sequence(sequence_name)
            else:
                print("❌ Invalid sequence name")
        
        elif choice == '3':
            sequence_name = input("Enter sequence name to execute: ").strip()
            if sequence_name:
                print("🎮 Executing in MOCK mode (no actual ESP32 commands)")
                player.execute_sequence(sequence_name)
            else:
                print("❌ Invalid sequence name")
        
        elif choice == '4':
            print("👋 Goodbye!")
            break
        
        else:
            print("❌ Invalid choice. Please enter 1-4.")

if __name__ == "__main__":
    main()
