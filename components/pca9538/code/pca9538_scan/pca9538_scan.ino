// PCA9538 on I2C: find its address
// Scan the I2C bus (0x08 to 0x77) and print every address that answers.
// The address comes from the A0 and A1 pins, from the datasheet.
// Wiring: SDA -> SDA, SCL -> SCL (10 kOhm pull-ups to 5V), A0-A1 -> GND, RESET -> 5V, VCC -> 5V.

#include <Wire.h>

void setup() {
  Serial.begin(9600);
  Wire.begin();
  int found = 0;
  for (byte addr = 0x08; addr <= 0x77; addr++) {
    Wire.beginTransmission(addr);
    if (Wire.endTransmission() == 0) {
      Serial.print("found device at 0x");
      Serial.println(addr, HEX);
      found++;
    }
  }
  if (found == 0) Serial.println("no device: check wiring, the pull-ups and the supply");
}

void loop() {}
