// PCA9685 over I2C: fade channel 0 up and down.
// Default address 0x40 with A0-A5 low. Registers (datasheet section 7.3): MODE1 0x00, LED0_ON_L 0x06, PRE_SCALE 0xFE.
// Wiring: SDA -> A4, SCL -> A5 (10 kOhm pull-ups to 5V), VDD -> 5V, VSS -> GND, A0-A5 -> GND, OE -> GND,
// an LED with a 330 Ohm resistor from LED0 to GND is not enough for a sink: put the LED between VDD and LED0 instead
// (the output can sink 25 mA, so use a series resistor of about 330 Ohm at 5 V).

#include <Wire.h>

const byte PCA = 0x40;

void write8(byte reg, byte val) {
  Wire.beginTransmission(PCA);
  Wire.write(reg);
  Wire.write(val);
  Wire.endTransmission();
}

void setPWM(byte ch, uint16_t on, uint16_t off) {
  Wire.beginTransmission(PCA);
  Wire.write(0x06 + 4 * ch);
  Wire.write(on & 0xFF);
  Wire.write(on >> 8);
  Wire.write(off & 0xFF);
  Wire.write(off >> 8);
  Wire.endTransmission();
}

void setup() {
  Wire.begin();
  write8(0x00, 0x10);        // MODE1: sleep, so PRE_SCALE can be written
  write8(0xFE, 121);         // prescale 121 -> about 50 Hz (25 MHz / (4096 x 50) - 1, datasheet 7.3.5)
  write8(0x00, 0x20);        // MODE1: wake up, auto-increment on
  delay(5);
}

void loop() {
  for (int v = 0; v <= 4095; v += 64) { setPWM(0, 0, v); delay(5); }
  for (int v = 4095; v >= 0; v -= 64) { setPWM(0, 0, v); delay(5); }
}
