// Scans the I2C bus on the IMU pins (AtomS3 docs: SDA on G38, SCL on G39).
// Board: M5Stack AtomS3 (esp32:esp32:m5stack_atoms3). The MPU6886 IMU is at 0x68 per the docs.
#include <Wire.h>

void setup() {
  Serial.begin(115200);
  Wire.begin(38, 39);  // SDA, SCL
  delay(500);
}

void loop() {
  int found = 0;
  for (byte addr = 1; addr < 127; addr++) {
    Wire.beginTransmission(addr);
    if (Wire.endTransmission() == 0) {
      Serial.print("Found device at 0x");
      Serial.println(addr, HEX);
      found++;
    }
  }
  if (found == 0) Serial.println("Nothing found.");
  Serial.println("---");
  delay(3000);
}
