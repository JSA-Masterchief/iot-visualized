// MCP7940N over I2C: read the seconds register and print the time-of-second in BCD.
// Address 0x6F (7-bit). The seconds register is at 0x00.
// Wiring: SDA -> A4, SCL -> A5 (10 kOhm pull-ups to 5V), VCC -> 5V, GND -> GND. Needs a 32.768 kHz crystal on the X/OSC pins.

#include <Wire.h>

const byte RTC_ADDR = 0x6F;

byte bcdToDec(byte b) {
  return (b >> 4) * 10 + (b & 0x0F);
}

void setup() {
  Serial.begin(9600);
  Wire.begin();
  Wire.beginTransmission(RTC_ADDR);
  Wire.write(0x00);   // seconds register
  Wire.endTransmission(false);
  Wire.requestFrom(RTC_ADDR, (byte)1);
  byte raw = Wire.available() ? Wire.read() : 0;
  Serial.print("seconds: ");
  Serial.println(bcdToDec(raw & 0x7F));   // mask the flag bit
  // the ST bit (bit 7) must be set to run the clock
}

void loop() {}
