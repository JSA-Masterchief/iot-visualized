// Scan the I2C bus for the BME688 at 0x76 or 0x77 and read its chip ID register (0xD0).
// The BME688 datasheet gives chip_id at 0xD0 with a reset value of 0x61.
// Wiring (Uno): 5V -> 5V, GND -> GND_1, SDA -> SDA, SCL -> SCL.
#include <Wire.h>

const uint8_t CHIP_ID_REG = 0xD0;

uint8_t readRegister(uint8_t addr, uint8_t reg) {
  Wire.beginTransmission(addr);
  Wire.write(reg);
  Wire.endTransmission(false);
  Wire.requestFrom(addr, (uint8_t)1);
  return Wire.available() ? Wire.read() : 0;
}

void setup() {
  Serial.begin(9600);
  Wire.begin();
}

void loop() {
  for (uint8_t addr = 0x76; addr <= 0x77; addr++) {
    Wire.beginTransmission(addr);
    if (Wire.endTransmission() == 0) {
      uint8_t id = readRegister(addr, CHIP_ID_REG);
      Serial.print("Found a sensor at 0x");
      Serial.print(addr, HEX);
      Serial.print(", chip ID 0x");
      Serial.println(id, HEX);
    }
  }
  delay(2000);
}
