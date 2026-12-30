// MCP4017 on the Uno I2C bus: scans the bus and prints every address that answers.
// The MCP4017 has a fixed 7-bit address (datasheet section 5.2.9), so the scan finds exactly one.
#include <Wire.h>

void setup() {
  Serial.begin(9600);
  Wire.begin();
}

void loop() {
  for (uint8_t a = 1; a < 127; a++) {
    Wire.beginTransmission(a);
    if (Wire.endTransmission() == 0) {
      Serial.print("device at 0x");
      Serial.println(a, HEX);
    }
  }
  delay(2000);
}
