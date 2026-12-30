// ADS1219 on the Uno I2C bus (A0 and A1 on GND, address 0x40). Resets the chip, starts a single-shot conversion
// with the power-on defaults (AIN0 - AIN1, gain 1), then reads the 24-bit result with RDATA.
#include <Wire.h>

const uint8_t ADDR = 0x40;

void command(uint8_t c) {
  Wire.beginTransmission(ADDR);
  Wire.write(c);
  Wire.endTransmission();
}

long readData() {
  command(0x10);                       // RDATA
  Wire.requestFrom(ADDR, (uint8_t)3);
  long v = Wire.read();
  v = (v << 8) | Wire.read();
  v = (v << 8) | Wire.read();
  if (v & 0x800000) v |= 0xFF000000;   // sign-extend the 24-bit value
  return v;
}

void setup() {
  Serial.begin(9600);
  Wire.begin();
  command(0x06);                       // RESET
  delay(1);
}

void loop() {
  command(0x08);                       // START/SYNC
  delay(100);
  Serial.println(readData());
  delay(500);
}
