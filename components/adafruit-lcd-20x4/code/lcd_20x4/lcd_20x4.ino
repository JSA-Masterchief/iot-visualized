// 20x4 LCD in 4-bit mode with the LiquidCrystal library.
// Wiring: RS -> D12, E -> D11, D4 -> D5, D5 -> D4, D6 -> D3, D7 -> D2,
//         RW -> GND, VSS -> GND, VDD -> 5V, V0 -> 10 kOhm pot wiper,
//         A -> 5V (resistor is on the module), K -> GND

#include <LiquidCrystal.h>

LiquidCrystal lcd(12, 11, 5, 4, 3, 2);   // RS, E, D4, D5, D6, D7

void setup() {
  lcd.begin(20, 4);
  lcd.print("Line 1");
  lcd.setCursor(0, 1); lcd.print("Line 2");
  lcd.setCursor(0, 2); lcd.print("Line 3");
  lcd.setCursor(0, 3); lcd.print("Line 4");
}

void loop() {
}
