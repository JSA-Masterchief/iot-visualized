// Keypad door lock: type the code on the Qwiic keypad; the right code turns the servo to unlock.
// Wiring: keypad 3V3 -> 3V3, GND -> GND_1, SDA -> SDA, SCL -> SCL
//         servo SIG -> D9, VCC -> 5V, GND -> GND_2
// Libraries: "SparkFun Qwiic Keypad Arduino Library", "Servo"
// The code is plain text in this sketch: a learning lock, not a secure one.

#include <Wire.h>
#include <SparkFun_Qwiic_Keypad_Arduino_Library.h>
#include <Servo.h>

KEYPAD keypad;
Servo latch;
const int SERVO_PIN = 9;
const int LOCKED = 0;
const int UNLOCKED = 90;
const char CODE[] = "1234";                   // change this to your own four digits
const int CODE_LEN = 4;

char entry[CODE_LEN];
int count = 0;

void unlockFor(unsigned long ms) {
  latch.write(UNLOCKED);
  Serial.println("Unlocked");
  delay(ms);
  latch.write(LOCKED);
  Serial.println("Locked again");
}

void handleKey(char key) {
  if (key == '#') {                           // # clears the entry
    count = 0;
    Serial.println("Cleared");
    return;
  }
  entry[count++] = key;
  Serial.print('*');
  if (count == CODE_LEN) {
    Serial.println();
    bool right = true;
    for (int i = 0; i < CODE_LEN; i++) {
      if (entry[i] != CODE[i]) right = false;
    }
    if (right) unlockFor(5000);
    else Serial.println("Wrong code");
    count = 0;
  }
}

void setup() {
  Serial.begin(9600);
  Wire.begin();
  if (!keypad.begin()) {
    Serial.println("Keypad not found: check 3V3, GND, SDA and SCL");
    while (true) {}
  }
  latch.attach(SERVO_PIN);
  latch.write(LOCKED);
  Serial.println("Locked. Type the code.");
}

void loop() {
  keypad.updateFIFO();
  char key = keypad.getButton();              // 0 = nothing waiting, -1 = keypad not answering
  if (key == -1) {
    Serial.println("No keypad answer");
  } else if (key != 0 && key != '*') {
    handleKey(key);
  }
  delay(25);
}
