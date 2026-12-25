// Ultrasonic distance meter: HC-SR04 on D9 (trigger) and D10 (echo), shown on a 16x2 LCD.
// Wiring: HC-SR04 VCC -> 5V, TRIG -> D9, ECHO -> D10, GND -> GND_1
//         LCD RS -> D12, E -> D11, D4 -> D5, D5 -> D4, D6 -> D3, D7 -> D2,
//         RW -> GND_2, VSS -> GND_1, VDD -> 5V, A -> 220 Ohm -> 5V, K -> GND_3
//         V0 -> wiper of a 10 kOhm pot (ends to 5V and GND) for contrast
// Library: LiquidCrystal

#include <LiquidCrystal.h>

const int TRIG = 9;
const int ECHO = 10;

LiquidCrystal lcd(12, 11, 5, 4, 3, 2);   // RS, E, D4, D5, D6, D7

void setup() {
  pinMode(TRIG, OUTPUT);
  pinMode(ECHO, INPUT);
  digitalWrite(TRIG, LOW);
  lcd.begin(16, 2);
  lcd.print("Distance");
}

float readCm() {
  digitalWrite(TRIG, LOW);
  delayMicroseconds(2);
  digitalWrite(TRIG, HIGH);          // a 10 microsecond pulse starts one measurement
  delayMicroseconds(10);
  digitalWrite(TRIG, LOW);

  unsigned long us = pulseIn(ECHO, HIGH, 30000UL);   // give up after 30 ms
  if (us == 0) return -1;            // no echo: out of range
  return us / 58.0;                  // there and back, in cm
}

void loop() {
  float cm = readCm();
  lcd.setCursor(0, 1);
  lcd.print("                ");     // clear the bottom row
  lcd.setCursor(0, 1);
  if (cm < 0) {
    lcd.print("out of range");
  } else {
    lcd.print(cm, 1);
    lcd.print(" cm");
  }
  delay(200);
}
