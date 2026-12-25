// Sweep colour over the Puzzle grid
// Fills the 8 x 8 grid with a slow colour sweep.
// Needs the Adafruit NeoPixel library (Library Manager name: Adafruit NeoPixel).
// Wiring: SIG_IN (yellow) -> D6, plus 5V and GND. The docs recommend about 10% brightness; setBrightness(26) is 10%.
// The IO2 pin (white) goes straight through to GROVE_OUT. This sketch does not use it.
#include <Adafruit_NeoPixel.h>

const int PIN = 6;
const int COUNT = 64;
Adafruit_NeoPixel grid(COUNT, PIN, NEO_GRB + NEO_KHZ800);

void setup() {
  grid.begin();
  grid.setBrightness(26);
  grid.show();
}

void loop() {
  for (int step = 0; step < 256; step++) {
    for (int i = 0; i < COUNT; i++) {
      grid.setPixelColor(i, grid.ColorHSV((uint16_t)(step * 256 + i * 1024)));
    }
    grid.show();
    delay(30);
  }
}
