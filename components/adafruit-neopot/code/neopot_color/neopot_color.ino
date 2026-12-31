// Read the NeoPot wiper and show it on the NeoPixel under the knob with the Adafruit NeoPixel library.
// Wiring: Vcc -> 5V, GND -> GND, NIn -> D6, POT -> A0. For the pot to work, solder the V+/Vcc and V-/G jumpers on the back closed.

#include <Adafruit_NeoPixel.h>

const int PIN_NEO = 6;
const int PIN_POT = A0;
Adafruit_NeoPixel px(1, PIN_NEO, NEO_GRB + NEO_KHZ800);

void setup() {
  px.begin();
  px.setBrightness(60);
}

void loop() {
  int v = analogRead(PIN_POT);                     // 0..1023
  px.setPixelColor(0, px.ColorHSV((uint32_t)v * 64UL));
  px.show();
  delay(20);
}
