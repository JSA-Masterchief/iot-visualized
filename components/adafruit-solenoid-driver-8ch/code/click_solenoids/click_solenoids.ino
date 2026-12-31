// Click each of the eight solenoid outputs in turn through the MCP23017 on the board. Library-free: only Wire.
// Wiring: Vcc -> 5V, GND -> GND, SCL -> SCL, SDA -> SDA. Power the solenoids from the terminal block (3-24V), never from the Arduino.
// The outputs are on port A (A0-A7). Address 0x20 with no address jumpers closed.

#include <Wire.h>

const byte ADDR = 0x20;
const byte IODIRA = 0x00;
const byte GPIOA = 0x12;

void write8(byte reg, byte val) {
  Wire.beginTransmission(ADDR);
  Wire.write(reg);
  Wire.write(val);
  Wire.endTransmission();
}

void setup() {
  Wire.begin();
  write8(IODIRA, 0x00);   // port A all outputs
  write8(GPIOA, 0x00);
}

void loop() {
  for (byte i = 0; i < 8; i++) {
    write8(GPIOA, 1 << i);     // fire output i
    delay(60);
    write8(GPIOA, 0x00);
    delay(400);
  }
}
