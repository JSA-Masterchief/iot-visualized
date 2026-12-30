// 24LC512 over I2C
// Write a byte at address 1000 (two address bytes), wait for the write cycle, read it back.
// Address bytes are 16 bits wide, so the chip is addressed with two bytes.
// Wiring: SDA -> A4, SCL -> A5 (10 kOhm pull-ups to 5V), A0-A2 and WP -> GND, VCC -> 5V, VSS -> GND

#include <Wire.h>

const byte EEPROM_ADDR = 0x50;   // 1010 A2 A1 A0 with A0-A2 low

void writeByte(unsigned int addr, byte val) {
  Wire.beginTransmission(EEPROM_ADDR);
  Wire.write(addr >> 8);
  Wire.write(addr & 0xFF);
  Wire.write(val);
  Wire.endTransmission();
  delay(5);                       // write cycle time, 5 ms max (datasheet)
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
  writeByte(1000, 77);
  Serial.print("read back: ");
  Serial.println(readByte(1000));   // 77
}

void loop() {}
