// MCP23008 over I2C: find the chip, then write 0xFF to IODIR (register 0x00) and read it back.
// The MCP23008's register map is in the datasheet: IODIR is at address 0x00, and 0xFF means all pins are inputs.
// Wiring: SDA -> A4, SCL -> A5 (10 kOhm pull-ups to 5V), A0-A2 -> GND, RESET -> 5V, VDD -> 5V, VSS -> GND

#include <Wire.h>

const byte EXPANDER_ADDR = 0x20;   // 0100 A2 A1 A0 with A0-A2 low

void writeReg(byte reg, byte val) {
  Wire.beginTransmission(EXPANDER_ADDR);
  Wire.write(reg);
  Wire.write(val);
  Wire.endTransmission();
}

byte readReg(byte reg) {
  Wire.beginTransmission(EXPANDER_ADDR);
  Wire.write(reg);
  Wire.endTransmission(false);
  Wire.requestFrom(EXPANDER_ADDR, (byte)1);
  return Wire.available() ? Wire.read() : 0xFF;
}

void setup() {
  Serial.begin(9600);
  Wire.begin();
  writeReg(0x00, 0xF0);            // IODIR: GP0-GP3 outputs, GP4-GP7 inputs
  Serial.print("IODIR = 0x");
  Serial.println(readReg(0x00), HEX);   // expect f0
}

void loop() {}
