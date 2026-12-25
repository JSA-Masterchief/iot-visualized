// AT24C02: write 0x42 to address 0, wait for the write cycle, then read it back over I2C.
// The device address is 0x50 (1010 A2 A1 A0 with A2..A0 at GND).
// Wiring: A0, A1, A2 (1, 2, 3) -> GND, GND (4) -> GND, SDA (5) -> SDA, SCL (6) -> SCL,
//         WP (7) -> GND (writes allowed), VCC (8) -> 5V. The example wiring adds 4.7 kOhm pull-ups from SDA and SCL to 5V.
#include <Wire.h>

const byte EEPROM_ADDR = 0x50;

void writeByte(byte memAddr, byte value) {
  Wire.beginTransmission(EEPROM_ADDR);
  Wire.write(memAddr);
  Wire.write(value);
  Wire.endTransmission();
  delay(5);                       // self-timed write cycle: 5 ms max
}

byte readByte(byte memAddr) {
  Wire.beginTransmission(EEPROM_ADDR);
  Wire.write(memAddr);
  Wire.endTransmission(false);    // repeated start, then read
  Wire.requestFrom(EEPROM_ADDR, (uint8_t)1);
  return Wire.available() ? Wire.read() : 0xFF;
}

void setup() {
  Wire.begin();
  Serial.begin(9600);
  writeByte(0, 0x42);
  Serial.print("wrote 0x42 to address 0, read back 0x");
  Serial.println(readByte(0), HEX);
}

void loop() {
  delay(2000);
  Serial.print("address 0 = 0x");
  Serial.println(readByte(0), HEX);
}
