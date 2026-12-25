// Unit RGB: colour chase
// Lights the unit's three LEDs one at a time. Library: FastLED (Library Manager name "FastLED").
// The unit uses SK6812 LEDs. This sketch uses FastLED's WS2812B driver, which uses the same one-wire
// timing; if the colours come out in the wrong order, change GRB to RGB.
// Wiring: LED Signal -> D2
#include <FastLED.h>

#define NUM_LEDS 3
#define DATA_PIN 2
CRGB leds[NUM_LEDS];

void setup() {
  FastLED.addLeds<WS2812B, DATA_PIN, GRB>(leds, NUM_LEDS);
  FastLED.setBrightness(40);
}

void loop() {
  for (int i = 0; i < NUM_LEDS; i++) {
    fill_solid(leds, NUM_LEDS, CRGB::Black);
    leds[i] = CRGB::Red;
    FastLED.show();
    delay(400);
  }
}
