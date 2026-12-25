// Find the HP303B and read its product and revision ID register (0x0D) over I2C (no library).
// Address 0x77 by default, 0x76 when SDO is tied to GND (HP303B datasheet and shield schematic).
// The reset value of register 0x0D is 0x10 (HP303B datasheet, register table).
#include <Wire.h>

const uint8_t ADDRS[2] = {0x77, 0x76};
const uint8_t ID_REG = 0x0D;

bool readReg(uint8_t addr, uint8_t reg, uint8_t &value) {
  Wire.beginTransmission(addr);
  Wire.write(reg);
  if (Wire.endTransmission(false) != 0) {
    return false;
  }
  if (Wire.requestFrom(addr, (uint8_t)1) != 1) {
    return false;
  }
  value = Wire.read();
  return true;
}

void setup() {
  Serial.begin(115200);
  Wire.begin();
}

void loop() {
  bool found = false;
  for (int i = 0; i < 2; i++) {
    uint8_t id = 0;
    if (readReg(ADDRS[i], ID_REG, id)) {
      Serial.print("HP303B answers at 0x");
      Serial.print(ADDRS[i], HEX);
      Serial.print(", ID register = 0x");
      Serial.println(id, HEX);
      found = true;
    }
  }
  if (!found) {
    Serial.println("No HP303B found. Check the wiring and jumper SJ1.");
  }
  delay(3000);
}
