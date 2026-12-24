// 24LC256 over I2C: write a byte, wait for the write cycle, read it back.
// Wiring: SDA -> A4, SCL -> A5, A0-A2 and WP -> GND, VCC -> 5V, VSS -> GND

#include <Wire.h>

const byte EEPROM_ADDR = 0x50;

void writeByte(unsigned int addr, byte val) {
  Wire.beginTransmission(EEPROM_ADDR);
  Wire.write(addr >> 8);
  Wire.write(addr & 0xFF);
  Wire.write(val);
  Wire.endTransmission();
  delay(5);                         // write cycle time
}

byte readByte(unsigned int addr) {
  Wire.beginTransmission(EEPROM_ADDR);
  Wire.write(addr >> 8);
  Wire.write(addr & 0xFF);
  Wire.endTransmission();
  Wire.requestFrom(EEPROM_ADDR, (byte)1);
  return Wire.available() ? Wire.read() : 0xFF;
}

void setup() {
  Serial.begin(9600);
  Wire.begin();
  writeByte(1234, 42);
  Serial.print("read back: ");
  Serial.println(readByte(1234));     // 42, even after a power cycle
}

void loop() {}
