// Show a counter on the 1.14 inch 240x135 ST7789 display.
// Wiring: Vin -> 5V, GND -> GND, SCK -> D13, MOSI -> D11, TFTCS -> D10, DC -> D9, RST -> D8.
#include <Adafruit_GFX.h>
#include <Adafruit_ST7789.h>
#include <SPI.h>

#define TFT_CS  10
#define TFT_DC   9
#define TFT_RST  8

Adafruit_ST7789 tft = Adafruit_ST7789(TFT_CS, TFT_DC, TFT_RST);

void setup() {
  tft.init(135, 240);            // 135 rows, 240 columns
  tft.setRotation(3);
  tft.fillScreen(ST77XX_BLACK);
  tft.setTextColor(ST77XX_WHITE);
  tft.setTextSize(3);
}

void loop() {
  static unsigned long count = 0;
  tft.setCursor(10, 40);
  tft.print("count ");
  tft.print(count++);
  delay(500);
}
