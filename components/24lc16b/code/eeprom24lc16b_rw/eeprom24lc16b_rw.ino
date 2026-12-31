// 24LC16B over I2C
// Write one byte at address 100 and read it back. This chip has a 1-byte word address
// plus three block bits B2 B1 B0 in the control byte (addresses 0x50 to 0x57).
// Wiring: SDA -> A4, SCL -> A5 (10 kOhm pull-ups to 5V), WP -> GND, VCC -> 5V, VSS -> GND

#include <Wire.h>

const byte BASE = 0x50;   // control code 1010, then the block/address bits

void writeByte(unsigned int addr, byte val) {
  Wire.beginTransmission((uint8_t)(BASE | ((addr >> 8) & 0x07)));
  Wire.write(addr & 0xFF);
  Wire.write(val);
  Wire.endTransmission();
  delay(6);               // write cycle: wait it out (3 ms typical, 5 ms max)
}

byte readByte(unsigned int addr) {
  Wire.beginTransmission((uint8_t)(BASE | ((addr >> 8) & 0x07)));
  Wire.write(addr & 0xFF);
  Wire.endTransmission();
  Wire.requestFrom((byte)(BASE | ((addr >> 8) & 0x07)), (byte)1);
  return Wire.available() ? Wire.read() : 0xFF;
}

void setup() {
  Serial.begin(9600);
  Wire.begin();
  writeByte(100, 42);
  Serial.print("read back: ");
  Serial.println(readByte(100));   // 42
}

void loop() {}
