// Show text on the SBC-OLED01 (0.96 inch, SSD1306, I2C address 0x3C) with the Adafruit SSD1306 library.
// The display has 3,3 V logic: with a 5 V Uno Joy-IT's manual puts a COM-KY051VT level shifter on SDA and SCL.
#include <Wire.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>

Adafruit_SSD1306 display(128, 64, &Wire, -1);

void setup() {
  display.begin(SSD1306_SWITCHCAPVCC, 0x3C);
  display.clearDisplay();
  display.setTextSize(1);
  display.setTextColor(SSD1306_WHITE);
  display.setCursor(0, 0);
  display.println("Joy-IT SBC-OLED01");
  display.display();
}

void loop() {
}
