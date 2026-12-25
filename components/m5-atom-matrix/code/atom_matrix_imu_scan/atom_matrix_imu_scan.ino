// Scans the I2C bus on the built-in IMU pins and prints each address that answers.
// Board: M5Stack ATOM Matrix (esp32:esp32:m5stack_atom). Docs PinMap: SDA on G25, SCL on G21.
// The MPU6886 IMU normally sits at 0x68 (the AtomS3 docs give this address).
#include <Wire.h>

void setup() {
  Serial.begin(115200);
  Wire.begin(25, 21);  // SDA, SCL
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
