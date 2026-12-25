// Cycle the WS2812 RGB LED on the RP2040-Tiny through red, green and blue, one colour a second.
// The LED data line is GP16 (Waveshare pinout drawing "WS2812 RGB LED used pins: GP16, DIN" and the
// RP2040-Tiny schematic: GPIO16 to the WS2812B DIN net). GP16 is not on a castellated pad.
// Library: Adafruit NeoPixel (Library Manager name).

#include <Adafruit_NeoPixel.h>

const int LED_PIN = 16;
Adafruit_NeoPixel pixel(1, LED_PIN, NEO_GRB + NEO_KHZ800);

void setup() {
  pixel.begin();
  pixel.setBrightness(40);
}

void loop() {
  pixel.setPixelColor(0, pixel.Color(255, 0, 0));
  pixel.show();
  delay(1000);
  pixel.setPixelColor(0, pixel.Color(0, 255, 0));
  pixel.show();
  delay(1000);
  pixel.setPixelColor(0, pixel.Color(0, 0, 255));
  pixel.show();
  delay(1000);
}
