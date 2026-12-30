// Doorway people counter: which of two IR sensors is blocked first gives the direction.
// Wiring: outside sensor OUT -> D6, inside sensor OUT -> A0, each OUT also to 5V via 10 kOhm
//         both VCC -> 5V, GND -> GND_1; LCD + contrast pot as in the squeeze meter project
// Library: LiquidCrystal

#include <LiquidCrystal.h>

const int OUTSIDE = 6;
const int INSIDE = A0;
LiquidCrystal lcd(12, 11, 5, 4, 3, 2);
int inCount = 0;
int outCount = 0;

void show() {
  lcd.setCursor(0, 0);
  lcd.print("In:");
  lcd.print(inCount);
  lcd.print(" Out:");
  lcd.print(outCount);
  lcd.print("  ");
  lcd.setCursor(0, 1);
  lcd.print("Inside now: ");
  lcd.print(inCount - outCount);
  lcd.print("  ");
}

void setup() {
  pinMode(OUTSIDE, INPUT);
  pinMode(INSIDE, INPUT);
  lcd.begin(16, 2);
  show();
}

void loop() {
  // A LOW output means something is in front of that sensor.
  if (digitalRead(OUTSIDE) == LOW || digitalRead(INSIDE) == LOW) {
    bool outsideFirst = (digitalRead(OUTSIDE) == LOW);
    unsigned long t = millis();
    while (millis() - t < 1500) {
      if (outsideFirst && digitalRead(INSIDE) == LOW) {
        inCount++;
        break;
      }
      if (!outsideFirst && digitalRead(OUTSIDE) == LOW) {
        outCount++;
        break;
      }
    }
    show();
    while (digitalRead(OUTSIDE) == LOW || digitalRead(INSIDE) == LOW) delay(10);  // wait for clear
    delay(200);
  }
}
