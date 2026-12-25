// Grove digital light sensor (TSL2561) on the I2C bus. The wiki gives its I2C address as 0x29.
// This sketch uses only the Wire library: it scans the bus and reports every address that answers.
// Wiring: VCC -> 5V, GND -> GND, SDA -> SDA, SCL -> SCL.

#include <Wire.h>

void setup() {
  Wire.begin();
  Serial.begin(9600);
}

void loop() {
  bool found = false;
  for (byte addr = 1; addr < 127; addr++) {
    Wire.beginTransmission(addr);
    if (Wire.endTransmission() == 0) {
      Serial.print("device at 0x");
      if (addr < 16) {
        Serial.print("0");
      }
      Serial.println(addr, HEX);
      found = true;
    }
  }
  if (!found) {
    Serial.println("no devices");
  }
  delay(2000);
}
