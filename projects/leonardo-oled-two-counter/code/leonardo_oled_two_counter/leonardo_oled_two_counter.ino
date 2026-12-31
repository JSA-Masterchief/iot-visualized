// Two counters on a 128x32 OLED. Buttons on D2 and D3 (to GND). The bottom line shows
// the seconds since the last press. Uses the Adafruit SSD1306 and GFX libraries.
#include <Wire.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>

const byte BTN_A = 2;
const byte BTN_B = 3;
const byte OLED_ADDR = 0x3C;

Adafruit_SSD1306 display(128, 32, &Wire, -1);
unsigned long countA = 0;
unsigned long countB = 0;
unsigned long lastPress = 0;
int lastA = HIGH;
int lastB = HIGH;

void draw() {
  display.clearDisplay();
  display.setTextColor(SSD1306_WHITE);
  display.setTextSize(2);
  display.setCursor(0, 0);
  display.print("A:");
  display.print(countA);
  display.print(" B:");
  display.print(countB);
  display.setTextSize(1);
  display.setCursor(0, 24);
  unsigned long idle = lastPress == 0 ? 0 : (millis() - lastPress) / 1000;
  display.print("Idle ");
  display.print(idle);
  display.print(" s");
  display.display();
}

void setup() {
  pinMode(BTN_A, INPUT_PULLUP);
  pinMode(BTN_B, INPUT_PULLUP);
  if (!display.begin(SSD1306_SWITCHCAPVCC, OLED_ADDR)) {
    while (true) delay(100);             // no display found
  }
  draw();
}

void loop() {
  int a = digitalRead(BTN_A);
  if (lastA == HIGH && a == LOW) {
    countA++;
    lastPress = millis();
    delay(150);
  }
  lastA = a;

  int b = digitalRead(BTN_B);
  if (lastB == HIGH && b == LOW) {
    countB++;
    lastPress = millis();
    delay(150);
  }
  lastB = b;

  draw();
  delay(100);
}
