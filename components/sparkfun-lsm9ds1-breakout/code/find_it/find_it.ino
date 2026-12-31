// Find the LSM9DS1 9DoF IMU breakout (SparkFun) on the I2C bus and print its address.
// Wiring: VDD -> 3V3, GND -> GND_1, SDA -> SDA, SCL -> SCL
// It prints the two addresses (accel/gyro and magnetometer) the board answers on.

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
