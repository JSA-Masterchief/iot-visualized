// ESP32-DevKitM-1: scan the I2C bus on GPIO21 (SDA) and GPIO22 (SCL) and print each address that answers.
// Wire.begin(sda, scl) takes the pin numbers. Serial goes through the board's USB-to-UART bridge.
#include <Wire.h>

void setup() {
  Serial.begin(115200);
  Wire.begin(21, 22);
}

void loop() {
  Serial.println("Scanning...");
  int found = 0;
  for (uint8_t addr = 1; addr < 127; addr++) {
    Wire.beginTransmission(addr);
    if (Wire.endTransmission() == 0) {
      Serial.printf("Found device at 0x%02X\n", addr);
      found++;
    }
  }
  if (found == 0) {
    Serial.println("No devices found");
  }
  delay(5000);
}
