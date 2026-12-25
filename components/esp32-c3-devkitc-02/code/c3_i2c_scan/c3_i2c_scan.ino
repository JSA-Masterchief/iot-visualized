// ESP32-C3-DevKitC-02: scan the I2C bus on GPIO4 (SDA) and GPIO5 (SCL) and print each address that answers.
// GPIO4 and GPIO5 are also JTAG pins; this sketch does not use JTAG. Serial goes through the board's USB-to-UART bridge.
#include <Wire.h>

void setup() {
  Serial.begin(115200);
  Wire.begin(4, 5);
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
