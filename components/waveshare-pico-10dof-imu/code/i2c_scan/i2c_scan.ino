// Scan the I2C bus on the Pico-10DOF-IMU (Rev2.1). The sensors sit on I2C1: SDA on GP6 and SCL on GP7
// (wiki: "SDA (GPIO6), SCL (GPIO7) pins are fixedly connected"). The sketch only lists the addresses that answer;
// no sensor register map is used. No library is used.

#include <Wire.h>

void setup() {
  Serial.begin(115200);
  Wire1.setSDA(6);
  Wire1.setSCL(7);
  Wire1.begin();
  Serial.println("I2C scan on GP6 (SDA) and GP7 (SCL)");
}

void loop() {
  int found = 0;
  for (byte addr = 1; addr < 127; addr++) {
    Wire1.beginTransmission(addr);
    if (Wire1.endTransmission() == 0) {
      Serial.print("found device at 0x");
      Serial.println(addr, HEX);
      found++;
    }
  }
  Serial.print("devices: ");
  Serial.println(found);
  delay(2000);
}
