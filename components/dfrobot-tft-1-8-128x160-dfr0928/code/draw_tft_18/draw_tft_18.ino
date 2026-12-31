// Draw on the Gravity 128 x 160 SPI TFT with an ST7735S driver (DFR0928). CS on D10, DC on D8, RES on D9.
#include <Adafruit_ST7735.h>
#include <SPI.h>

Adafruit_ST7735 tft(10, 8, 9);

void setup() {
  tft.initR(INITR_BLACKTAB);
  tft.fillScreen(ST77XX_BLACK);
  tft.setTextColor(ST77XX_YELLOW);
  tft.setTextSize(2);
  tft.setCursor(10, 10);
  tft.print("Hello");
}

void loop() {
}
