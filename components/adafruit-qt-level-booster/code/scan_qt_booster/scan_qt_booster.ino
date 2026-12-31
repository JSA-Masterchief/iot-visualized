// Scan the I2C bus and print each address that answers. Library-free: only Wire.
// Adafruit QT 3V to 5V Level Booster.
// Whatever is plugged into the 5V-side connector shows up here.
// Wiring: VIN -> 5V, GND -> GND, 3CL -> SCL, 3DA -> SDA, the 5V-logic device on 5CL / 5DA.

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
  if (!found) Serial.println("nothing found: check power, GND, SDA and SCL");
  Serial.println();
  delay(3000);
}
