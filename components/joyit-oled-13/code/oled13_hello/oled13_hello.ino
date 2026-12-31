// Draw text on the SBC-OLED01.3 (SH1106, 128x64, SPI) with the Adafruit SH110X library, as Joy-IT's manual suggests.
// The display is a 3.3 V part: the manual puts COM-KY051VT level shifters between the Arduino pins and the display.
// The pin numbers below are an example; change them to match your wiring.
#include <SPI.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SH110X.h>

#define OLED_DC 9
#define OLED_CS 10
#define OLED_RST 8

Adafruit_SH1106G display(128, 64, &SPI, OLED_DC, OLED_RST, OLED_CS);

void setup() {
  display.begin(0, true);
  display.clearDisplay();
  display.setTextSize(1);
  display.setTextColor(SH110X_WHITE);
  display.setCursor(0, 0);
  display.println("Joy-IT SBC-OLED01.3");
  display.display();
}

void loop() {
}
