// HT16K33 on I2C: find its address
// Scan the I2C bus (0x08 to 0x77) and print every address that answers.
// The HT16K33 address is set by the chip (see the datasheet's I2C section).
// Wiring: SDA -> SDA, SCL -> SCL (10 kOhm pull-ups to 5V), VDD -> 5V, VSS -> GND. COM and ROW lines are left open.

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
