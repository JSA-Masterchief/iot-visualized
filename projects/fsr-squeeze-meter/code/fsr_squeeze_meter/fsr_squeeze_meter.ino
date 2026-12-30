// Squeeze meter: a force-sensing pad on A0 drives a bar on a 16x2 LCD.
// Wiring: FSR L1 -> 5V, L2 -> A0, and L2 -> GND_1 through 10 kOhm
//         LCD: RS D12, E D11, D4 D5, D5 D4, D6 D3, D7 D2, RW GND_2, VSS GND_1, VDD 5V
//         backlight A -> 220 Ohm -> 5V, K -> GND_3; contrast pot wiper -> V0
// Library: LiquidCrystal

#include <LiquidCrystal.h>

LiquidCrystal lcd(12, 11, 5, 4, 3, 2);   // RS, E, D4, D5, D6, D7

void setup() {
  lcd.begin(16, 2);
  lcd.print("Squeeze it!");
}

void loop() {
  int raw = analogRead(A0);                          // about 0 with no press, near 1023 when firm
  int pct = constrain(map(raw, 0, 1023, 0, 100), 0, 100);
  int bars = map(pct, 0, 100, 0, 16);

  lcd.setCursor(0, 0);
  lcd.print("Force: ");
  lcd.print(pct);
  lcd.print("%   ");

  lcd.setCursor(0, 1);
  for (int i = 0; i < 16; i++) lcd.print(i < bars ? '#' : ' ');
  delay(100);
}
