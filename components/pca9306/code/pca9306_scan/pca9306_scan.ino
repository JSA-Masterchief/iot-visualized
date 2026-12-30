// PCA9306: scan a 3.3 V I2C device through the translator
// Scan the I2C bus (0x08 to 0x77) and print every address that answers.
// The Uno's bus (5 V) goes to SDA2/SCL2; the 3.3 V device sits on SDA1/SCL1.
// Wiring: Uno SDA -> SDA2, SCL -> SCL2 (10 kOhm pull-ups to 5V); the 3.3 V device on SDA1/SCL1 (pull-ups to 3.3 V); VREF1 -> 3V3, VREF2 -> 5V, EN -> 5V.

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
