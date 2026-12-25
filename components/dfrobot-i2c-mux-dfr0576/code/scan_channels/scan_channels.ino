// Scan each channel of the DFR0576 in turn and print the I2C addresses found on it.
// The control register at 0x70 takes one byte: bit n high turns on channel n (TCA9548A datasheet).
#include <Wire.h>

const byte MUX_ADDR = 0x70;

void selectChannel(byte mask) {
  Wire.beginTransmission(MUX_ADDR);
  Wire.write(mask);
  Wire.endTransmission();
}

void setup() {
  Wire.begin();
  Serial.begin(9600);
}

void loop() {
  for (byte ch = 0; ch < 8; ch++) {
    selectChannel(1 << ch);
    Serial.print("channel ");
    Serial.print(ch);
    Serial.print(": ");
    int found = 0;
    for (byte addr = 8; addr < 120; addr++) {
      if (addr == MUX_ADDR) {
        continue;
      }
      Wire.beginTransmission(addr);
      if (Wire.endTransmission() == 0) {
        Serial.print("0x");
        Serial.print(addr, HEX);
        Serial.print(" ");
        found++;
      }
    }
    if (found == 0) {
      Serial.print("none");
    }
    Serial.println();
  }
  selectChannel(0);
  Serial.println("---");
  delay(3000);
}
