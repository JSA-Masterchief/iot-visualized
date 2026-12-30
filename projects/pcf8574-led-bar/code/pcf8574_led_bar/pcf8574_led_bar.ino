// Two-wire LED bar: a PCF8574 expander lights up to eight LEDs; the pot sets how many.
// Wiring: PCF8574 VCC -> 5V, GND -> GND_1, SDA -> SDA, SCL -> SCL, A0-A2 -> GND_2 (address 0x20)
//         each LED: anode -> 5V through 220 Ohm, cathode -> P0..P7 in order
//         pot CCW -> GND_1, CW -> 5V, WIPER -> A0
// Libraries: none (the sketch writes the expander over I2C with Wire)

#include <Wire.h>

const uint8_t EXPANDER_ADDRESS = 0x20;

// Light the first n LEDs. A pin written 0 sinks current, so its LED lights.
void showLevel(int n) {
  uint8_t out = 0xFF;                     // all pins high: every LED off
  for (int i = 0; i < n; i++) {
    out &= ~(1 << i);                     // pull pin i low
  }
  Wire.beginTransmission(EXPANDER_ADDRESS);
  Wire.write(out);
  Wire.endTransmission();
}

void setup() {
  Serial.begin(9600);
  Wire.begin();
  showLevel(0);
}

void loop() {
  int knob = analogRead(A0);              // 0 to 1023
  int level = map(knob, 0, 1023, 0, 8);   // 0 to 8 LEDs
  showLevel(level);

  Serial.print("level ");
  Serial.println(level);
  delay(100);
}
