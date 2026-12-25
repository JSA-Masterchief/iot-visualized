// Scan the I2C bus on the Pico-RTC-DS3231. The module uses I2C0 on GP20 (SDA) and GP21 (SCL), as the wiki's
// pinout picture labels them. The sketch lists the addresses that answer; it does not read the clock, so no
// register map is assumed. No library is used (Wire is part of the core).

#include <Wire.h>

void setup() {
  Serial.begin(115200);
  Wire.setSDA(20);
  Wire.setSCL(21);
  Wire.begin();
  Serial.println("I2C scan on GP20 (SDA) and GP21 (SCL)");
}

void loop() {
  int found = 0;
  for (byte addr = 1; addr < 127; addr++) {
    Wire.beginTransmission(addr);
    if (Wire.endTransmission() == 0) {
      Serial.print("found device at 0x");
      Serial.println(addr, HEX);
      found++;
    }
  }
  Serial.print("devices: ");
  Serial.println(found);
  delay(2000);
}
