// Temperature on a 16x2 LCD: a TMP36 reads the room in Celsius; the LCD shows the highest value since reset.
// Wiring: TMP36 VS -> 5V, VOUT -> A0, GND -> GND_R
//         LCD VSS -> GND_T, VDD -> 5V, V0 -> pot wiper, RS -> D12, RW -> GND_B1, E -> D11,
//             D4 -> D5, D5 -> D4, D6 -> D3, D7 -> D2, A -> 5V via 220 Ohm, K -> GND_L
//         pot: CCW -> GND_B2, CW -> 5V, WIPER -> LCD V0
// Libraries: "LiquidCrystal" (ships with the Arduino IDE)

#include <LiquidCrystal.h>

LiquidCrystal lcd(12, 11, 5, 4, 3, 2);      // RS, E, D4, D5, D6, D7
float highest = -100;

float readC() {
  int raw = analogRead(A0);
  float volts = raw * 5.0 / 1023.0;         // the 5 V supply is the reference
  return (volts - 0.5) * 100.0;             // TMP36: 500 mV at 0 C, 10 mV per degree
}

void setup() {
  lcd.begin(16, 2);
  lcd.print("Temperature");
  delay(1000);
  lcd.clear();
}

void loop() {
  float c = readC();
  if (c > highest) highest = c;
  lcd.setCursor(0, 0);
  lcd.print("Now  ");
  lcd.print(c, 1);
  lcd.print(" C    ");
  lcd.setCursor(0, 1);
  lcd.print("Max  ");
  lcd.print(highest, 1);
  lcd.print(" C    ");
  delay(1000);
}
