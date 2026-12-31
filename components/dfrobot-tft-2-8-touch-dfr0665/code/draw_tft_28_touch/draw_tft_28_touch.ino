// Fill the Gravity 320 x 240 SPI TFT with an ILI9341 driver (DFR0665). CS on D10, DC on D8, RES on D9.
// The touch chip (XPT2046) and SD card are not used by this sketch.
#include <Adafruit_ILI9341.h>
#include <SPI.h>

Adafruit_ILI9341 tft(10, 8, 9);

void setup() {
  tft.begin();
  tft.setRotation(1);
  tft.fillScreen(ILI9341_BLUE);
}

void loop() {
}
