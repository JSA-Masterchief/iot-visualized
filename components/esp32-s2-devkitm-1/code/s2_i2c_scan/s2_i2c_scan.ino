// ESP32-S2-DevKitM-1: scan the I2C bus on GPIO8 (SDA) and GPIO9 (SCL) and print each address found.
// On the S2 the USB port is the chip's own USB, so the Serial output goes to it only when
// "USB CDC On Boot" is enabled in the Tools menu (Arduino-ESP32 core option).
#include <Wire.h>

void setup() {
  Serial.begin(115200);
  Wire.begin(8, 9);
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
