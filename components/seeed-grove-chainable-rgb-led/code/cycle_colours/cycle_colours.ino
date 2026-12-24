// Grove chainable RGB LED (P9813) with the library "Grove - Chainable RGB LED" (Library Manager name).
// Wiring: IN connector: VCC -> 5V, GND -> GND, CLK -> D7, DATA -> D8 (the wiki's pins: D7 and D8).
// The OUT connector chains to the next module's IN connector.
#include <ChainableLED.h>

const int CLK_PIN = 7;
const int DATA_PIN = 8;
const int NUM_LEDS = 1;

ChainableLED leds(CLK_PIN, DATA_PIN, NUM_LEDS);

void setup() {
}

void loop() {
  leds.setColorRGB(0, 255, 0, 0);     // red
  delay(500);
  leds.setColorRGB(0, 0, 255, 0);     // green
  delay(500);
  leds.setColorRGB(0, 0, 0, 255);     // blue
  delay(500);
}
