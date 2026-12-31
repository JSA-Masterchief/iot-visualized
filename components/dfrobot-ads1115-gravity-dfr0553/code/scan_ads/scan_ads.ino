// Scan the I2C bus to find the DFR0553 at 0x48 or 0x49, then print the bus addresses it answers on.
// Reading a channel needs the ADS1115 register map, which this wiki page does not give, so this sketch only scans.
#include <Wire.h>

void setup() {
  Wire.begin();
  Serial.begin(9600);
}

void loop() {
  for (byte addr = 0x48; addr <= 0x49; addr++) {
    Wire.beginTransmission(addr);
    if (Wire.endTransmission() == 0) {
      Serial.print("ADC found at 0x");
      Serial.println(addr, HEX);
    } else {
      Serial.print("no ADC at 0x");
      Serial.println(addr, HEX);
    }
  }
  Serial.println("---");
  delay(3000);
}
