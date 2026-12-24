// MCP23017 without a library: make port A outputs and walk a bit across it.
// Wiring: SCL -> A5, SDA -> A4, VDD -> 5V, VSS -> GND, A0-A2 -> GND (address 0x20), RESET -> 5V
//         GPA0..GPA7 -> 1 kOhm -> LEDs -> GND

#include <Wire.h>

const byte ADDR = 0x20;
const byte IODIRA = 0x00, GPIOA = 0x12;

void writeReg(byte reg, byte val) {
  Wire.beginTransmission(ADDR);
  Wire.write(reg);
  Wire.write(val);
  Wire.endTransmission();
}

void setup() {
  Wire.begin();
  writeReg(IODIRA, 0x00);           // all of port A to outputs
}

void loop() {
  for (int b = 0; b < 8; b++) {
    writeReg(GPIOA, 1 << b);
    delay(120);
  }
}
