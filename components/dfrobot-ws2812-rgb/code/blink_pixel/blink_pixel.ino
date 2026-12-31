// Drive one WS2812 pixel from the DFR0605 module on D6, alternating red and blue.
// The module's data input is DI (pin 3); DO is left unconnected in this example.
#include <Adafruit_NeoPixel.h>

const int DATA_PIN = 6;
Adafruit_NeoPixel pixel(1, DATA_PIN, NEO_GRB + NEO_KHZ800);

void setup() {
  pixel.begin();
  pixel.setBrightness(40);
  pixel.show();
}

void loop() {
  pixel.setPixelColor(0, pixel.Color(255, 0, 0));
  pixel.show();
  delay(500);
  pixel.setPixelColor(0, pixel.Color(0, 0, 255));
  pixel.show();
  delay(500);
}
