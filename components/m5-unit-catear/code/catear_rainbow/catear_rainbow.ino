// Unit CatEar: 118 SK6812 LEDs, data on the Grove yellow wire (LED Signal).
// Library: FastLED (the docs' software list names it).
// Wiring: Grove black to GND, red to 5V, yellow (LED Signal) to D6. The white wire is NC.
#include <FastLED.h>

#define DATA_PIN 6
#define NUM_LEDS 118

CRGB leds[NUM_LEDS];

void setup() {
  FastLED.addLeds<SK6812, DATA_PIN, GRB>(leds, NUM_LEDS);
  FastLED.setBrightness(30);
}

void loop() {
  static uint8_t hue = 0;
  fill_rainbow(leds, NUM_LEDS, hue, 3);
  FastLED.show();
  hue++;
  delay(20);
}
