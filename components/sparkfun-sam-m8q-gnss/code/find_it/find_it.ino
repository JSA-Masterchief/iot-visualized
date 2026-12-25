// Scan the I2C bus and print every address that answers. Expect 0x42, the u-blox GNSS module (hookup guide).
// Wiring: 3V3 -> 3V3, GND -> GND, SDA -> SDA, SCL -> SCL. No library needed.
// The scan only shows that the module answers on the bus.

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
