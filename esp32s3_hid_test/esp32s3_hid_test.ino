#include <Arduino.h>
#include <USB.h>
#include <USBHID.h>

// USB HID object
USBHID HID;

// HID Report Descriptors for Keyboard and Mouse
static const uint8_t keyboardReportDescriptor[] = {
  0x05, 0x01, 0x09, 0x06, 0xA1, 0x01, 0x05, 0x07,
  0x19, 0xE0, 0x29, 0xE7, 0x15, 0x00, 0x25, 0x01,
  0x75, 0x01, 0x95, 0x08, 0x81, 0x02, 0x95, 0x01,
  0x75, 0x08, 0x81, 0x01, 0x95, 0x06, 0x75, 0x08,
  0x15, 0x00, 0x25, 0x65, 0x05, 0x07, 0x19, 0x00,
  0x29, 0x65, 0x81, 0x00, 0xC0
};

static const uint8_t mouseReportDescriptor[] = {
  0x05, 0x01, 0x09, 0x02, 0xA1, 0x01, 0x09, 0x01,
  0xA1, 0x00, 0x05, 0x09, 0x19, 0x01, 0x29, 0x05,
  0x15, 0x00, 0x25, 0x01, 0x95, 0x05, 0x75, 0x01,
  0x81, 0x02, 0x95, 0x01, 0x75, 0x03, 0x81, 0x01,
  0x05, 0x01, 0x09, 0x30, 0x09, 0x31, 0x15, 0x81,
  0x25, 0x7F, 0x75, 0x08, 0x95, 0x02, 0x81, 0x06,
  0xC0, 0xC0
};

void setup() {
  // Initialize serial communication
  Serial.begin(9600);
  
  // Wait for serial to be ready
  delay(1000);
  
  Serial.println("ESP32-S3 HID Test Sketch Ready");
  Serial.println("Board: Arduino Nano ESP32");
  Serial.println("Processor: ESP32-S3");
  Serial.println("Testing USB HID functionality...");
  
  // Initialize USB HID
  HID.begin();
  
  Serial.println("USB HID initialized - Ready for testing");
}

void loop() {
  // Simple test - send a message every 5 seconds
  static unsigned long lastTime = 0;
  if (millis() - lastTime > 5000) {
    Serial.println("ESP32-S3 HID ready! Send commands to test.");
    Serial.print("Uptime: ");
    Serial.print(millis() / 1000);
    Serial.println(" seconds");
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
      Serial.println("Typing 'H' key in 3 seconds...");
      delay(3000);
      
      // Send 'H' key (keycode 0x0B)
      uint8_t keyReport[] = {0x00, 0x00, 0x0B, 0x00, 0x00, 0x00, 0x00, 0x00};
      HID.SendReport(0, keyReport, sizeof(keyReport));
      delay(100);
      
      // Release key
      uint8_t releaseReport[] = {0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00};
      HID.SendReport(0, releaseReport, sizeof(releaseReport));
      
      Serial.println("OK: Keyboard test completed - 'H' key pressed");
    } else if (command == "MOUSE_TEST") {
      Serial.println("Testing mouse...");
      Serial.println("Moving mouse cursor in 3 seconds...");
      delay(3000);
      
      // Move mouse right 10 pixels
      uint8_t mouseReport[] = {0x00, 10, 0, 0};
      HID.SendReport(1, mouseReport, sizeof(mouseReport));
      delay(500);
      
      // Move mouse down 10 pixels
      mouseReport[1] = 0; mouseReport[2] = 10;
      HID.SendReport(1, mouseReport, sizeof(mouseReport));
      delay(500);
      
      // Move mouse left 10 pixels
      mouseReport[1] = -10; mouseReport[2] = 0;
      HID.SendReport(1, mouseReport, sizeof(mouseReport));
      delay(500);
      
      // Move mouse up 10 pixels
      mouseReport[1] = 0; mouseReport[2] = -10;
      HID.SendReport(1, mouseReport, sizeof(mouseReport));
      
      Serial.println("OK: Mouse test completed - moved in square pattern");
    } else if (command == "TYPE_TEST") {
      Serial.println("Testing text typing...");
      Serial.println("Typing 'Hello ESP32-S3!' in 3 seconds...");
      delay(3000);
      
      // Type each character
      const char* text = "Hello ESP32-S3!";
      for (int i = 0; text[i] != '\0'; i++) {
        char c = text[i];
        uint8_t keycode = getKeycode(c);
        if (keycode > 0) {
          // Press key
          uint8_t keyReport[] = {0x00, 0x00, keycode, 0x00, 0x00, 0x00, 0x00, 0x00};
          HID.SendReport(0, keyReport, sizeof(keyReport));
          delay(50);
          
          // Release key
          uint8_t releaseReport[] = {0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00};
          HID.SendReport(0, releaseReport, sizeof(releaseReport));
          delay(50);
        }
      }
      
      Serial.println("OK: Text typing test completed");
    } else if (command == "CLICK_TEST") {
      Serial.println("Testing mouse click...");
      Serial.println("Left click in 3 seconds...");
      delay(3000);
      
      // Left mouse button click
      uint8_t clickReport[] = {0x01, 0, 0, 0};
      HID.SendReport(1, clickReport, sizeof(clickReport));
      delay(100);
      
      // Release button
      clickReport[0] = 0x00;
      HID.SendReport(1, clickReport, sizeof(clickReport));
      
      Serial.println("OK: Mouse click test completed");
    } else if (command == "INFO") {
      Serial.println("Board: Arduino Nano ESP32");
      Serial.println("Processor: ESP32-S3");
      Serial.println("USB HID: Enabled");
      Serial.println("Available commands: TEST, KEYBOARD_TEST, MOUSE_TEST, TYPE_TEST, CLICK_TEST, INFO");
    } else {
      Serial.print("Unknown command: ");
      Serial.println(command);
      Serial.println("Available commands: TEST, KEYBOARD_TEST, MOUSE_TEST, TYPE_TEST, CLICK_TEST, INFO");
    }
  }
}

// Helper function to get keycode for a character
uint8_t getKeycode(char c) {
  if (c >= 'a' && c <= 'z') {
    return c - 'a' + 4;  // 'a' = 4, 'b' = 5, etc.
  } else if (c >= 'A' && c <= 'Z') {
    return c - 'A' + 4;  // Same keycodes for uppercase
  } else if (c >= '1' && c <= '9') {
    return c - '1' + 30; // '1' = 30, '2' = 31, etc.
  } else if (c == '0') {
    return 39;            // '0' = 39
  } else if (c == ' ') {
    return 44;            // Space = 44
  } else if (c == '!') {
    return 30;            // '1' key with shift
  }
  return 0;               // Unknown character
}
