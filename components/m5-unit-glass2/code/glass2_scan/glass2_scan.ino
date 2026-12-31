// Unit Glass2: I2C scan for the OLED at 0x3C (or 0x3D if the solder pads are moved).
// Scans the I2C bus and prints each address that answers. Expected on this Unit: 0x3C.
// Wiring: this Unit's docs give 3.3 V logic, so do not wire it straight to a 5 V Uno. Use a 3.3 V board (or a level shifter) on SDA and SCL.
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
  if (found == 0) Serial.println("Nothing found. Check the wiring and the logic level.");
  Serial.println("---");
  delay(3000);
}
