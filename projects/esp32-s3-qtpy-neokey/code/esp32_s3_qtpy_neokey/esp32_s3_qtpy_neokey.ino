// NeoKey 1x4 on a QT Py ESP32-S3. The NeoKey talks I2C through a seesaw chip at 0x30 (default).
// Wiring: NeoKey VIN to 3V3, M to GND, C to SCL, D to SDA. INT is left open.
#include <Wire.h>
#include "Adafruit_NeoKey_1x4.h"
#include "seesaw_neopixel.h"

const uint8_t NEOKEY_ADDR = 0x30;
Adafruit_NeoKey_1x4 neokey;

const uint32_t COLOURS[4] = {0xFF0000, 0xFFFF00, 0x00FF00, 0x00FFFF};   // red, yellow, green, cyan
uint8_t lastButtons = 0;

void setup() {
  Serial.begin(115200);
  delay(500);
  Wire.begin();

  if (!neokey.begin(NEOKEY_ADDR)) {
    Serial.println("No NeoKey at 0x30. Check SDA, SCL, 3V3 and GND.");
    while (true) delay(10);
  }
  Serial.println("NeoKey ready");

  for (uint16_t i = 0; i < 4; i++) {          // flash each pixel once to show it works
    neokey.pixels.setPixelColor(i, COLOURS[i]);
    neokey.pixels.show();
    delay(120);
    neokey.pixels.setPixelColor(i, 0);
    neokey.pixels.show();
  }
}

void loop() {
  uint8_t buttons = neokey.read();          // bit 0 = key 1 ... bit 3 = key 4
  if (buttons != lastButtons) {
    for (uint16_t i = 0; i < 4; i++) {
      bool down = buttons & (1 << i);
      bool wasDown = lastButtons & (1 << i);
      if (down && !wasDown) {
        Serial.print("Key ");
        Serial.println(i + 1);
      }
      neokey.pixels.setPixelColor(i, down ? COLOURS[i] : 0);
    }
    neokey.pixels.show();
    lastButtons = buttons;
  }
  delay(10);
}
