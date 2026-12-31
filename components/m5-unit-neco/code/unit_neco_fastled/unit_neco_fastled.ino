// Unit Neco: 35 WS2812C-2020 LEDs in a cat-ear shape, data on the Grove yellow wire (DATA), button on white (BTN).
// Library: FastLED (Arduino Library Manager name "FastLED").
// The docs recommend a brightness around 20 and say not to keep the LEDs fully lit for long periods.
// Wiring: Grove black to GND, red to 5V, yellow (DATA) to D6. The BTN wire is not read in this sketch: the docs do
// not give its logic level.
#include <FastLED.h>

#define DATA_PIN 6
#define NUM_LEDS 35

CRGB leds[NUM_LEDS];

void setup() {
  FastLED.addLeds<WS2812, DATA_PIN, GRB>(leds, NUM_LEDS);
  FastLED.setBrightness(20);
}

void loop() {
  static uint8_t hue = 0;
  fill_solid(leds, NUM_LEDS, CHSV(hue, 255, 255));
  FastLED.show();
  hue++;
  delay(40);
}
