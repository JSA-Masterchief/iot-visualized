// Atomic Audio-3.5 Base: I2C scan on the Atom host.
// Scans the I2C bus of the Atom host and prints each address that answers.
// Expected on this base: the PI4IOE5V6408 GPIO expander at 0x43 (docs PinMap).
// SDA_PIN and SCL_PIN are the ESP32 default I2C pins. Change them to the host's pins from the docs page.
#include <Wire.h>

#define SDA_PIN 21
#define SCL_PIN 22

void setup() {
  Serial.begin(115200);
  Wire.begin(SDA_PIN, SCL_PIN);
  delay(500);
  Serial.println("I2C scan starting");
}

void loop() {
  int found = 0;
  for (uint8_t addr = 1; addr < 127; addr++) {
    Wire.beginTransmission(addr);
    if (Wire.endTransmission() == 0) {
      Serial.print("Found device at 0x");
      if (addr < 16) Serial.print("0");
      Serial.println(addr, HEX);
      found++;
    }
  }
  if (found == 0) Serial.println("Nothing found. Check the base is on the Atom and the pins are right.");
  Serial.println("---");
  delay(3000);
}
