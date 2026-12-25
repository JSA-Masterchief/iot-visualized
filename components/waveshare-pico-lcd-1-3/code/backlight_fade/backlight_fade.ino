// Fade the backlight of the Pico-LCD-1.3 on GP13 (BL, backlight control in the wiki table).
// The LCD is not initialised here and the keys and joystick are not read: this sketch only drives the backlight.
// The wiki does not say the backlight accepts PWM. No library is used.

const int PIN_BL = 13;

void setup() {
  Serial.begin(115200);
  analogWriteRange(255);
  Serial.println("Backlight fade on GP13");
}

void loop() {
  for (int level = 0; level <= 255; level += 5) {
    analogWrite(PIN_BL, level);
    delay(20);
  }
  for (int level = 255; level >= 0; level -= 5) {
    analogWrite(PIN_BL, level);
    delay(20);
  }
}
