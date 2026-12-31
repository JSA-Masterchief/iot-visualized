// Tilt mouse: an ADXL345 on the I2C pins steers the pointer. The button clicks;
// holding it for a second pauses or resumes tilt control (LED on = active).
#include <Wire.h>
#include <Mouse.h>

const byte ADXL_ADDR = 0x53;
const byte CLICK_BTN = 2;
const byte LED_PIN = 3;
const float TILT_RANGE = 0.6;    // g at which the pointer moves at full speed
const int MAX_STEP = 10;         // pixels per update at full tilt
const int DEAD = 2;              // pixels of drift to ignore

bool active = true;
int lastBtn = HIGH;
unsigned long downAt = 0;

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

int stepFor(float g) {
  float n = g / TILT_RANGE;
  n = constrain(n, -1.0, 1.0);
  int s = (int)(n * MAX_STEP);
  if (abs(s) < DEAD) return 0;
  return s;
}

void setup() {
  Wire.begin();
  adxlWrite(0x31, 0x08);   // full resolution, +-2 g
  adxlWrite(0x2D, 0x08);   // measure mode
  pinMode(CLICK_BTN, INPUT_PULLUP);
  pinMode(LED_PIN, OUTPUT);
  Mouse.begin();
}

void loop() {
  int b = digitalRead(CLICK_BTN);
  if (lastBtn == HIGH && b == LOW) downAt = millis();
  if (lastBtn == LOW && b == HIGH) {
    if (millis() - downAt >= 1000) {
      active = !active;
      delay(300);
    } else if (active) {
      Mouse.click(MOUSE_LEFT);
    }
  }
  lastBtn = b;
  digitalWrite(LED_PIN, active ? HIGH : LOW);

  if (active) {
    float ax = readAxis(0x32) / 256.0;   // X: 256 counts per g at full resolution
    float ay = readAxis(0x34) / 256.0;   // Y
    int dx = stepFor(ax);
    int dy = stepFor(ay);
    if (dx || dy) Mouse.move(dx, dy, 0);
  }
  delay(20);
}
