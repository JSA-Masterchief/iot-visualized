// Fade the backlight of the Pico-LCD-1.14 on GP13 (BL, backlight control in the wiki table).
// The LCD itself (ST7789V, per the wiki specification) is not initialised here: the sketch only drives the backlight.
// The wiki does not say the backlight accepts PWM, so the fade is a test, not a guarantee. No library is used.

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
