// Scan the I2C bus on GP0 (SDA) and GP1 (SCL), the I2C0 pins in the Tiny 2040 pinout.
// Prints every address that answers. Open the serial monitor at 115200 baud.
#include <Wire.h>

void setup() {
  Serial.begin(115200);
  while (!Serial && millis() < 3000) {
  }
  Wire.setSDA(0);
  Wire.setSCL(1);
  Wire.begin();
}

void loop() {
  Serial.println("Scanning...");
  int found = 0;
  for (uint8_t addr = 1; addr < 127; addr++) {
    Wire.beginTransmission(addr);
    if (Wire.endTransmission() == 0) {
      Serial.print("Found device at 0x");
      Serial.println(addr, HEX);
      found++;
    }
  }
  if (found == 0) {
    Serial.println("No devices found.");
  }
  delay(5000);
}
