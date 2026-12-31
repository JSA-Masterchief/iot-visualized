// Scan the I2C bus and print each address that answers. Library-free: only Wire.
// LTC4316 address translator.
// With a sensor on the output side you should see its address with the translated bits flipped; the translator itself does not answer.
// Wiring: VIN -> 5V, GND -> GND, SCL -> SCL, SDA -> SDA.

#include <Wire.h>

void setup() {
  Serial.begin(9600);
  Wire.begin();
}

void loop() {
  int found = 0;
  for (byte a = 1; a < 127; a++) {
    Wire.beginTransmission(a);
    if (Wire.endTransmission() == 0) {
      Serial.print("device at 0x");
      if (a < 16) Serial.print('0');
      Serial.println(a, HEX);
      found++;
    }
  }
  if (!found) Serial.println("nothing found: check power, GND, SDA and SCL");
  Serial.println();
  delay(3000);
}
