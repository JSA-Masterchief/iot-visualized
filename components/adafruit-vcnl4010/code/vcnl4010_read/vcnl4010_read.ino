// Read the VCNL4010 proximity and ambient light registers directly over I2C. Library-free: only Wire.
// Wiring: VIN -> 5V, GND -> GND, SCL -> SCL, SDA -> SDA. Address 0x13.

#include <Wire.h>

const byte ADDR = 0x13;

void write8(byte reg, byte val) {
  Wire.beginTransmission(ADDR);
  Wire.write(reg);
  Wire.write(val);
  Wire.endTransmission();
}

int read16(byte reg) {
  Wire.beginTransmission(ADDR);
  Wire.write(reg);
  Wire.endTransmission(false);
  Wire.requestFrom(ADDR, (byte)2);
  int hi = Wire.read();
  int lo = Wire.read();
  return (hi << 8) | lo;
}

void setup() {
  Serial.begin(9600);
  Wire.begin();
  write8(0x80, 0x07);        // command register: enable on-demand proximity and ambient light
}

void loop() {
  write8(0x80, 0x1F);        // start one proximity and one ambient measurement
  delay(10);
  Serial.print("proximity: ");
  Serial.print(read16(0x87));
  Serial.print("  ambient: ");
  Serial.println(read16(0x85));
  delay(300);
}
