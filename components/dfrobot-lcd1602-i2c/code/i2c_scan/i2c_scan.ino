// Scan the I2C bus and print the address of every device that answers.
// The wiki for this module does not give its I2C address, so run this first and read the address it prints.
#include <Wire.h>

void setup() {
  Wire.begin();
  Serial.begin(9600);
  while (!Serial) {
  }
  Serial.println("I2C scan");
}

void loop() {
  int found = 0;
  for (byte addr = 1; addr < 127; addr++) {
    Wire.beginTransmission(addr);
    if (Wire.endTransmission() == 0) {
      Serial.print("found 0x");
      if (addr < 16) {
        Serial.print("0");
      }
      Serial.println(addr, HEX);
      found++;
    }
  }
  if (found == 0) {
    Serial.println("no devices found");
  }
  Serial.println("---");
  delay(3000);
}
