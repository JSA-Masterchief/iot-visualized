// MPU-6050 tilt indicator: the accelerometer angle from flat is shown; the LED on D9 lights past 30 degrees.
// Wiring: VIN -> 5V, GND -> GND_1, SCL -> A5, SDA -> A4
//         LED anode -> 220 Ohm -> D9, cathode -> GND_2
// Library: Wire (built in). The sensor is at address 0x68 (AD0 low).

#include <Wire.h>

const byte MPU = 0x68;
const int LED_PIN = 9;
const float TILT_DEG = 30.0;

void writeReg(byte reg, byte val) {
  Wire.beginTransmission(MPU);
  Wire.write(reg);
  Wire.write(val);
  Wire.endTransmission();
}

int16_t readAxis() {                  // two bytes per axis, high byte first
  byte hi = Wire.read();
  byte lo = Wire.read();
  return (int16_t)((hi << 8) | lo);
}

void setup() {
  Serial.begin(9600);
  pinMode(LED_PIN, OUTPUT);
  Wire.begin();
  writeReg(0x6B, 0);                  // PWR_MGMT_1: take the chip out of sleep
}

void loop() {
  Wire.beginTransmission(MPU);
  Wire.write(0x3B);                   // ACCEL_XOUT_H: six bytes of acceleration follow
  Wire.endTransmission(false);
  Wire.requestFrom(MPU, (byte)6);

  int16_t ax = readAxis();
  int16_t ay = readAxis();
  int16_t az = readAxis();

  // at the default +-2 g range, 16384 counts is 1 g
  float x = ax / 16384.0;
  float y = ay / 16384.0;
  float z = az / 16384.0;

  // angle from flat: 0 when lying flat, 90 when standing on its edge
  float tilt = atan2(sqrt(x * x + y * y), z) * 180.0 / PI;
  bool tilted = tilt > TILT_DEG;
  digitalWrite(LED_PIN, tilted ? HIGH : LOW);

  Serial.print("tilt ");
  Serial.print(tilt, 1);
  Serial.println(tilted ? " deg  TILTED" : " deg");
  delay(100);
}
