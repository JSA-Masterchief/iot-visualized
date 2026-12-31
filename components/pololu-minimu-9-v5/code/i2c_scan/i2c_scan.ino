// I2C scan for the MinIMU-9 boards. Prints every device address found on the bus.
// Wiring: VIN -> 5V, GND -> GND, SDA -> SDA, SCL -> SCL. SA0 is left unwired (pulled high on the board).
// No library is needed: it uses the Wire library that ships with the Uno core.

#include <Wire.h>

void setup() {
  Serial.begin(9600);
  Wire.begin();
}

void loop() {
  int found = 0;
  for (byte addr = 1; addr < 127; addr++) {
    Wire.beginTransmission(addr);
    if (Wire.endTransmission() == 0) {
      Serial.print("Device at 0x");
      if (addr < 16) Serial.print('0');
      Serial.println(addr, HEX);
      found++;
    }
  }
  if (found == 0) Serial.println("No I2C devices found");
  Serial.println("---");
  delay(2000);
}
