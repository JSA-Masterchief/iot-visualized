// WS2811 driver chip with one RGB LED
// One-wire LED chain driven with the Adafruit NeoPixel library: cycle the first pixel through red, green and blue.
// Wiring: DIN -> D6, VDD -> 5V, GND -> GND, SET open (800 kHz mode). LEDs between 5V and OUTR/OUTG/OUTB with a resistor.

#include <Adafruit_NeoPixel.h>

const int DATA_PIN = 6;
const int COUNT = 1;
Adafruit_NeoPixel strip(COUNT, DATA_PIN, NEO_RGB + NEO_KHZ800);

void setup() {
  strip.begin();
  strip.setBrightness(40);
  strip.show();
}

void loop() {
  uint32_t colors[3] = {strip.Color(255, 0, 0), strip.Color(0, 255, 0), strip.Color(0, 0, 255)};
  for (int i = 0; i < 3; i++) {
    strip.setPixelColor(0, colors[i]);
    strip.show();
    delay(500);
  }
}
