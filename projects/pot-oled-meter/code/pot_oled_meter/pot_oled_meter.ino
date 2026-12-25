// Knob meter on a 128x32 OLED: a percentage and a bar show the potentiometer position.
// Wiring: OLED VIN -> 5V, GND -> GND_1, SCL -> SCL, SDA -> SDA
//         pot CCW -> GND_2, WIPER -> A0, CW -> 5V
// Libraries: "Adafruit SSD1306", "Adafruit GFX Library"

#include <Wire.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>

Adafruit_SSD1306 display(128, 32, &Wire, -1);    // -1: the board has no reset pin wired

void setup() {
  Serial.begin(9600);
  if (!display.begin(SSD1306_SWITCHCAPVCC, 0x3C)) {
    Serial.println("OLED not found: check SDA, SCL and power");
    while (true) {}
  }
  display.setTextColor(SSD1306_WHITE);
}

void loop() {
  int raw = analogRead(A0);                      // 0 to 1023
  int pct = map(raw, 0, 1023, 0, 100);
  int bar = map(raw, 0, 1023, 0, 128);           // bar width in pixels

  display.clearDisplay();
  display.setTextSize(2);
  display.setCursor(0, 0);
  display.print(pct);
  display.print(" %");
  display.fillRect(0, 28, bar, 4, SSD1306_WHITE);
  display.display();
  delay(50);
}
