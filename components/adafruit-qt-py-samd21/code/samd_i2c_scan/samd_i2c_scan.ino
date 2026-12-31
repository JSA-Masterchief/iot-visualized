// Scan the I2C bus on the default Wire pins (SDA and SCL pads, the same bus as the STEMMA QT connector)
// and print each address that answers once a second. The QT Py has no plain LED: only a NeoPixel.
#include <Wire.h>

void setup() {
  Serial.begin(115200);
  Wire.begin();
}

void loop() {
  int found = 0;
  for (uint8_t addr = 1; addr < 127; addr++) {
    Wire.beginTransmission(addr);
    if (Wire.endTransmission() == 0) {
      Serial.print("I2C device at 0x");
      Serial.println(addr, HEX);
      found++;
    }
  }
  if (found == 0) {
    Serial.println("No I2C devices found");
  }
  delay(1000);
}
