// Read raw accelerometer, temperature and gyro registers from the SEN-MPU6050 over I2C (address 0x68, or 0x69 with AD0 to 3.3 V).
// Register map from the MPU-6050 chip: PWR_MGMT_1 = 0x6B, data starts at ACCEL_XOUT_H = 0x3B.
#include <Wire.h>

const int ADDR = 0x68;

void setup() {
  Serial.begin(9600);
  Wire.begin();
  Wire.beginTransmission(ADDR);
  Wire.write(0x6B);
  Wire.write(0);                  // wake the chip up
  Wire.endTransmission(true);
}

void loop() {
  Wire.beginTransmission(ADDR);
  Wire.write(0x3B);
  Wire.endTransmission(false);
  Wire.requestFrom(ADDR, 14, true);
  int16_t v[7];
  for (int i = 0; i < 7; i++) {
    v[i] = (Wire.read() << 8) | Wire.read();
  }
  Serial.print("accel ");
  Serial.print(v[0]);
  Serial.print(' ');
  Serial.print(v[1]);
  Serial.print(' ');
  Serial.print(v[2]);
  Serial.print("  temp ");
  Serial.print(v[3] / 340.0 + 36.53);
  Serial.print("  gyro ");
  Serial.print(v[4]);
  Serial.print(' ');
  Serial.print(v[5]);
  Serial.print(' ');
  Serial.println(v[6]);
  delay(300);
}
