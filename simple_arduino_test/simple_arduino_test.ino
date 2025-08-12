#include <Arduino.h>
#include <USB.h>
#include <USBHID.h>

// USB HID objects
USBHID HID;
USBHIDKeyboard Keyboard(HID);
USBHIDMouse Mouse(HID);

void setup() {
  // Initialize serial communication
  Serial.begin(9600);
  
  // Initialize USB HID
  HID.begin();
  Keyboard.begin();
  Mouse.begin();
  
  // Wait for serial to be ready
  delay(1000);
  
  Serial.println("ESP32 Test Sketch Ready");
  Serial.println("This sketch tests basic ESP32 functionality");
}

void loop() {
  // Simple test - send a message every 5 seconds
  static unsigned long lastTime = 0;
  if (millis() - lastTime > 5000) {
    Serial.println("ESP32 is working! Ready for commands.");
    lastTime = millis();
  }
  
  // Check for incoming serial commands
  if (Serial.available()) {
    String command = Serial.readStringUntil('\n');
    command.trim();
    
    if (command == "TEST") {
      Serial.println("OK: Basic test passed");
    } else if (command == "KEYBOARD_TEST") {
      Serial.println("Testing keyboard...");
      Keyboard.press('a');
      delay(100);
      Keyboard.release('a');
      Serial.println("OK: Keyboard test completed");
    } else if (command == "MOUSE_TEST") {
      Serial.println("Testing mouse...");
      Mouse.move(10, 0, 0);
      delay(100);
      Mouse.move(-10, 0, 0);
      Serial.println("OK: Mouse test completed");
    } else {
      Serial.print("Unknown command: ");
      Serial.println(command);
    }
  }
}
