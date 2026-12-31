// I2C scan for the Grove 3-axis accelerometer (LIS3DHTR). The wiki gives 0x19 default (0x18 when SDO is grounded).
// Wiring: VCC -> 5V, GND -> GND, SDA -> SDA, SCL -> SCL (the Uno's I2C pins).
#include <Wire.h>

const uint8_t WIKI_ADDR = 0x19;   // the address the wiki gives

void setup() {
  Serial.begin(9600);
  Wire.begin();
}

void loop() {
  int found = 0;
  for (uint8_t addr = 1; addr < 127; addr++) {
    Wire.beginTransmission(addr);
    if (Wire.endTransmission() == 0) {
      Serial.print("found a device at 0x");
      if (addr < 16) Serial.print('0');
      Serial.print(addr, HEX);
      if (addr == WIKI_ADDR) Serial.print("  (the address the wiki gives)");
      Serial.println();
      found++;
    }
  }
  if (found == 0) Serial.println("no devices: check VCC, GND, SDA and SCL");
  Serial.println("---");
  delay(3000);
}
