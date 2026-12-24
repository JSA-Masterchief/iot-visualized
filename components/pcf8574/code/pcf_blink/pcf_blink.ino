// PCF8574 without a library: walk a low bit across the port (LEDs wired from 5V through 1 kOhm to each pin).
// Wiring: SDA -> A4, SCL -> A5, A0-A2 -> GND, VCC -> 5V, GND -> GND

#include <Wire.h>

const byte ADDR = 0x20;

void setup() {
  Wire.begin();
}

void loop() {
  for (int b = 0; b < 8; b++) {
    Wire.beginTransmission(ADDR);
    Wire.write(~(1 << b));          // a 0 turns that LED on
    Wire.endTransmission();
    delay(150);
  }
}
