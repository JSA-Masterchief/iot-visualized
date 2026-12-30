// IS31FL3731 on I2C: find its address
// Scan the I2C bus (0x08 to 0x77) and print every address that answers.
// AD to GND gives 0x74; AD to VCC gives 0x77 (datasheet slave address table).
// Wiring: SDA -> A4, SCL -> A5 (10 kOhm pull-ups to 5V), VCC and SDB -> 5V, AD and GND -> GND, R_EXT -> GND through 20 kOhm.

#include <Wire.h>

void setup() {
  Serial.begin(9600);
  Wire.begin();
  int found = 0;
  for (byte addr = 0x08; addr <= 0x77; addr++) {
    Wire.beginTransmission(addr);
    if (Wire.endTransmission() == 0) {
      Serial.print("found device at 0x");
      Serial.println(addr, HEX);
      found++;
    }
  }
  if (found == 0) Serial.println("no device: check wiring, the pull-ups and the supply");
}

void loop() {}
