// Light meter: the LDR divider on A0 shows a relative light level on a 16x2 LCD.
// Wiring: LDR L1 -> 5V, L2 -> A0, and L2 -> GND_1 through 10 kOhm
//         LCD + contrast pot as in the squeeze meter project
// Library: LiquidCrystal

#include <LiquidCrystal.h>

LiquidCrystal lcd(12, 11, 5, 4, 3, 2);

void setup() {
  lcd.begin(16, 2);
}

void loop() {
  int raw = analogRead(A0);                        // higher = brighter
  int pct = constrain(map(raw, 50, 900, 0, 100), 0, 100);
  const char* word = (pct < 25) ? "dark" : (pct < 60) ? "dim" : "bright";

  lcd.setCursor(0, 0);
  lcd.print("Light ");
  lcd.print(pct);
  lcd.print("% ");
  lcd.print(word);
  lcd.print("      ");

  lcd.setCursor(0, 1);
  int bars = map(pct, 0, 100, 0, 16);
  for (int i = 0; i < 16; i++) lcd.print(i < bars ? '#' : ' ');
  delay(300);
}
