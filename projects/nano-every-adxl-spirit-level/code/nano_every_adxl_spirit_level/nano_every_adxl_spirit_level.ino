// Digital spirit level: an ADXL345 on A4 (SDA) and A5 (SCL) reads the tilt about X and Y.
// D2 (flat LED) lights when both tilts are small. D3 (tilt LED) lights past TILT_LIMIT_DEG.
#include <Wire.h>

const byte ADXL_ADDR = 0x53;
const byte FLAT_LED = 2;
const byte TILT_LED = 3;
const float FLAT_LIMIT_DEG = 1.0;
const float TILT_LIMIT_DEG = 3.0;

void adxlWrite(byte reg, byte value) {
  Wire.beginTransmission(ADXL_ADDR);
  Wire.write(reg);
  Wire.write(value);
  Wire.endTransmission();
}

int16_t readAxis(byte lowReg) {
  Wire.beginTransmission(ADXL_ADDR);
  Wire.write(lowReg);
  Wire.endTransmission(false);
  Wire.requestFrom(ADXL_ADDR, (byte)2);
  byte lo = Wire.read();
  byte hi = Wire.read();
  return (int16_t)((hi << 8) | lo);
}

void setup() {
  Serial.begin(115200);
  Wire.begin();
  adxlWrite(0x31, 0x08);   // full resolution, +-2 g
  adxlWrite(0x2D, 0x08);   // measure mode
  pinMode(FLAT_LED, OUTPUT);
  pinMode(TILT_LED, OUTPUT);
}

void loop() {
  float ax = readAxis(0x32) / 256.0;
  float ay = readAxis(0x34) / 256.0;
  float az = readAxis(0x36) / 256.0;

  float tiltX = atan2(ax, az) * 57.2958;
  float tiltY = atan2(ay, az) * 57.2958;
  float worst = max(fabs(tiltX), fabs(tiltY));

  digitalWrite(FLAT_LED, worst < FLAT_LIMIT_DEG ? HIGH : LOW);
  digitalWrite(TILT_LED, worst >= TILT_LIMIT_DEG ? HIGH : LOW);

  Serial.print("X ");
  Serial.print(tiltX, 1);
  Serial.print("  Y ");
  Serial.println(tiltY, 1);
  delay(100);
}
