#include <Mouse.h>
#include <Keyboard.h>

// Command buffer
String inputString = "";
boolean stringComplete = false;

void setup() {
  // Initialize serial communication
  Serial.begin(9600);
  
  // Initialize mouse and keyboard
  Mouse.begin();
  Keyboard.begin();
  
  // Wait for serial to be ready
  delay(1000);
  
  Serial.println("Arduino Controller Ready");
}

void loop() {
  // Check for incoming commands
  if (stringComplete) {
    processCommand(inputString);
    inputString = "";
    stringComplete = false;
  }
}

void serialEvent() {
  while (Serial.available()) {
    char inChar = (char)Serial.read();
    
    if (inChar == '\n') {
      stringComplete = true;
    } else {
      inputString += inChar;
    }
  }
}

void processCommand(String command) {
  command.trim();
  Serial.print("Received: ");
  Serial.println(command);
  
  if (command.startsWith("TEST")) {
    Serial.println("OK: Arduino is working");
    return;
  }
  
  if (command.startsWith("MOUSE_CLICK:")) {
    // Format: MOUSE_CLICK:x,y
    command = command.substring(12); // Remove "MOUSE_CLICK:"
    int commaIndex = command.indexOf(',');
    
    if (commaIndex != -1) {
      int x = command.substring(0, commaIndex).toInt();
      int y = command.substring(commaIndex + 1).toInt();
      
      Serial.print("Moving mouse to: ");
      Serial.print(x);
      Serial.print(", ");
      Serial.println(y);
      
      // Move mouse to position and click
      Mouse.moveTo(x, y);
      delay(50);
      Mouse.click();
      
      Serial.println("OK: Mouse click completed");
    } else {
      Serial.println("ERROR: Invalid mouse coordinates");
    }
    return;
  }
  
  if (command.startsWith("KEY_PRESS:")) {
    // Format: KEY_PRESS:key
    String key = command.substring(10); // Remove "KEY_PRESS:"
    
    Serial.print("Pressing key: ");
    Serial.println(key);
    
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
    return;
  }
  
  Serial.println("ERROR: Unknown command");
} 