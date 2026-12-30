// INA226 on the Uno I2C bus. A0 and A1 are tied to GND, so the address is 0x40 (datasheet table 6-2).
// Reads the manufacturer ID register (FEh), which holds 0x5449 on a genuine INA226.
#include <Wire.h>

const uint8_t ADDR = 0x40;

uint16_t readReg(uint8_t reg) {
  Wire.beginTransmission(ADDR);
  Wire.write(reg);
  Wire.endTransmission(false);
  Wire.requestFrom(ADDR, (uint8_t)2);
  uint16_t v = Wire.read() << 8;
  v |= Wire.read();
  return v;
}

void setup() {
  Serial.begin(9600);
  Wire.begin();
}

void loop() {
  Serial.print("manufacturer ID = 0x");
  Serial.println(readReg(0xFE), HEX);
  delay(1000);
}
