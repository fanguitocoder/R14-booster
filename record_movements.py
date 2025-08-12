#!/usr/bin/env python3
"""
WoW Movement Recorder
Records actual gameplay movements and converts them to executable sequences
"""

import time
import json
import os
from datetime import datetime
import keyboard
# import mouse  # Not supported on macOS

class MovementRecorder:
    def __init__(self):
        self.recording = False
        self.current_sequence = []
        self.start_time = 0
        self.sequences_dir = "movement_sequences"
        
        # Create sequences directory if it doesn't exist
        if not os.path.exists(self.sequences_dir):
            os.makedirs(self.sequences_dir)
    
    def start_recording(self, sequence_name):
        """Start recording a new movement sequence"""
        if self.recording:
            print("⚠️ Already recording! Stop current recording first.")
            return False
        
        self.recording = True
        self.current_sequence = []
        self.start_time = time.time()
        
        print(f"🎬 Started recording movement sequence: {sequence_name}")
        print("🎮 Press keys and move mouse as you normally would in WoW")
        print("⏹️ Press 'ESC' to stop recording")
        print("⏸️ Press 'SPACE' to pause/resume recording")
        
        # Start the recording loop
        self._record_loop(sequence_name)
        
        return True
    
    def _record_loop(self, sequence_name):
        """Main recording loop"""
        paused = False
        
        while self.recording:
            current_time = time.time() - self.start_time
            
            # Check for control keys
            if keyboard.is_pressed('esc'):
                print("\n⏹️ Recording stopped by ESC key")
                break
            
            if keyboard.is_pressed('space'):
                if not paused:
                    paused = True
                    print("⏸️ Recording paused... Press SPACE again to resume")
                else:
                    paused = False
                    print("▶️ Recording resumed")
                time.sleep(0.5)  # Prevent multiple triggers
                continue
            
            if paused:
                time.sleep(0.1)
                continue
            
            # Record key presses
            for key in ['w', 'a', 's', 'd', 'q', 'e', 'r', 'f', '1', '2', '3', '4', '5', '6', '7', '8', '9', '0']:
                if keyboard.is_pressed(key):
                    self._record_action('key_press', key, current_time)
                    time.sleep(0.1)  # Prevent multiple recordings
            
            # Record key releases (when key is no longer pressed)
            for key in ['w', 'a', 's', 'd', 'q', 'e', 'r', 'f', '1', '2', '3', '4', '5', '6', '7', '8', '9', '0']:
                if not keyboard.is_pressed(key) and self._was_key_pressed(key):
                    self._record_action('key_release', key, current_time)
            
            # Mouse tracking not supported on macOS
            # Mouse movements would be recorded here if supported
            
            time.sleep(0.01)  # Small delay to prevent excessive CPU usage
        
        # Save the recorded sequence
        if self.current_sequence:
            self._save_sequence(sequence_name)
    
    def _record_action(self, action_type, value, timestamp):
        """Record a single action"""
        action = {
            'type': action_type,
            'value': value,
            'timestamp': round(timestamp, 3)
        }
        self.current_sequence.append(action)
        print(f"📝 {action_type}: {value} at {timestamp:.3f}s")
    
    def _was_key_pressed(self, key):
        """Check if a key was previously pressed (simple implementation)"""
        # This is a simplified check - in a real implementation you'd track key states
        return any(action['type'] == 'key_press' and action['value'] == key 
                  for action in self.current_sequence[-10:])  # Check last 10 actions
    
    def _save_sequence(self, sequence_name):
        """Save the recorded sequence to a JSON file"""
        filename = f"{sequence_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        filepath = os.path.join(self.sequences_dir, filename)
        
        sequence_data = {
            'name': sequence_name,
            'created': datetime.now().isoformat(),
            'total_duration': round(time.time() - self.start_time, 3),
            'actions': self.current_sequence
        }
        
        with open(filepath, 'w') as f:
            json.dump(sequence_data, f, indent=2)
        
        print(f"💾 Movement sequence saved to: {filepath}")
        print(f"📊 Total actions recorded: {len(self.current_sequence)}")
        print(f"⏱️ Total duration: {sequence_data['total_duration']:.3f} seconds")
    
    def list_sequences(self):
        """List all available movement sequences"""
        if not os.path.exists(self.sequences_dir):
            print("📁 No movement sequences directory found")
            return
        
        files = [f for f in os.listdir(self.sequences_dir) if f.endswith('.json')]
        
        if not files:
            print("📁 No movement sequences found")
            return
        
        print(f"📁 Found {len(files)} movement sequences:")
        for file in sorted(files):
            filepath = os.path.join(self.sequences_dir, file)
            try:
                with open(filepath, 'r') as f:
                    data = json.load(f)
                print(f"  📋 {data['name']} ({data['total_duration']:.1f}s, {len(data['actions'])} actions)")
            except:
                print(f"  📋 {file} (error reading)")
    
    def preview_sequence(self, sequence_name):
        """Preview a specific movement sequence"""
        files = [f for f in os.listdir(self.sequences_dir) if f.endswith('.json')]
        
        for file in files:
            filepath = os.path.join(self.sequences_dir, file)
            try:
                with open(filepath, 'r') as f:
                    data = json.load(f)
                if data['name'] == sequence_name:
                    print(f"📋 Movement Sequence: {data['name']}")
                    print(f"📅 Created: {data['created']}")
                    print(f"⏱️ Duration: {data['total_duration']:.3f} seconds")
                    print(f"🎯 Actions: {len(data['actions'])}")
                    print("\n📝 Action Breakdown:")
                    
                    for i, action in enumerate(data['actions']):
                        print(f"  {i+1:3d}. {action['timestamp']:6.3f}s - {action['type']}: {action['value']}")
                    
                    return
            except Exception as e:
                print(f"❌ Error reading {file}: {e}")
        
        print(f"❌ Sequence '{sequence_name}' not found")

def main():
    """Main function for the movement recorder"""
    recorder = MovementRecorder()
    
    print("🎮 WoW Movement Recorder")
    print("=" * 40)
    print("This script records your actual WoW movements for automation replay")
    print()
    
    while True:
        print("\nOptions:")
        print("  1. Record new movement sequence")
        print("  2. List existing sequences")
        print("  3. Preview a sequence")
        print("  4. Exit")
        
        choice = input("\nEnter your choice (1-4): ").strip()
        
        if choice == '1':
            sequence_name = input("Enter sequence name (e.g., 'gate_exit', 'path_to_flag'): ").strip()
            if sequence_name:
                print(f"\n🎬 Starting recording for: {sequence_name}")
                print("⚠️ IMPORTANT: Switch to WoW window NOW and get ready!")
                print("⏳ Starting in 5 seconds...")
                time.sleep(5)
                recorder.start_recording(sequence_name)
            else:
                print("❌ Invalid sequence name")
        
        elif choice == '2':
            recorder.list_sequences()
        
        elif choice == '3':
            sequence_name = input("Enter sequence name to preview: ").strip()
            if sequence_name:
                recorder.preview_sequence(sequence_name)
            else:
                print("❌ Invalid sequence name")
        
        elif choice == '4':
            print("👋 Goodbye!")
            break
        
        else:
            print("❌ Invalid choice. Please enter 1-4.")

if __name__ == "__main__":
    main()
