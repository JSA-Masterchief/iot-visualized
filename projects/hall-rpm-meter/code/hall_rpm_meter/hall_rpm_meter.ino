// Magnet RPM meter: a DRV5023 Hall switch on D6 counts magnet passes over 2-second windows.
// Wiring: DRV5023 VCC -> 5V, GND -> GND_1, OUT -> D6, and OUT -> 5V through 10 kOhm (pull-up)
//         LCD + contrast pot as in the squeeze meter project
// Library: LiquidCrystal

#include <LiquidCrystal.h>

const int HALL = 6;
const int MAGNETS = 1;          // magnets on the spinning part
LiquidCrystal lcd(12, 11, 5, 4, 3, 2);

void setup() {
  pinMode(HALL, INPUT);
  lcd.begin(16, 2);
  lcd.print("Spin speed");
}

void loop() {
  unsigned long start = millis();
  long pulses = 0;
  int last = digitalRead(HALL);
  while (millis() - start < 2000) {
    int now = digitalRead(HALL);
    if (now == LOW && last == HIGH) pulses++;    // a magnet arrives: OUT goes LOW
    last = now;
  }
  // pulses in 2 seconds -> per minute is x30; divide by magnets per turn
  float rpm = pulses * 30.0 / MAGNETS;
  lcd.setCursor(0, 1);
  lcd.print(rpm, 0);
  lcd.print(" rpm        ");
}
