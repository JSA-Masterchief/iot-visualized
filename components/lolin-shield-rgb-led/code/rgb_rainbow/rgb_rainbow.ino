// Run a rainbow across the seven WS2812B LEDs on the shield.
// The data line is D4 (GPIO2), the shield's default pin (page). The brightness is kept low on purpose.
#include <Adafruit_NeoPixel.h>

const int LED_PIN = 2;      // D4 (GPIO2)
const int NUM_LEDS = 7;

Adafruit_NeoPixel strip(NUM_LEDS, LED_PIN, NEO_GRB + NEO_KHZ800);
uint16_t hue = 0;

void setup() {
  strip.begin();
  strip.setBrightness(40);
  strip.show();
}

void loop() {
  for (int i = 0; i < NUM_LEDS; i++) {
    strip.setPixelColor(i, strip.ColorHSV((uint16_t)(hue + i * (65536L / NUM_LEDS))));
  }
  strip.show();
  hue += 256;
  delay(20);
}
