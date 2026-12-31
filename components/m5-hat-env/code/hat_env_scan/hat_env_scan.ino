// Scans the Hat-Bus I2C bus for the ENV Hat.
// Scans the I2C bus on SDA = GPIO 21 and SCL = GPIO 22 and prints each address that answers.
// Expected on this Hat: 0x10 and 0x5C (docs), plus the BMP280.
// Board: any ESP32 with the esp32:esp32:esp32 core (3.3 V logic). Wiring: HAT 3V3, GND, SDA, SCL.
#include <Wire.h>

void setup() {
  Serial.begin(115200);
  Wire.begin(21, 22);
  delay(500);
  Serial.println("I2C scan starting");
}

void loop() {
  int found = 0;
  for (byte addr = 1; addr < 127; addr++) {
    Wire.beginTransmission(addr);
    if (Wire.endTransmission() == 0) {
      Serial.print("Found device at 0x");
      if (addr < 16) Serial.print("0");
      Serial.println(addr, HEX);
      found++;
    }
  }
  if (found == 0) Serial.println("Nothing found. Check 3V3, GND, SDA and SCL.");
  Serial.println("---");
  delay(3000);
}
