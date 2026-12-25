// NeoPixel colour button: each press steps one WS2812B LED through five colours.
// Wiring: DIN -> 330 Ohm -> D6, VDD -> 5V, VSS -> GND_1
//         button: leg 1a -> D2, diagonal leg 2b -> GND_2
// Libraries: "Adafruit NeoPixel"

#include <Adafruit_NeoPixel.h>

const int PIXEL_PIN = 6;
const int BUTTON_PIN = 2;
Adafruit_NeoPixel pixel(1, PIXEL_PIN, NEO_GRB + NEO_KHZ800);

struct Rgb {
  uint8_t r, g, b;
};
const Rgb COLOURS[5] = {
  {255, 0, 0}, {0, 255, 0}, {0, 0, 255}, {255, 255, 255}, {0, 0, 0}   // last one is off
};
const int N_COLOURS = 5;
int which = 0;

void showColour() {
  Rgb c = COLOURS[which];
  pixel.setPixelColor(0, pixel.Color(c.r, c.g, c.b));
  pixel.show();
}

void setup() {
  pinMode(BUTTON_PIN, INPUT_PULLUP);
  pixel.begin();
  pixel.setBrightness(60);
  showColour();
}

void loop() {
  if (digitalRead(BUTTON_PIN) == LOW) {       // pressed
    delay(30);                                // debounce
    while (digitalRead(BUTTON_PIN) == LOW) {}
    which = (which + 1) % N_COLOURS;
    showColour();
  }
}
