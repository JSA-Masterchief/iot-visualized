// Chase a colour around the NeoHEX
// Runs a colour chase around the 37 LEDs of the NeoHEX panel.
// Needs the Adafruit NeoPixel library (Library Manager name: Adafruit NeoPixel).
// Wiring: LED Signal (yellow) -> D6, plus 5V and GND. Use a separate 5 V supply for the panel at full brightness:
// the docs give 568 mA for all-white at 5 V.
#include <Adafruit_NeoPixel.h>

const int PIN = 6;
const int COUNT = 37;
Adafruit_NeoPixel strip(COUNT, PIN, NEO_GRB + NEO_KHZ800);

void setup() {
  strip.begin();
  strip.setBrightness(20);  // low brightness keeps the current down
  strip.show();
}

void loop() {
  for (int i = 0; i < COUNT; i++) {
    strip.clear();
    strip.setPixelColor(i, strip.Color(0, 120, 255));
    strip.show();
    delay(60);
  }
}
