# ESP32 Library Installation Troubleshooting Guide

If you're having trouble installing the ESP32 libraries in Arduino IDE, follow this step-by-step guide.

## Common Issues and Solutions

### Issue 1: "ESP32" doesn't appear in Boards Manager

**Symptoms:**
- Can't find ESP32 in Boards Manager
- Search returns no results

**Solution:**
1. Go to **File > Preferences**
2. In "Additional Board Manager URLs", add this URL:
   ```
   https://raw.githubusercontent.com/espressif/arduino-esp32/gh-pages/package_esp32_index.json
   ```
3. Click OK
4. **Restart Arduino IDE completely**
5. Go to **Tools > Board > Boards Manager**
6. Search for "ESP32"
7. Install "ESP32 by Espressif Systems"

### Issue 2: Installation fails or hangs

**Symptoms:**
- Installation progress bar stops
- "Installation failed" error
- Arduino IDE becomes unresponsive

**Solutions:**
1. **Check your internet connection**
2. **Close Arduino IDE completely**
3. **Clear Arduino IDE cache:**
   - Go to **File > Preferences**
   - Click "Settings" button
   - Find the cache folder path
   - Delete the contents of that folder
4. **Restart Arduino IDE**
5. **Try installing again**

### Issue 3: "Board not found" after installation

**Symptoms:**
- ESP32 package installed but boards don't appear
- Can't select ESP32 boards

**Solution:**
1. Go to **Tools > Board**
2. Look for "ESP32 Arduino" section
3. Select "Arduino Nano ESP32" (not "ESP32 Dev Module")
4. If you don't see it, restart Arduino IDE

### Issue 4: USB-HID-ESP32 library not found

**Symptoms:**
- Can't find USB-HID-ESP32 in Library Manager
- Compilation errors about missing USBHID.h

**Solutions:**
1. **Method 1 - Library Manager:**
   - Go to **Tools > Manage Libraries**
   - Search for "USB HID ESP32"
   - Install "USB-HID-ESP32" by Espressif

2. **Method 2 - Manual Installation:**
   - Download from: https://github.com/espressif/arduino-esp32/tree/master/libraries/USB
   - Extract to your Arduino libraries folder
   - Restart Arduino IDE

3. **Method 3 - Alternative Library:**
   - Search for "ESP32 USB HID" in Library Manager
   - Install any compatible ESP32 USB HID library

### Issue 5: Compilation errors

**Common Errors and Fixes:**

**Error: "USBHID.h: No such file or directory"**
- Make sure you have the ESP32 board selected
- Install the USB-HID-ESP32 library
- Check that you're using the correct board

**Error: "Mouse.h: No such file or directory"**
- This is expected on ESP32 - use the updated code I provided
- ESP32 doesn't support standard Arduino Mouse.h

**Error: "Keyboard.h: No such file or directory"**
- This is expected on ESP32 - use the updated code I provided
- ESP32 doesn't support standard Arduino Keyboard.h

## Step-by-Step Complete Installation

### Step 1: Fresh Arduino IDE Installation
1. Download Arduino IDE 2.x from arduino.cc
2. Install and open Arduino IDE
3. Go to **File > Preferences**
4. Add the ESP32 board manager URL
5. Restart Arduino IDE

### Step 2: Install ESP32 Core
1. Go to **Tools > Board > Boards Manager**
2. Search for "ESP32"
3. Install "ESP32 by Espressif Systems"
4. Wait for completion (may take 10+ minutes)

### Step 3: Install Required Libraries
1. Go to **Tools > Manage Libraries**
2. Install these libraries:
   - USB-HID-ESP32
   - Arduino_ESP32_OTA
   - WiFi (should be included with ESP32 core)

### Step 4: Configure Board
1. Connect your Arduino Nano ESP32
2. Go to **Tools > Board > ESP32 Arduino > Arduino Nano ESP32**
3. Set USB Mode to "Hardware CDC and JTAG"
4. Set other options as specified in ARDUINO_SETUP.md

### Step 5: Test Basic Functionality
1. Upload the `simple_arduino_test.ino` sketch first
2. Open Serial Monitor (Tools > Serial Monitor)
3. Set baud rate to 9600
4. You should see "ESP32 Test Sketch Ready"
5. Type "TEST" and press Enter
6. You should see "OK: Basic test passed"

## Alternative Solutions

### If ESP32 USB HID Still Doesn't Work

**Option 1: Use Arduino Leonardo/Micro**
- These boards have native USB HID support
- Use the original `Mouse.h` and `Keyboard.h` code
- More reliable for HID applications

**Option 2: Use ESP32 with Different Approach**
- Use ESP32 for WiFi/Bluetooth communication
- Send commands to a computer program
- Use Python libraries like `pyautogui` for actual HID control

**Option 3: Use Different ESP32 Board**
- Try ESP32-S2 or ESP32-S3 boards
- These have better USB support than the original ESP32

## Verification Steps

After installation, verify everything works:

1. **Board Selection:**
   - Tools > Board should show "Arduino Nano ESP32"

2. **Port Detection:**
   - Tools > Port should show your connected device
   - On macOS: `/dev/cu.usbserial-*` or `/dev/cu.usbmodem*`

3. **Basic Compilation:**
   - Open `simple_arduino_test.ino`
   - Click Verify (✓) - should compile without errors

4. **Upload Test:**
   - Click Upload (→) - should upload successfully
   - Look for "Upload complete" message

5. **Serial Communication:**
   - Open Serial Monitor
   - Set baud rate to 9600
   - Should see ESP32 messages

## Getting Help

If you're still having issues:

1. **Check Arduino IDE version** - Use 2.x, not 1.x
2. **Check your ESP32 board model** - Make sure it's actually a Nano ESP32
3. **Try a different USB cable** - Some cables are power-only
4. **Check your computer's USB ports** - Try different ports
5. **Look for error messages** in Arduino IDE's output panel
6. **Check the Arduino forum** for ESP32-specific issues

## Success Indicators

You'll know everything is working when:
- ✅ ESP32 board appears in board selection
- ✅ Sketch compiles without errors
- ✅ Sketch uploads successfully
- ✅ Serial monitor shows ESP32 messages
- ✅ Basic commands like "TEST" work
- ✅ Keyboard and mouse functions respond
