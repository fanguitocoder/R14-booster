#include "USB.h"
#include "USBHIDKeyboard.h"

USBHIDKeyboard Keyboard;

// Command buffer
String inputString = "";
boolean stringComplete = false;

// Movement state tracking
bool isMoving = false;
unsigned long lastMovementTime = 0;

// Simple test for ESP32-S3
void setup() {
  // Initialize serial communication
  Serial.begin(115200);
  
  // Wait for serial to be ready
  delay(1000);
  
  Serial.println("ESP32-S3 WoW Automation Controller Ready");
  Serial.println("Board: Arduino Nano ESP32");
  Serial.println("Processor: ESP32-S3");
  
  // Initialize USB and Keyboard
  USB.begin();
  delay(1000);  // Give USB time to initialize
  Keyboard.begin();
  delay(500);   // Give keyboard time to initialize
  
  Serial.println("USB HID Keyboard initialized - Ready for WoW automation");
  Serial.println("Available commands:");
  Serial.println("  TEST - Test connection");
  Serial.println("  MOVE:W/A/S/D - Movement keys");
  Serial.println("  HOLD:W/A/S/D - Hold movement key");
  Serial.println("  RELEASE:W/A/S/D - Release movement key");
  Serial.println("  CHAT:message - Send chat command");
  Serial.println("  TRINKET - Activate trinket slot 13");
  Serial.println("  STEALTH - Cast stealth");
  Serial.println("  ENTER - Press Enter key");
  Serial.println("  ESCAPE - Press Escape key");
  Serial.println("  SPACE - Press Space key");
  Serial.println("  INFO - Board information");
  Serial.println("  HELP - Show this help");
}

void loop() {
  // Check for incoming commands
  if (stringComplete) {
    processCommand(inputString);
    inputString = "";
    stringComplete = false;
  }
  
  // Check for serial data
  if (Serial.available()) {
    char inChar = (char)Serial.read();
    
    if (inChar == '\n') {
      stringComplete = true;
    } else {
      inputString += inChar;
    }
  }
  
  // Small delay to prevent watchdog issues
  delay(10);
}

void processCommand(String command) {
  command.trim();
  Serial.print("Received: ");
  Serial.println(command);
  
  // Test command
  if (command == "TEST") {
    Serial.println("OK: Arduino is working");
    return;
  }
  
  // Info command
  if (command == "INFO") {
    Serial.println("Board: Arduino Nano ESP32");
    Serial.println("Processor: ESP32-S3");
    Serial.println("USB HID: Keyboard Enabled");
    return;
  }
  
  // Help command
  if (command == "HELP") {
    Serial.println("Available commands:");
    Serial.println("  TEST - Test connection");
    Serial.println("  MOVE:W/A/S/D - Movement keys");
    Serial.println("  HOLD:W/A/S/D - Hold movement key");
    Serial.println("  RELEASE:W/A/S/D - Release movement key");
    Serial.println("  CHAT:message - Send chat command");
    Serial.println("  TRINKET - Activate trinket slot 13");
    Serial.println("  STEALTH - Cast stealth");
    Serial.println("  ENTER - Press Enter key");
    Serial.println("  ESCAPE - Press Escape key");
    Serial.println("  SPACE - Press Space key");
    Serial.println("  INFO - Board information");
    Serial.println("  HELP - Show this help");
    return;
  }
  
  // Movement commands
  if (command.startsWith("MOVE:")) {
    String key = command.substring(5); // Remove "MOVE:"
    handleMovement(key);
    return;
  }
  
  // Hold movement key
  if (command.startsWith("HOLD:")) {
    String key = command.substring(5); // Remove "HOLD:"
    holdMovementKey(key);
    return;
  }
  
  // Release movement key
  if (command.startsWith("RELEASE:")) {
    String key = command.substring(8); // Remove "RELEASE:"
    releaseMovementKey(key);
    return;
  }
  
  // Chat command
  if (command.startsWith("CHAT:")) {
    String message = command.substring(5); // Remove "CHAT:"
    sendChatCommand(message);
    return;
  }
  
  // WoW-specific commands
  if (command == "TRINKET") {
    activateTrinket();
    return;
  }
  
  if (command == "STEALTH") {
    castStealth();
    return;
  }
  
  if (command == "ENTER") {
    Keyboard.press(KEY_RETURN);
    delay(50);
    Keyboard.release(KEY_RETURN);
    Serial.println("OK: Enter key pressed");
    return;
  }
  
  if (command == "ESCAPE") {
    Keyboard.press(KEY_ESC);
    delay(50);
    Keyboard.release(KEY_ESC);
    Serial.println("OK: Escape key pressed");
    return;
  }
  
  if (command == "SPACE") {
    Keyboard.press(' ');
    delay(50);
    Keyboard.release(' ');
    Serial.println("OK: Space key pressed");
    return;
  }
  
  // Legacy commands for compatibility
  if (command.startsWith("KEY_PRESS:")) {
    String key = command.substring(10);
    handleLegacyKeyPress(key);
    return;
  }
  
  if (command.startsWith("TYPE_TEXT:")) {
    String text = command.substring(10);
    typeText(text);
    return;
  }
  
  Serial.println("ERROR: Unknown command");
}

void handleMovement(String key) {
  key.toUpperCase();
  
  if (key == "W" || key == "A" || key == "S" || key == "D" || key == "Q" || key == "E") {
    // Press and release movement key (for single movement)
    char keyChar = key.charAt(0);
    Keyboard.press(keyChar);
    delay(100); // Hold for 100ms
    Keyboard.release(keyChar);
    
    Serial.print("OK: Moved ");
    Serial.println(key);
  } else {
    Serial.println("ERROR: Invalid movement key (use W/A/S/D/Q/E)");
  }
}

void holdMovementKey(String key) {
  key.toUpperCase();
  
  if (key == "W" || key == "A" || key == "S" || key == "D" || key == "Q" || key == "E") {
    char keyChar = key.charAt(0);
    Keyboard.press(keyChar);
    isMoving = true;
    lastMovementTime = millis();
    
    Serial.print("OK: Holding movement key ");
    Serial.println(key);
  } else {
    Serial.println("ERROR: Invalid movement key (use W/A/S/D/Q/E)");
  }
}

void releaseMovementKey(String key) {
  key.toUpperCase();
  
  if (key == "W" || key == "A" || key == "S" || key == "D" || key == "Q" || key == "E") {
    char keyChar = key.charAt(0);
    Keyboard.release(keyChar);
    
    if (isMoving) {
      isMoving = false;
      Serial.print("OK: Released movement key ");
      Serial.println(key);
    }
  } else {
    Serial.println("ERROR: Invalid movement key (use W/A/S/D/Q/E)");
  }
}

void sendChatCommand(String message) {
  // Press Enter to open chat
  Keyboard.press(KEY_RETURN);
  delay(100);
  Keyboard.release(KEY_RETURN);
  delay(200); // Wait for chat to open
  
  // Clear any existing text (Cmd+A, then Delete)
  Keyboard.press(KEY_LEFT_GUI); // Command key
  Keyboard.press('a');
  delay(50);
  Keyboard.release('a');
  Keyboard.release(KEY_LEFT_GUI);
  delay(100);
  
  Keyboard.press(KEY_DELETE);
  delay(50);
  Keyboard.release(KEY_DELETE);
  delay(100);
  
  // Type the message
  typeText(message);
  delay(200);
  
  // Press Enter to send
  Keyboard.press(KEY_RETURN);
  delay(50);
  Keyboard.release(KEY_RETURN);
  
  Serial.print("OK: Chat command sent: ");
  Serial.println(message);
}

void activateTrinket() {
  sendChatCommand("/use 13");
  Serial.println("OK: Trinket activation command sent");
}

void castStealth() {
  sendChatCommand("/cast Stealth");
  Serial.println("OK: Stealth cast command sent");
}

void typeText(String text) {
  for (int i = 0; i < text.length(); i++) {
    char c = text.charAt(i);
    Keyboard.press(c);
    delay(10);
    Keyboard.release(c);
    delay(5); // Small delay between characters
  }
}

void handleLegacyKeyPress(String key) {
  if (key == "enter") {
    Keyboard.press(KEY_RETURN);
    delay(50);
    Keyboard.release(KEY_RETURN);
  } else if (key == "escape") {
    Keyboard.press(KEY_ESC);
    delay(50);
    Keyboard.release(KEY_ESC);
  } else if (key == "space") {
    Keyboard.press(' ');
    delay(50);
    Keyboard.release(' ');
  } else if (key == "tab") {
    Keyboard.press(KEY_TAB);
    delay(50);
    Keyboard.release(KEY_TAB);
  } else if (key == "backspace") {
    Keyboard.press(KEY_BACKSPACE);
    delay(50);
    Keyboard.release(KEY_BACKSPACE);
  } else if (key == "delete") {
    Keyboard.press(KEY_DELETE);
    delay(50);
    Keyboard.release(KEY_DELETE);
  } else if (key == "up") {
    Keyboard.press(KEY_UP_ARROW);
    delay(50);
    Keyboard.release(KEY_UP_ARROW);
  } else if (key == "down") {
    Keyboard.press(KEY_DOWN_ARROW);
    delay(50);
    Keyboard.release(KEY_DOWN_ARROW);
  } else if (key == "left") {
    Keyboard.press(KEY_LEFT_ARROW);
    delay(50);
    Keyboard.release(KEY_LEFT_ARROW);
  } else if (key == "right") {
    Keyboard.press(KEY_RIGHT_ARROW);
    delay(50);
    Keyboard.release(KEY_RIGHT_ARROW);
  } else {
    // For single character keys
    if (key.length() == 1) {
      Keyboard.press(key.charAt(0));
      delay(50);
      Keyboard.release(key.charAt(0));
    } else {
      Serial.println("ERROR: Unknown key");
      return;
    }
  }
  
  Serial.println("OK: Key press completed");
}
