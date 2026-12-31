// Three-button counter with saved totals on a 16x2 LCD.
// Buttons on A0, A1, A2 (to GND). Holding button 3 for 2 s resets all counts.
// Counts are saved to EEPROM every SAVE_EVERY presses.
#include <EEPROM.h>
#include <LiquidCrystal.h>

LiquidCrystal lcd(8, 9, 4, 5, 6, 7);
const byte BTN_PIN[3] = {A0, A1, A2};
const byte SAVE_EVERY = 10;
const unsigned long RESET_HOLD_MS = 2000;

struct Totals {
  unsigned long count[3];
};
Totals totals;
int lastState[3] = {HIGH, HIGH, HIGH};
byte unsaved = 0;
unsigned long resetDownAt = 0;

void saveTotals() {
  EEPROM.put(0, totals);
  unsaved = 0;
}

void showTotals() {
  lcd.clear();
  lcd.setCursor(0, 0);
  lcd.print("A:");
  lcd.print(totals.count[0]);
  lcd.print(" B:");
  lcd.print(totals.count[1]);
  lcd.setCursor(0, 1);
  lcd.print("C:");
  lcd.print(totals.count[2]);
  lcd.print(" all ");
  lcd.print(totals.count[0] + totals.count[1] + totals.count[2]);
}

void setup() {
  for (byte i = 0; i < 3; i++) pinMode(BTN_PIN[i], INPUT_PULLUP);
  lcd.begin(16, 2);
  EEPROM.get(0, totals);
  for (byte i = 0; i < 3; i++) {
    if (totals.count[i] == 0xFFFFFFFFUL) totals.count[i] = 0;   // blank EEPROM
  }
  showTotals();
}

void loop() {
  for (byte i = 0; i < 3; i++) {
    int s = digitalRead(BTN_PIN[i]);
    if (lastState[i] == HIGH && s == LOW) {
      if (i == 2) resetDownAt = millis();
      totals.count[i]++;
      if (++unsaved >= SAVE_EVERY) saveTotals();
      showTotals();
      delay(150);                        // debounce
    }
    lastState[i] = s;
  }

  // Button 3 held: reset everything.
  if (digitalRead(BTN_PIN[2]) == LOW && resetDownAt != 0 && millis() - resetDownAt >= RESET_HOLD_MS) {
    for (byte i = 0; i < 3; i++) totals.count[i] = 0;
    saveTotals();
    showTotals();
    resetDownAt = 0;
  }
  if (digitalRead(BTN_PIN[2]) == HIGH) resetDownAt = 0;
}
