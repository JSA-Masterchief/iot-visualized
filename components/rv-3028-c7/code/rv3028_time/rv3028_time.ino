// RV-3028-C7 over I2C: read the clock registers and print the time.
// The I2C address is 0x52 (7-bit, datasheet "Slave Address": 1010010b). Registers 0x00 to 0x06 hold
// seconds, minutes, hours, weekday, date, month, year, all in BCD.
// Wiring: SDA -> A4, SCL -> A5 (10 kOhm pull-ups to 5V), VDD -> 5V, VSS -> GND, VBACKUP -> VSS through 10 kOhm
// (datasheet: tie it that way when no backup supply is used), EVI -> GND, INT and CLKOUT left open.

#include <Wire.h>

const byte RTC_ADDR = 0x52;

byte bcd(byte v) { return (v >> 4) * 10 + (v & 0x0F); }

void setup() {
  Serial.begin(9600);
  Wire.begin();
}

void loop() {
  Wire.beginTransmission(RTC_ADDR);
  Wire.write(0x00);                       // start at the seconds register
  if (Wire.endTransmission() != 0) {
    Serial.println("no answer at 0x52: check wiring and pull-ups");
    delay(1000);
    return;
  }
  Wire.requestFrom(RTC_ADDR, (byte)3);
  byte sec = Wire.read() & 0x7F;
  byte min = Wire.read() & 0x7F;
  byte hr  = Wire.read() & 0x3F;
  Serial.print(bcd(hr)); Serial.print(':');
  Serial.print(bcd(min)); Serial.print(':');
  Serial.println(bcd(sec));
  delay(1000);
}
