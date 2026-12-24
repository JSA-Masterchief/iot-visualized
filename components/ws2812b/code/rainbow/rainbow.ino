// A rainbow on a strip of WS2812B LEDs.
// Wiring: DIN <- 330 Ohm <- D6; VDD -> 5 V supply; VSS -> GND (shared with the Arduino)
// Library: Adafruit NeoPixel

#include <Adafruit_NeoPixel.h>

const int N = 30;
Adafruit_NeoPixel strip(N, 6, NEO_GRB + NEO_KHZ800);

void setup() {
  strip.begin();
  strip.setBrightness(60);         // keeps current (and heat) down
}

void loop() {
  static uint16_t hue = 0;
  for (int i = 0; i < N; i++) strip.setPixelColor(i, strip.ColorHSV(hue + i * 65536L / N));
  strip.show();
  hue += 256;
  delay(20);
}
