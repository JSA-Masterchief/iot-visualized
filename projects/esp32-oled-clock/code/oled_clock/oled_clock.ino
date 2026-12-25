// A 128 x 32 OLED clock on the ESP32's I2C bus. It counts up from 00:00:00 at reset.
// Wiring: OLED VIN to 3V3, GND to GND, SCL to GPIO22, SDA to GPIO21. RST is left open.
#include <Wire.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>

const int SCREEN_W = 128;
const int SCREEN_H = 32;
Adafruit_SSD1306 display(SCREEN_W, SCREEN_H, &Wire, -1);

void setup() {
  Serial.begin(115200);
  Wire.begin(21, 22);
  if (!display.begin(SSD1306_SWITCHCAPVCC, 0x3C)) {
    Serial.println("No OLED at 0x3C. Check SDA 21, SCL 22, 3V3 and GND.");
    while (true) delay(1000);
  }
  display.setTextColor(SSD1306_WHITE);
}

void loop() {
  unsigned long s = millis() / 1000;
  int hh = (s / 3600) % 24;
  int mm = (s / 60) % 60;
  int ss = s % 60;

  char buf[9];
  snprintf(buf, sizeof(buf), "%02d:%02d:%02d", hh, mm, ss);

  display.clearDisplay();
  display.setTextSize(2);          // 12 x 16 px per character, 8 characters = 96 px
  display.setCursor(16, 4);
  display.print(buf);
  display.setTextSize(1);
  display.setCursor(0, 24);
  display.print("up since reset");
  display.display();

  delay(100);
}
