// Scan the I2C bus and print each address that answers. Library-free: only Wire.
// Expect 0x77 (the default; 0x76 with the ADDR jumper shorted).
// The guide sets the default address to 0x77.
// Wiring: VIN (or the 3.3 V / 5 V pad the guide names) -> 5V, GND -> GND, SCL -> SCL, SDA -> SDA.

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
