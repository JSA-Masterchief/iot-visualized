// Scans the I2C bus on the Stamp Pico's G21 (SDA) and G22 (SCL) and prints each address that answers.
// Board: M5Stamp Pico (esp32:esp32:esp32). Pads from the docs' PinMap: SDA on G21, SCL on G22.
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
  if (found == 0) Serial.println("Nothing found. Check 3V3, GND, G21 and G22.");
  Serial.println("---");
  delay(3000);
}
