// Draw on a Gravity 240 x 240 or 240 x 320 SPI TFT with an ST7789 driver. CS on D10, DC on D8, RES on D9.
#include <Adafruit_ST7789.h>
#include <SPI.h>

Adafruit_ST7789 tft(10, 8, 9);

void setup() {
  tft.init(240, 320);          // use tft.init(240, 320) for the 240 x 320 module (DFR0664)
  tft.fillScreen(ST77XX_BLACK);
  tft.setTextColor(ST77XX_GREEN);
  tft.setTextSize(2);
  tft.setCursor(10, 10);
  tft.print("Hello");
}

void loop() {
}
