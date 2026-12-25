// Unit Hub: scans the I2C bus behind the hub and prints each address that answers.
// Plug a sensor into one of the hub's three output ports to see it. With nothing attached, the scan finds nothing.
// Wiring: the hub's input port to the Uno: GND to GND, red to 5V, yellow to SDA, white to SCL.
#include <Wire.h>

void setup() {
  Serial.begin(9600);
  Wire.begin();
  delay(500);
  Serial.println("I2C scan starting");
}

void loop() {
  int found = 0;
  for (byte addr = 1; addr < 127; addr++) {
    Wire.beginTransmission(addr);
    if (Wire.endTransmission() == 0) {
      Serial.print("Found device at 0x");
      if (addr < 16) Serial.print("0");
      Serial.println(addr, HEX);
      found++;
    }
  }
  if (found == 0) Serial.println("Nothing found. Check the hub's input port and the wires.");
  Serial.println("---");
  delay(3000);
}
