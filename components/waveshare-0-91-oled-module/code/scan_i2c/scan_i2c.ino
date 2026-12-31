// Scan the I2C bus and print the address of the display.
// Library-free: uses only the Wire library that ships with the Arduino core.
#include <Wire.h>

void setup() {
  Serial.begin(9600);
  Wire.begin();
  Serial.println("Scanning the I2C bus...");
}

void loop() {
  int found = 0;
  for (byte addr = 1; addr < 127; addr++) {
    Wire.beginTransmission(addr);
    if (Wire.endTransmission() == 0) {
      Serial.print("Device at 0x");
      if (addr < 16) Serial.print("0");
      Serial.println(addr, HEX);
      found++;
    }
  }
  if (found == 0) Serial.println("No device found. Check VCC, GND, SDA and SCL.");
  Serial.println("Scan done.");
  delay(3000);
}
