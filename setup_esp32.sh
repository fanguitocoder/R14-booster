#!/bin/bash

echo "=== ESP32 Setup Helper Script ==="
echo "This script will help you set up your Arduino Nano ESP32"
echo ""

# Check if Arduino IDE is installed
if ! command -v arduino &> /dev/null; then
    echo "❌ Arduino IDE not found in PATH"
    echo "Please install Arduino IDE from https://www.arduino.cc/en/software"
    echo "Make sure to add it to your PATH"
    exit 1
fi

echo "✅ Arduino IDE found"

# Check if ESP32 board package is installed
echo ""
echo "Checking ESP32 board package..."
if arduino-cli board list | grep -q "esp32"; then
    echo "✅ ESP32 board package is installed"
else
    echo "❌ ESP32 board package not found"
    echo ""
    echo "To install ESP32 support:"
    echo "1. Open Arduino IDE"
    echo "2. Go to File > Preferences"
    echo "3. Add this URL to 'Additional Board Manager URLs':"
    echo "   https://raw.githubusercontent.com/espressif/arduino-esp32/gh-pages/package_esp32_index.json"
    echo "4. Restart Arduino IDE"
    echo "5. Go to Tools > Board > Boards Manager"
    echo "6. Search for 'ESP32' and install 'ESP32 by Espressif Systems'"
fi

# Check for connected Arduino devices
echo ""
echo "Checking for connected Arduino devices..."
if ls /dev/cu.usbserial* 2>/dev/null || ls /dev/cu.usbmodem* 2>/dev/null; then
    echo "✅ Found Arduino device(s):"
    ls /dev/cu.usbserial* 2>/dev/null | head -5
    ls /dev/cu.usbmodem* 2>/dev/null | head -5
else
    echo "❌ No Arduino devices found"
    echo "Make sure your Arduino Nano ESP32 is connected via USB"
fi

echo ""
echo "=== Next Steps ==="
echo "1. Follow the instructions in ARDUINO_SETUP.md"
echo "2. Start with simple_arduino_test.ino to test basic functionality"
echo "3. Once that works, try arduino_controller.ino"
echo "4. If you have issues, check ESP32_TROUBLESHOOTING.md"
echo ""
echo "Good luck with your ESP32 setup!"
