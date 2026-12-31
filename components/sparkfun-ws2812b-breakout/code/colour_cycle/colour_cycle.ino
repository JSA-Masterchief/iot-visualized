// SparkFun WS2812B breakout: cycle the one RGB LED through red, green and blue.
// Wiring: 5V -> 5V, GND -> GND, DI -> D6. Data in (DI) takes the control signal; data out (DO) passes it to the next LED in a chain.

#include <Adafruit_NeoPixel.h>

Adafruit_NeoPixel pixel(1, 6, NEO_GRB + NEO_KHZ800);

void setup() {
  pixel.begin();
  pixel.setBrightness(40);
}

void loop() {
  uint32_t colours[3] = {pixel.Color(255, 0, 0), pixel.Color(0, 255, 0), pixel.Color(0, 0, 255)};
  for (int i = 0; i < 3; i++) {
    pixel.setPixelColor(0, colours[i]);
    pixel.show();
    delay(500);
  }
}
