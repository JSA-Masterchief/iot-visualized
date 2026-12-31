// Unit HEX: 37 SK6812 LEDs, data on the Grove yellow wire (LED Signal).
// Library: FastLED (the docs' software list names it).
// Wiring: Grove black to GND, red to 5V, yellow (LED Signal) to D6. The white wire is not connected.
#include <FastLED.h>

#define DATA_PIN 6
#define NUM_LEDS 37

CRGB leds[NUM_LEDS];

void setup() {
  FastLED.addLeds<SK6812, DATA_PIN, GRB>(leds, NUM_LEDS);
  FastLED.setBrightness(40);
}

void loop() {
  static uint8_t lit = 0;
  fill_solid(leds, NUM_LEDS, CRGB::Black);
  leds[lit] = CRGB::Blue;
  FastLED.show();
  lit = (lit + 1) % NUM_LEDS;
  delay(120);
}
