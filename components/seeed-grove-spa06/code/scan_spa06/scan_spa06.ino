// I2C scan for the Grove barometer (SPA06-003). The wiki gives 0x77 default (0x76 is the other address).
// Wiring: VCC -> 3V3, GND -> GND. This part is 3.3 V only: SDA and SCL need a level shifter to the Uno's 5 V I2C pins.
#include <Wire.h>

const uint8_t WIKI_ADDR = 0x77;   // the address the wiki gives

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
