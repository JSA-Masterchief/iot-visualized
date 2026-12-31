// Scan the I2C bus and print each address that answers. Library-free: only Wire.
// Adafruit USB Type C PD HUSB238 breakout.
// Expect 0x08. The board has no I2C pullups: the Uno's own pullups are weak but usually enough for a scan.
// Wiring: SCL -> SCL, SDA -> SDA, GND -> GND; the board is powered by its own PD adapter, not by the Uno.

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
