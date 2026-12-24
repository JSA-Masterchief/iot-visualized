// Find the CAP1188 8-key touch sensor on the I2C bus and print its address.
// Wiring: VIN -> 5V, GND -> GND, SCK -> SCL, SDA/MISO -> SDA
// The AD pin sets the interface and address; the guide's wiring page covers it.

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
