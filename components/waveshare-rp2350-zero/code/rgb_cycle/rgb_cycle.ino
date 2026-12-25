// Cycle the WS2812 RGB LED on the RP2350-Zero through red, green and blue, one colour a second.
// The core's variant file (arduino-pico 6.5.0, variants/waveshare_rp2350_zero/pins_arduino.h) defines
// PIN_NEOPIXEL as GP16, which matches the Waveshare pinout drawing ("WS2812 RGB LED used pin: GP16").
// Library: Adafruit NeoPixel (Library Manager name).

#include <Adafruit_NeoPixel.h>

Adafruit_NeoPixel pixel(1, PIN_NEOPIXEL, NEO_GRB + NEO_KHZ800);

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
