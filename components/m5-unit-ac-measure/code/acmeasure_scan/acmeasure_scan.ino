// Unit AC Measure: I2C scan. Read the register map in the docs before you read power values.
// Scans the I2C bus and prints each address that answers. Expected on this unit: the address the Unit's docs give.
// The docs page gives the address but no register map, so this sketch only scans. Read the unit's own
// documentation before you write registers.
// Wiring: Grove GND to GND, red to 5V, yellow to SDA, white to SCL (Uno A4 and A5 are SDA and SCL).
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
  if (found == 0) Serial.println("Nothing found. Check the cable and the wires.");
  Serial.println("---");
  delay(3000);
}
