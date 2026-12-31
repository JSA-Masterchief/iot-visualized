// A 3.3 V OLED on a 5 V Uno through a KY-051 level shifter.
// Wiring: shifter B1 = SDA, B2 = SCL (5 V side); A1 and A2 go to the OLED (3.3 V side).
// Potentiometer wiper on A0.

#include <Wire.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>

const int PIN_DIAL = A0;
const int SCREEN_W = 128;
const int SCREEN_H = 64;

Adafruit_SSD1306 display(SCREEN_W, SCREEN_H, &Wire, -1);

int lastPercent = -1;

void drawLevel(int percent) {
  display.clearDisplay();

  display.setTextSize(1);
  display.setTextColor(SSD1306_WHITE);
  display.setCursor(0, 0);
  display.print("LEVEL VIA KY-051");

  display.setTextSize(2);
  display.setCursor(0, 16);
  display.print(percent);
  display.print(" %");

  // bar along the bottom: 120 pixels wide, 12 tall
  int barWidth = map(percent, 0, 100, 0, 120);
  display.drawRect(4, 46, 120, 12, SSD1306_WHITE);
  display.fillRect(4, 46, barWidth, 12, SSD1306_WHITE);

  display.display();
}

void setup() {
  Serial.begin(9600);
  if (!display.begin(SSD1306_SWITCHCAPVCC, 0x3C)) {
    Serial.println("OLED not found at 0x3C. Check the level shifter wiring.");
    while (true) {
    }
  }
  display.clearDisplay();
  display.setTextSize(1);
  display.setTextColor(SSD1306_WHITE);
  display.setCursor(0, 0);
  display.print("Level shifter test");
  display.display();
  delay(800);
}

void loop() {
  int raw = analogRead(PIN_DIAL);                 // 0 to 1023
  int percent = map(raw, 0, 1023, 0, 100);

  if (percent != lastPercent) {                   // redraw only when the knob moves
    lastPercent = percent;
    drawLevel(percent);
    Serial.println(percent);
  }
  delay(30);
}
