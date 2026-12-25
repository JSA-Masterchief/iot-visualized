// Read the ambient light level from the BH1750FVI once a second (no library).
// Address 0x23 when ADR is low (jumper J2 open); 0x5C when J2 ties ADR to 3V3 (BH1750FVI datasheet).
// Opcodes: 0x01 power on, 0x10 continuous high-resolution mode (datasheet instruction set).
// Light in lux = raw count / 1.2 (datasheet, default measurement time register).
#include <Wire.h>

const uint8_t BH1750_ADDR = 0x23;

void sendOpcode(uint8_t op) {
  Wire.beginTransmission(BH1750_ADDR);
  Wire.write(op);
  Wire.endTransmission();
}

void setup() {
  Serial.begin(115200);
  Wire.begin();
  sendOpcode(0x01);                   // power on
  sendOpcode(0x10);                   // continuous high-resolution mode
}

void loop() {
  delay(180);                         // the typical measurement time is 120 ms; 180 ms is a safe wait
  if (Wire.requestFrom(BH1750_ADDR, (uint8_t)2) != 2) {
    Serial.println("No reply from BH1750. Check J2 and the wiring.");
    delay(1000);
    return;
  }
  uint8_t hi = Wire.read();
  uint8_t lo = Wire.read();
  uint16_t raw = ((uint16_t)hi << 8) | lo;
  float lux = raw / 1.2;
  Serial.print("Light: ");
  Serial.print(lux, 1);
  Serial.println(" lx");
  delay(1000);
}
