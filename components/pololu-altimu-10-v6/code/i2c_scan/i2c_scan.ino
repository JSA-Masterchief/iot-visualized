// I2C scan: prints the address of every device that answers. The three chips answer at 0x6B, 0x1E and 0x5D by default (1101011b, 0011110b, 1011101b), or 0x6A, 0x1C and 0x5C with SA0 low.
// Wiring: VIN -> 5V, GND -> GND, SDA -> SDA, SCL -> SCL. The board level-shifts SDA and SCL to the VIN voltage.
// No library is needed: it uses the Wire library that ships with the Uno core.

#include <Wire.h>

void setup() {
  Serial.begin(9600);
  Wire.begin();
}

void loop() {
  int found = 0;
  for (byte addr = 1; addr < 127; addr++) {
    Wire.beginTransmission(addr);
    if (Wire.endTransmission() == 0) {
      Serial.print("Device at 0x");
      if (addr < 16) Serial.print('0');
      Serial.println(addr, HEX);
      found++;
    }
  }
  if (found == 0) Serial.println("No I2C devices found");
  Serial.println("---");
  delay(2000);
}
