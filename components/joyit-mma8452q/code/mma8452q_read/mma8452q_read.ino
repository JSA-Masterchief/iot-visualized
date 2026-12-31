// Read the X, Y, Z acceleration of the SEN-MMA8452Q over I2C (address 0x1D as in Joy-IT's example, range +-2 g, 12 bit).
// The chip runs at 1,95 - 3,6 V: use a 3.3 V board (or level shifting on SDA/SCL).
#include <Wire.h>

const int ADDR = 0x1D;

void setup() {
  Serial.begin(9600);
  Wire.begin();
  Wire.beginTransmission(ADDR);
  Wire.write(0x2A);      // control register
  Wire.write(0x01);      // active mode
  Wire.endTransmission();
}

void loop() {
  Wire.beginTransmission(ADDR);
  Wire.write(0x00);
  Wire.endTransmission(false);
  Wire.requestFrom(ADDR, 7);
  if (Wire.available() == 7) {
    Wire.read();         // status
    int v[3];
    for (int i = 0; i < 3; i++) {
      int hi = Wire.read();
      int lo = Wire.read();
      v[i] = ((hi << 8) | lo) >> 4;
      if (v[i] > 2047) v[i] -= 4096;
    }
    Serial.print(v[0]);
    Serial.print(' ');
    Serial.print(v[1]);
    Serial.print(' ');
    Serial.println(v[2]);
  }
  delay(300);
}
