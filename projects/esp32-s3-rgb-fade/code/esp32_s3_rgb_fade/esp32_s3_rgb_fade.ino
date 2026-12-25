// RGB colour fade on an ESP32-S3: three PWM channels drive a common-cathode RGB LED.
// Wiring: red to GPIO4, green to GPIO5, blue to GPIO6 (each through 220 Ohm); cathode to GND.
// Higher duty means a brighter colour because the cathode is common.
const int RED_PIN = 4;
const int GREEN_PIN = 5;
const int BLUE_PIN = 6;
const int PWM_HZ = 5000;
const float RED_SCALE = 0.7;   // red looks brighter than green and blue at the same duty, so scale it down

void setColour(uint8_t r, uint8_t g, uint8_t b) {
  ledcWrite(RED_PIN, (uint8_t)(r * RED_SCALE));
  ledcWrite(GREEN_PIN, g);
  ledcWrite(BLUE_PIN, b);
}

// Position 0 to 255 on a colour wheel: red, then green, then blue, then back to red.
void wheel(uint8_t pos, uint8_t &r, uint8_t &g, uint8_t &b) {
  if (pos < 85) {
    r = 255 - pos * 3; g = pos * 3; b = 0;
  } else if (pos < 170) {
    pos -= 85;
    r = 0; g = 255 - pos * 3; b = pos * 3;
  } else {
    pos -= 170;
    r = pos * 3; g = 0; b = 255 - pos * 3;
  }
}

void setup() {
  Serial.begin(115200);
  ledcAttach(RED_PIN, PWM_HZ, 8);
  ledcAttach(GREEN_PIN, PWM_HZ, 8);
  ledcAttach(BLUE_PIN, PWM_HZ, 8);
  setColour(0, 0, 0);
}

void loop() {
  for (int pos = 0; pos < 256; pos++) {
    uint8_t r, g, b;
    wheel(pos, r, g, b);
    setColour(r, g, b);
    delay(15);                     // about 4 seconds per full cycle of the wheel
  }
}
