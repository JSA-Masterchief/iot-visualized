// Unit NeoFlash: 192 WS2812 LEDs (24 x 8) on the yellow wire (LED Signal); the PIR output on the white wire.
// Library: FastLED (the docs' software list names it).
// Wiring: Grove black to GND, red to 5V, yellow (LED Signal) to D6, white (PIR Input) to D7.
// The panel is driven as one strip here; the 24 x 8 layout is not mapped.
#include <FastLED.h>

#define DATA_PIN 6
#define PIR_PIN 7
#define NUM_LEDS 192

CRGB leds[NUM_LEDS];

void setup() {
  FastLED.addLeds<WS2812, DATA_PIN, GRB>(leds, NUM_LEDS);
  pinMode(PIR_PIN, INPUT);
}

void loop() {
  static uint8_t hue = 0;
  FastLED.setBrightness(digitalRead(PIR_PIN) ? 60 : 10);
  fill_rainbow(leds, NUM_LEDS, hue, 2);
  FastLED.show();
  hue++;
  delay(30);
}
