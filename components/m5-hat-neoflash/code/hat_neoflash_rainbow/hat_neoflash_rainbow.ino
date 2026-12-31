// Hat NeoFlash: a rainbow across 126 WS2812 LEDs on the DATA pin.
// Hat on an M5StickC (ESP32). The pins below are the Hat-Bus names from the docs; the GPIO numbers are set by the
// defines, so check them against the M5StickC pin table on the docs before you wire anything.
// Library: FastLED (the docs' software list names it).
#include <FastLED.h>

#define DATA_PIN 26   // set to the StickC pin wired to DATA
#define NUM_LEDS 126

CRGB leds[NUM_LEDS];

void setup() {
  FastLED.addLeds<WS2812, DATA_PIN, GRB>(leds, NUM_LEDS);
  FastLED.setBrightness(30);
}

void loop() {
  static uint8_t hue = 0;
  fill_rainbow(leds, NUM_LEDS, hue, 3);
  FastLED.show();
  hue++;
  delay(20);
}
