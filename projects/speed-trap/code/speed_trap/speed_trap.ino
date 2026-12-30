// Speed trap: times a car between two IR gates GATE_CM apart and shows the speed.
// Wiring: gate 1 OUT -> D6, gate 2 OUT -> A0, each OUT also to 5V through 10 kOhm; VCC -> 5V, GND -> GND_1
//         LCD + contrast pot as in the squeeze meter project
// Library: LiquidCrystal

#include <LiquidCrystal.h>

const int GATE1 = 6;
const int GATE2 = A0;
const float GATE_CM = 20.0;      // measured distance between the two gates
LiquidCrystal lcd(12, 11, 5, 4, 3, 2);

void setup() {
  pinMode(GATE1, INPUT);
  pinMode(GATE2, INPUT);
  lcd.begin(16, 2);
  lcd.print("Speed trap ready");
}

void loop() {
  if (digitalRead(GATE1) == LOW) {          // the car enters the first gate
    unsigned long t1 = millis();
    while (digitalRead(GATE2) == HIGH) {    // wait for the second gate
      if (millis() - t1 > 3000) break;      // give up after 3 s
    }
    if (digitalRead(GATE2) == LOW) {
      unsigned long ms = millis() - t1;
      float cmPerSec = GATE_CM * 1000.0 / ms;
      lcd.setCursor(0, 0);
      lcd.print(cmPerSec, 0);
      lcd.print(" cm/s          ");
      lcd.setCursor(0, 1);
      lcd.print(cmPerSec * 0.036, 1);       // 1 cm/s = 0.036 km/h
      lcd.print(" km/h          ");
    }
    while (digitalRead(GATE1) == LOW || digitalRead(GATE2) == LOW) delay(10);  // wait for the car to pass
    delay(300);
  }
  delay(5);
}
