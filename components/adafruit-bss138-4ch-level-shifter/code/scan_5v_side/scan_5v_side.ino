// Scan the I2C bus on the 5 V side of the BSS138 level shifter and print each address that answers.
// Wiring: HV -> 5V, LV -> 3V3, GND -> GND, B1 -> SDA, B2 -> SCL. A 3.3 V I2C device goes on the A side.
// The 10K pull-ups on the board make the bus slower than a TXB0108 or 74LVC245 (product page).

#include <Wire.h>

void setup() {
  Serial.begin(9600);
  Wire.begin();
}

void loop() {
  int found = 0;
  for (byte a = 1; a < 127; a++) {
    Wire.beginTransmission(a);
    if (Wire.endTransmission() == 0) {
      Serial.print("device at 0x");
      if (a < 16) Serial.print('0');
      Serial.println(a, HEX);
      found++;
    }
  }
  if (!found) Serial.println("nothing found: check power, the level shifter and SDA/SCL");
  Serial.println();
  delay(3000);
}
