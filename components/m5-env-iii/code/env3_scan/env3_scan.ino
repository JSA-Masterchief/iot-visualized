// Unit ENV-III: I2C address check
// Scans the I2C bus and prints each address that answers.
// Expected on this unit: 0x44 and 0x70.
// Wiring: SDA -> SDA and SCL -> SCL on an Uno, plus 5V and GND.
#include <Wire.h>

void setup() {
  Serial.begin(9600);
  Wire.begin();
  delay(500);
  Serial.println("I2C scan starting");
}

void loop() {
  int found = 0;
  for (byte addr = 1; addr < 127; addr++) {
    Wire.beginTransmission(addr);
    if (Wire.endTransmission() == 0) {
      Serial.print("Found device at 0x");
      if (addr < 16) Serial.print("0");
      Serial.println(addr, HEX);
      found++;
    }
  }
  if (found == 0) {
    Serial.println("Nothing found. Check 5V, GND, SDA and SCL.");
  }
  Serial.println("---");
  delay(3000);
}
