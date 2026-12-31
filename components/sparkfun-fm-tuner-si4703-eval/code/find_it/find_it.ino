// Find the FM Tuner evaluation board Si4703 (SparkFun) on the I2C bus and print its address.
// Wiring: 3V3 -> 3V3, GND -> GND_1, SDIO -> SDA, SCLK -> SCL
// It prints the address the tuner answers on once SEN is high and RST has been released.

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
  if (!found) Serial.println("nothing found: check power, SDA and SCL");
  Serial.println();
  delay(3000);
}
