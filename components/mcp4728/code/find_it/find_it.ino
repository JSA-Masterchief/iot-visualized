// Find the MCP4728 quad DAC on the I2C bus and print its address.
// Wiring: VCC -> 5V, GND -> GND_1, SCL -> SCL, SDA -> SDA
// Expect 0x60 (MCP4728) or 0x64 (MCP4728A4), as the guide describes.

#include <Wire.h>

void setup() {
  Serial.begin(9600);
  Wire.begin();
}

void loop() {
  int found = 0;
  for (byte a = 1; a < 127; a++) {
    Wire.beginTransmission(a);
    if (Wire.endTransmission() == 0) {
      Serial.print("device at 0x");
      if (a < 16) Serial.print('0');
      Serial.println(a, HEX);
      found++;
    }
  }
  if (!found) Serial.println("nothing found: check power, SDA and SCL");
  Serial.println();
  delay(3000);
}
