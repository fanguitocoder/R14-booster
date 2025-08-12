#!/usr/bin/env python3
"""
Simple WoW Movement Recorder
Records movements by sending commands to ESP32 and tracking the sequence
"""

import time
import json
import os
from datetime import datetime

class SimpleMovementRecorder:
    def __init__(self, esp32_controller):
        self.esp32 = esp32_controller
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
        
        if not self.esp32.connected:
            print("❌ ESP32 not connected")
            return False
        
        self.recording = True
        self.current_sequence = []
        self.start_time = time.time()
        
        print(f"🎬 Started recording movement sequence: {sequence_name}")
        print("🎮 Use the ESP32 controller to send movement commands")
        print("📝 Commands will be recorded with timestamps")
        print("⏹️ Type 'STOP' to stop recording")
        print("⏸️ Type 'PAUSE' to pause/resume recording")
        print()
        
        # Start the recording loop
        self._record_loop(sequence_name)
        
        return True
    
    def _record_loop(self, sequence_name):
        """Main recording loop"""
        paused = False
        
        while self.recording:
            try:
                # Get command from user
                command = input("🎮 Enter command (W/A/S/D/Q/E/R/F, STOP, PAUSE): ").strip().lower()
                
                if command == 'stop':
                    print("⏹️ Recording stopped")
                    break
                
                if command == 'pause':
                    paused = not paused
                    print("⏸️ Recording paused" if paused else "▶️ Recording resumed")
                    continue
                
                if paused:
                    print("⏸️ Recording is paused")
                    continue
                
                # Validate command
                valid_commands = ['w', 'a', 's', 'd', 'q', 'e', 'r', 'f', '1', '2', '3', '4', '5', '6', '7', '8', '9', '0']
                
                if command in valid_commands:
                    # Record the command
                    current_time = time.time() - self.start_time
                    self._record_action('key_press', command, current_time)
                    
                    # Execute the command via ESP32
                    print(f"🎮 Executing: {command}")
                    self.esp32.press_key(command)
                    
                    # Ask for duration
                    try:
                        duration = float(input(f"⏱️ How long to hold {command} (seconds)? "))
                        if duration > 0:
                            time.sleep(duration)
                            self.esp32.release_key(command)
                            
                            # Record the release
                            release_time = time.time() - self.start_time
                            self._record_action('key_release', command, release_time)
                            
                            print(f"✅ {command} held for {duration}s")
                        else:
                            # Just a tap
                            time.sleep(0.1)
                            self.esp32.release_key(command)
                            
                            # Record the release
                            release_time = time.time() - self.start_time
                            self._record_action('key_release', command, release_time)
                            
                            print(f"✅ {command} tapped")
                    except ValueError:
                        print("❌ Invalid duration, using 0.1s tap")
                        time.sleep(0.1)
                        self.esp32.release_key(command)
                        
                        # Record the release
                        release_time = time.time() - self.start_time
                        self._record_action('key_release', command, release_time)
                
                elif command == 'chat':
                    # Record a chat command
                    message = input("💬 Enter chat message: ")
                    if message:
                        current_time = time.time() - self.start_time
                        self._record_action('chat_command', message, current_time)
                        
                        # Execute via ESP32
                        self.esp32.send_chat_command(message)
                        print(f"✅ Chat command recorded: {message}")
                
                elif command == 'wait':
                    # Record a wait period
                    try:
                        wait_time = float(input("⏳ How long to wait (seconds)? "))
                        if wait_time > 0:
                            current_time = time.time() - self.start_time
                            self._record_action('wait', wait_time, current_time)
                            
                            print(f"⏳ Waiting {wait_time}s...")
                            time.sleep(wait_time)
                            print("✅ Wait completed")
                    except ValueError:
                        print("❌ Invalid wait time")
                
                else:
                    print(f"❌ Unknown command: {command}")
                    print("💡 Valid commands: W/A/S/D/Q/E/R/F, 1-0, CHAT, WAIT, STOP, PAUSE")
                
            except KeyboardInterrupt:
                print("\n⏹️ Recording interrupted by user")
                break
            except Exception as e:
                print(f"❌ Error: {e}")
        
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
        print(f"📝 Recorded: {action_type} {value} at {timestamp:.3f}s")
    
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
        
        print(f"\n💾 Movement sequence saved to: {filepath}")
        print(f"📊 Total actions recorded: {len(self.current_sequence)}")
        print(f"⏱️ Total duration: {sequence_data['total_duration']:.3f} seconds")
    
    def list_sequences(self):
        """List all available movement sequences"""
        if not os.path.exists(self.sequences_dir):
            print("📁 No movement sequences directory found")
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
        files = [f for f in os.listdir(self.sequences_dir) if f.endswith('.json')]
        
        for file in files:
            if file.startswith(sequence_name + '_'):
                filepath = os.path.join(self.sequences_dir, file)
                try:
                    with open(filepath, 'r') as f:
                        data = json.load(f)
                    
                    print(f"\n📋 Movement Sequence Preview: {data['name']}")
                    print(f"📅 Created: {data['created']}")
                    print(f"⏱️ Duration: {data['total_duration']:.3f} seconds")
                    print(f"🎯 Total Actions: {len(data['actions'])}")
                    print("\n📝 Action Breakdown:")
                    
                    for i, action in enumerate(data['actions']):
                        print(f"  {i+1:3d}. {action['timestamp']:6.3f}s - {action['type']}: {action['value']}")
                    
                    return True
                except Exception as e:
                    print(f"❌ Error reading {file}: {e}")
        
        print(f"❌ Sequence '{sequence_name}' not found")
        return False

def main():
    """Main function for the simple movement recorder"""
    print("🎮 Simple WoW Movement Recorder")
    print("=" * 40)
    print("This script records movements by sending commands to ESP32")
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
        
        def send_chat_command(self, message):
            print(f"🎮 [MOCK] Sending chat: {message}")
    
    # Use mock controller for testing
    mock_esp32 = MockESP32Controller()
    recorder = SimpleMovementRecorder(mock_esp32)
    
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
                recorder.start_recording(sequence_name)
            else:
                print("❌ Invalid sequence name")
        
        elif choice == '2':
            sequences = recorder.list_sequences()
            if sequences:
                print(f"\n📁 Found {len(sequences)} movement sequences:")
                for seq in sequences:
                    print(f"  📋 {seq['name']} ({seq['duration']:.1f}s, {seq['actions']} actions)")
            else:
                print("📁 No movement sequences found")
        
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
