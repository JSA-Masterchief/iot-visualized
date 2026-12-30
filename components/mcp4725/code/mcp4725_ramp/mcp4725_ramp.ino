// MCP4725 12-bit DAC on the Uno I2C bus. Writes a rising ramp with the "fast mode" command
// (two bytes: 0 0 PD1 PD0 D11..D8, then D7..D0). A0 is tied to GND, so the address is 0x60 for an A0 part.
#include <Wire.h>

const uint8_t ADDR = 0x60;

void writeDac(uint16_t value) {
  Wire.beginTransmission(ADDR);
  Wire.write((value >> 8) & 0x0F);
  Wire.write(value & 0xFF);
  Wire.endTransmission();
}

void setup() {
  Serial.begin(9600);
  Wire.begin();
}

void loop() {
  for (uint16_t v = 0; v < 4096; v += 256) {
    writeDac(v);
    Serial.print("code = ");
    Serial.println(v);
    delay(200);
  }
}
