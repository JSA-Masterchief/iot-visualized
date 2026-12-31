// Self-levelling platform: an ADXL345 measures tilt about the X axis and a servo pushes back.
// The button (D34) sets the current tilt as level. The sketch reads the chip over I2C directly.
#include <Wire.h>
#include <Servo.h>

const byte ADXL_ADDR = 0x53;
const byte SERVO_PIN = 9;
const byte BTN = 34;
const float GAIN = 1.5;          // servo degrees per degree of tilt
const int CENTRE = 90;
const int MIN_ANGLE = 40;
const int MAX_ANGLE = 140;

Servo tiltServo;
float zeroDeg = 0;
float smoothServo = CENTRE;
int lastBtn = HIGH;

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

// Tilt about X in degrees, from the gravity vector.
float tiltDegrees() {
  float ax = readAxis(0x32) / 256.0;   // full resolution, +-2 g: 256 counts per g
  float az = readAxis(0x36) / 256.0;
  return atan2(ax, az) * 57.2958;
}

void setup() {
  Wire.begin();
  adxlWrite(0x31, 0x08);   // full resolution, +-2 g
  adxlWrite(0x2D, 0x08);   // measure mode
  pinMode(BTN, INPUT_PULLUP);
  tiltServo.attach(SERVO_PIN);
  tiltServo.write(CENTRE);
  Serial.begin(9600);
  delay(200);
  zeroDeg = tiltDegrees();
}

void loop() {
  int b = digitalRead(BTN);
  if (lastBtn == HIGH && b == LOW) {
    zeroDeg = tiltDegrees();
    Serial.println("level set");
    delay(200);
  }
  lastBtn = b;

  float err = tiltDegrees() - zeroDeg;
  float target = constrain(CENTRE - GAIN * err, MIN_ANGLE, MAX_ANGLE);
  smoothServo += (target - smoothServo) * 0.2;   // ease toward the target
  tiltServo.write((int)smoothServo);

  Serial.print("tilt error ");
  Serial.println(err, 1);
  delay(50);
}
