// Unit RGB LED: a strip of SK6812 LEDs on the Grove port's yellow wire (LED Signal).
// Library: FastLED (Arduino Library Manager name "FastLED"; the docs' software list names it).
// Wiring: Grove black to GND, red to 5V, yellow (LED Signal) to D6. The white wire is not connected.
// NUM_LEDS: the docs give the strip's length but not the LED count, so set it to the LEDs on your piece.
#include <FastLED.h>

#define DATA_PIN 6
#define NUM_LEDS 30

CRGB leds[NUM_LEDS];

void setup() {
  FastLED.addLeds<WS2812, DATA_PIN, GRB>(leds, NUM_LEDS);
  FastLED.setBrightness(40);
}

void loop() {
  static uint8_t hue = 0;
  fill_rainbow(leds, NUM_LEDS, hue, 7);
  FastLED.show();
  hue++;
  delay(20);
}
