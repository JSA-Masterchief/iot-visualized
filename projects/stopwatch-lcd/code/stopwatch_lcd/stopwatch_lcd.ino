// Stopwatch: START/STOP on D6. LAP on D7 stores a lap while running, and resets to zero when stopped.
// Wiring: buttons D6 and D7 (other legs to GND_2); LCD + contrast pot as in the squeeze meter project
// Library: LiquidCrystal

#include <LiquidCrystal.h>

LiquidCrystal lcd(12, 11, 5, 4, 3, 2);
const int START_BTN = 6;
const int LAP_BTN = 7;
bool running = false;
unsigned long startedAt = 0;
unsigned long banked = 0;     // time from earlier runs
unsigned long lapTime = 0;

bool pressed(int pin) {
  if (digitalRead(pin) == LOW) {
    delay(25);
    if (digitalRead(pin) == LOW) {
      while (digitalRead(pin) == LOW) delay(5);
      return true;
    }
  }
  return false;
}

unsigned long elapsed() {
  return running ? banked + (millis() - startedAt) : banked;
}

void printTime(unsigned long ms) {
  unsigned long cs = ms / 10;                 // hundredths of a second
  unsigned long mins = cs / 6000;
  unsigned long secs = (cs / 100) % 60;
  unsigned long hund = cs % 100;
  if (mins < 10) lcd.print('0');
  lcd.print(mins);
  lcd.print(':');
  if (secs < 10) lcd.print('0');
  lcd.print(secs);
  lcd.print('.');
  if (hund < 10) lcd.print('0');
  lcd.print(hund);
}

void setup() {
  pinMode(START_BTN, INPUT_PULLUP);
  pinMode(LAP_BTN, INPUT_PULLUP);
  lcd.begin(16, 2);
}

void loop() {
  if (pressed(START_BTN)) {
    if (running) {
      banked += millis() - startedAt;
      running = false;
    } else {
      startedAt = millis();
      running = true;
    }
  }
  if (pressed(LAP_BTN)) {
    if (running) {
      lapTime = elapsed();
    } else {
      banked = 0;
      lapTime = 0;
    }
  }
  lcd.setCursor(0, 0);
  lcd.print("Time ");
  printTime(elapsed());
  lcd.print(running ? " run " : " stop");
  lcd.setCursor(0, 1);
  lcd.print("Lap  ");
  printTime(lapTime);
  lcd.print("     ");
  delay(50);
}
