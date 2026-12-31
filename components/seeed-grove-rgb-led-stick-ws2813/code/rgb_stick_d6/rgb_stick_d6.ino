// Light the Grove RGB LED stick (10 x WS2813 Mini) on D6. The wiki's wiring table puts the data line on D6.
// The wiki: serial cascade, one signal line, 256 gray levels per colour, refresh 2 kHz.
// Wiring: VCC -> 5V (or a DC supply: the wiki recommends one on an UNO), GND -> GND, SIG -> D6.
#include <FastLED.h>

const int LED_COUNT = 10;
const int DATA_PIN = 6;
CRGB leds[LED_COUNT];

void setup() {
  FastLED.addLeds<WS2812B, DATA_PIN, GRB>(leds, LED_COUNT);
  FastLED.setBrightness(40);
}

void loop() {
  for (int i = 0; i < LED_COUNT; i++) {
    leds[i] = CRGB::Black;
    leds[i].r = 255;
    FastLED.show();
    delay(150);
  }
  for (int i = 0; i < LED_COUNT; i++) {
    leds[i] = CRGB::Black;
  }
  FastLED.show();
  delay(300);
}
