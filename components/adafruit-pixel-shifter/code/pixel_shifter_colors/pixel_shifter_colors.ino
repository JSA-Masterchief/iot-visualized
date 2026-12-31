// Send a few colors down a NeoPixel-style data line with the Adafruit NeoPixel library.
// Wiring: SIG / DAT input of the board -> D6, board GND -> GND (and the LEDs' own power supply as described in the guide).
// Change NEO_GRB if your LEDs show the wrong colors.

#include <Adafruit_NeoPixel.h>

const int PIN_DATA = 6;
Adafruit_NeoPixel px(1, PIN_DATA, NEO_GRB + NEO_KHZ800);

void setup() {
  px.begin();
  px.setBrightness(60);
}

void loop() {
  uint32_t colors[] = {px.Color(255, 0, 0), px.Color(0, 255, 0), px.Color(0, 0, 255), px.Color(0, 0, 0)};
  for (int i = 0; i < 4; i++) {
    px.setPixelColor(0, colors[i]);
    px.show();
    delay(800);
  }
}
