#!/usr/bin/env python3
"""
Simple Serial Monitor
Shows what the Arduino is outputting
"""

import serial
import time

def monitor_arduino():
    """Monitor Arduino serial output"""
    
    try:
        # Connect to Arduino
        ser = serial.Serial('/dev/cu.usbmodem48CA432E0D842', 9600, timeout=1)
        print("✅ Connected to Arduino")
        print("Monitoring serial output... (Press Ctrl+C to stop)")
        print("-" * 50)
        
        # Monitor for output
        while True:
            if ser.in_waiting > 0:
                try:
                    line = ser.readline().decode('utf-8').strip()
                    if line:
                        print(f"Arduino: {line}")
                except UnicodeDecodeError:
                    # Skip invalid characters
                    pass
            
            time.sleep(0.1)
            
    except KeyboardInterrupt:
        print("\n\nStopping monitor...")
    except Exception as e:
        print(f"Error: {e}")
    finally:
        if 'ser' in locals():
            ser.close()
            print("Connection closed.")

if __name__ == "__main__":
    monitor_arduino()
