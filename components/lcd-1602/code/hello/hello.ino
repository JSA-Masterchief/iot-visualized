// 16x2 LCD in 4-bit mode with the LiquidCrystal library.
// Wiring: RS -> D12, E -> D11, D4 -> D5, D5 -> D4, D6 -> D3, D7 -> D2,
//         RW -> GND, VSS -> GND, VDD -> 5V, V0 -> 10 kOhm pot wiper,
//         A -> 220 Ohm -> 5V, K -> GND

#include <LiquidCrystal.h>

LiquidCrystal lcd(12, 11, 5, 4, 3, 2);   // RS, E, D4, D5, D6, D7

void setup() {
  lcd.begin(16, 2);
  lcd.print("IoT Visualized");
}

void loop() {
  lcd.setCursor(0, 1);
  lcd.print("up ");
  lcd.print(millis() / 1000);
  lcd.print(" s   ");
  delay(250);
}
