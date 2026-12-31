// Look for the BMP280 on the I2C bus at 0x76 or 0x77 and read its chip-ID register (0xD0).
// Joy-IT's I2C wiring ties CSB and SDO to 3.3 V; the module is a 3.3 V part, so power it from 3V3 and use a level shifter on SDA/SCL.
#include <Wire.h>

byte readReg(byte addr, byte reg) {
  Wire.beginTransmission(addr);
  Wire.write(reg);
  Wire.endTransmission(false);
  Wire.requestFrom((int)addr, 1);
  return Wire.available() ? Wire.read() : 0xFF;
}

void setup() {
  Serial.begin(9600);
  Wire.begin();
  const byte addrs[2] = {0x76, 0x77};
  for (byte i = 0; i < 2; i++) {
    Wire.beginTransmission(addrs[i]);
    if (Wire.endTransmission() == 0) {
      Serial.print("BMP280 answers at 0x");
      Serial.print(addrs[i], HEX);
      Serial.print(", chip ID register = 0x");
      Serial.println(readReg(addrs[i], 0xD0), HEX);
    }
  }
}

void loop() {
}
