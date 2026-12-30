// Visitor counter: each time the PIR sees a new movement, the count goes up by one.
// Wiring: PIR VCC -> 5V, GND -> GND_1, SIG -> A1 (read as a digital input)
//         LCD + contrast pot as in the squeeze meter project
// Library: LiquidCrystal

#include <LiquidCrystal.h>

const int PIR = A1;
LiquidCrystal lcd(12, 11, 5, 4, 3, 2);
int visitors = 0;
int lastPir = LOW;

void showCount() {
  lcd.setCursor(0, 0);
  lcd.print("Visitors: ");
  lcd.print(visitors);
  lcd.print("   ");
}

void setup() {
  pinMode(PIR, INPUT);
  lcd.begin(16, 2);
  lcd.print("Waiting...");
  delay(30000);                         // give the PIR time to settle
  lcd.clear();
  showCount();
}

void loop() {
  int now = digitalRead(PIR);
  if (now == HIGH && lastPir == LOW) {  // a new movement starts
    visitors++;
    showCount();
    delay(3000);                        // ignore the rest of this movement
  }
  lastPir = now;
  delay(50);
}
