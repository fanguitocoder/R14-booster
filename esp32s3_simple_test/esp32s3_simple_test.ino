#include "USB.h"
#include "USBHIDKeyboard.h"

USBHIDKeyboard Keyboard;

// Simple test for ESP32-S3
void setup() {
  // Initialize serial communication
  Serial.begin(115200);
  
  // Wait for serial to be ready
  delay(1000);
  
  Serial.println("ESP32-S3 USB HID Keyboard Test Ready");
  Serial.println("Board: Arduino Nano ESP32");
  Serial.println("Processor: ESP32-S3");
  
  // Initialize USB and Keyboard
  USB.begin();
  delay(1000);  // Give USB time to initialize
  Keyboard.begin();
  delay(500);   // Give keyboard time to initialize
  
  Serial.println("USB HID Keyboard initialized - Ready for testing");
  Serial.println("Type 'TEST' to send 'H' key, 'HELLO' to type 'Hello World'");
}

void loop() {
  // Check for incoming serial commands
  if (Serial.available()) {
    String command = Serial.readStringUntil('\n');
    command.trim();
    
    if (command == "TEST") {
      Serial.println("Sending 'H' key in 3 seconds...");
      delay(3000);
      
      Keyboard.press('H');
      delay(100);
      Keyboard.release('H');
      
      Serial.println("Key 'H' sent!");
    } else if (command == "HELLO") {
      Serial.println("Typing 'Hello World' in 3 seconds...");
      delay(3000);
      
      Keyboard.print("Hello World");
      
      Serial.println("Text 'Hello World' typed!");
    } else if (command == "INFO") {
      Serial.println("Board: Arduino Nano ESP32");
      Serial.println("Processor: ESP32-S3");
      Serial.println("USB HID: Keyboard Enabled");
    } else if (command == "HELP") {
      Serial.println("Available commands:");
      Serial.println("  TEST - Send 'H' key");
      Serial.println("  HELLO - Type 'Hello World'");
      Serial.println("  INFO - Board information");
      Serial.println("  HELP - Show this help");
    } else {
      Serial.print("Unknown command: ");
      Serial.println(command);
      Serial.println("Type 'HELP' for available commands");
    }
  }
}
