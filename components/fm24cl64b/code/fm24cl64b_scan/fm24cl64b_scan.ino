// FM24CL64B on I2C: find its address
// Scan the I2C bus (0x08 to 0x77) and print every address that answers.
// The address is 1010 A2 A1 A0, so with A0-A2 low it answers at 0x50.
// Wiring: SDA and SCL to a 3.3 V board with 4.7 kOhm pull-ups to 3.3 V; A0-A2 and WP -> GND; VDD -> 3.3 V.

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
