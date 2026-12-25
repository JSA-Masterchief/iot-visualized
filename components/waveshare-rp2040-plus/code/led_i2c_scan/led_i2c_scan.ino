// Blink the on-board LED and scan the I2C0 bus on the RP2040-Plus.
// The core variant file (arduino-pico 6.5.0, variants/waveshare_rp2040_plus/pins_arduino.h) defines the LED
// as GP25 (PIN_LED) and the I2C0 pins as GP8 (SDA) and GP9 (SCL), which match the pinout drawing.
// No library is used: Wire is part of the core.

#include <Wire.h>

void setup() {
  pinMode(LED_BUILTIN, OUTPUT);
  Serial.begin(115200);
  Wire.begin();
  Serial.println("RP2040-Plus I2C scan on GP8 (SDA) and GP9 (SCL)");
}

void loop() {
  digitalWrite(LED_BUILTIN, HIGH);
  int found = 0;
  for (byte addr = 1; addr < 127; addr++) {
    Wire.beginTransmission(addr);
    if (Wire.endTransmission() == 0) {
      Serial.print("found device at 0x");
      Serial.println(addr, HEX);
      found++;
    }
  }
  Serial.print("devices: ");
  Serial.println(found);
  digitalWrite(LED_BUILTIN, LOW);
  delay(1000);
}
