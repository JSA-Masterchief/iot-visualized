// Find the PCA9306 I2C level translator breakout (SparkFun) on the I2C bus and print its address.
// Wiring: VREF2 -> 5V, VREF1 -> 3V3, GND_2 -> GND_1, SDA2 -> SDA, SCL2 -> SCL
// Connect a 3.3 V I2C device on the low side; this scan then finds it through the translator.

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
