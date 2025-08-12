# Arduino Nano ESP32 Setup Guide

This guide will help you set up the Arduino Nano ESP32 to work with the R14 Booster project.

## Prerequisites

1. **Arduino IDE** - Download from [arduino.cc](https://www.arduino.cc/en/software)
2. **Arduino Nano ESP32** - Your physical Arduino board
3. **USB Type-C cable** - To connect Arduino to your Mac

## Step 1: Install Arduino IDE

1. Download and install Arduino IDE for macOS
2. Open Arduino IDE
3. Go to **File > Preferences**
4. Add this URL to "Additional Board Manager URLs":
   ```
   https://raw.githubusercontent.com/espressif/arduino-esp32/gh-pages/package_esp32_index.json
   ```
5. Click OK and restart Arduino IDE

## Step 2: Install ESP32 Board Package

1. Go to **Tools > Board > Boards Manager**
2. Search for "ESP32" and install the "ESP32 by Espressif Systems" board package
3. Wait for the installation to complete (this may take several minutes)

## Step 3: Install Required Libraries

1. Go to **Tools > Manage Libraries**
2. Search for and install these libraries:
   - **USB-HID-ESP32** by Espressif Systems
   - **Arduino_ESP32_OTA** (if not already included)

## Step 4: Configure Board Settings

1. Connect your Arduino Nano ESP32 via USB
2. In Arduino IDE, go to **Tools > Board** and select **"Arduino Nano ESP32"**
3. Set the following options:
   - **USB Mode**: "Hardware CDC and JTAG"
   - **USB DFU On Boot**: "Enabled"
   - **Upload Speed**: 115200
   - **CPU Frequency**: 240MHz (WiFi/BT)
   - **Flash Frequency**: 80MHz
   - **Flash Mode**: QIO
   - **Flash Size**: 4MB (32Mb)
   - **Partition Scheme**: Default 4MB with spiffs (1.2MB APP/1.5MB SPIFFS)
   - **Core Debug Level**: None
   - **PSRAM**: Disabled

## Step 5: Upload the Sketch

1. Open `arduino_controller.ino` in Arduino IDE
2. Click the **Upload** button (→) or press **Ctrl+U** (Cmd+U on Mac)
3. Wait for the upload to complete
4. You should see "Upload complete" in the status bar

## Step 6: Test the Connection

1. Open Terminal in your project directory
2. Run the test script:
   ```bash
   python test_arduino_integration.py
   ```
3. You should see successful connection messages

## Step 7: Run the Main Script

Once the Arduino is working, you can run the main script:

```bash
# Take a screenshot and analyze with Arduino execution
python describe_image.py

# Monitor display 2 continuously
python describe_image.py --monitor

# Test without Arduino execution
python describe_image.py --no-arduino

# Save screenshots for debugging
python describe_image.py --save-screenshots
```

## Troubleshooting

### "No Arduino port found"
- Make sure Arduino is connected via USB
- Check if Arduino IDE is using the port (close Arduino IDE)
- Try unplugging and reconnecting the Arduino
- On macOS, the port should appear as `/dev/cu.usbserial-*` or `/dev/cu.usbmodem*`

### "Serial connection error"
- Check if the correct board is selected in Arduino IDE
- Verify the sketch uploaded successfully
- Try a different USB cable
- Make sure you selected "Arduino Nano ESP32" not "ESP32 Dev Module"

### "Permission denied" errors
- On macOS, you might need to grant permission to Terminal
- Go to **System Preferences > Security & Privacy > Privacy > Full Disk Access**
- Add Terminal to the list

### Arduino not responding
- Press the reset button on the Arduino
- Check the serial monitor in Arduino IDE to see if it's receiving commands
- Verify the baud rate is set to 9600
- Make sure USB Mode is set to "Hardware CDC and JTAG"

### ESP32 library installation issues
- Make sure you have the correct board manager URL added
- Try restarting Arduino IDE after adding the URL
- Check your internet connection
- Clear Arduino IDE cache: **File > Preferences > Settings** and delete the cache folder

## How It Works

The Arduino Nano ESP32 acts as a bridge between your Python script and WoW Classic:

1. **Python script** takes a screenshot and analyzes it with GPT
2. **GPT identifies buttons** and their locations
3. **Python sends commands** to Arduino via serial communication
4. **Arduino executes actions** using ESP32 USB HID capabilities:
   - `KEY_PRESS:enter` - Presses Enter key
   - `TYPE_TEXT:/click ButtonName` - Types WoW commands
   - `MOUSE_CLICK:x,y` - Clicks at specific coordinates

## Supported Commands

- `TEST` - Basic connectivity test
- `KEY_PRESS:key` - Press a key (enter, escape, space, tab, arrows, etc.)
- `TYPE_TEXT:text` - Type text character by character
- `MOUSE_CLICK:x,y` - Click at specific coordinates

## Safety Notes

⚠️ **Important**: The Arduino will send keyboard and mouse commands to whatever application is currently active. Make sure WoW Classic is the active window when running the script.

## Next Steps

Once everything is working:
1. Test with a simple screenshot: `python describe_image.py images/test.png`
2. Try the monitor mode: `python describe_image.py --monitor`
3. Customize button mappings in `describe_image.py`
4. Adjust timing delays if needed

## Alternative: If USB HID Still Doesn't Work

If you continue to have issues with USB HID on the Nano ESP32, you can use a different approach:

1. **Use a regular Arduino Leonardo/Micro** (which has native USB HID support)
2. **Use the original code** with `Mouse.h` and `Keyboard.h`
3. **Configure as "Arduino Leonardo"** in the board settings

The Leonardo/Micro boards are specifically designed for HID applications and will work more reliably for keyboard/mouse control.
