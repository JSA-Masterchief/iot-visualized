// Dial combination box: encoder digits, servo latch, EEPROM-saved code, lockout after three wrong tries, change-code mode.
// Wiring: LCD RS D12, E D11, D4 D5, D5 D4, D6 D3, D7 D2, RW GND_2, VSS GND_1, VDD 5V, A 220 Ohm to 5V, K GND_3; contrast pot
//         encoder A -> D6, B -> D7, C -> GND_1, SW1 -> D8, SW2 -> GND_2
//         servo red -> 5V, brown -> GND_1, orange SIG -> D9
//         Grove buzzer VCC -> 5V, GND -> GND_2, SIG -> D10
//         green LED anode -> D13 through 220 Ohm, cathode -> GND_2
// Libraries: "Servo", "LiquidCrystal"  (EEPROM ships with the IDE)

#include <Servo.h>
#include <LiquidCrystal.h>
#include <EEPROM.h>

LiquidCrystal lcd(12, 11, 5, 4, 3, 2);   // RS, E, D4, D5, D6, D7
Servo latch;
const int ENC_A = 6;
const int ENC_B = 7;
const int ENC_BUTTON = 8;
const int LATCH_PIN = 9;
const int BUZZ_PIN = 10;
const int OK_LED = 13;
const int LOCKED_ANGLE = 0;              // adjust to your catch
const int OPEN_ANGLE = 90;
const unsigned long OPEN_MS = 10000;
const unsigned long LOCKOUT_MS = 30000;
const unsigned long LONG_PRESS_MS = 1500;
const int EE_CODE = 0;                   // three bytes

enum State { LOCKED, OPEN, CHANGING, LOCKOUT };
State state = LOCKED;
unsigned long stateSince = 0;
int code[3] = {1, 2, 3};
int entry[3];
int digitIndex = 0;
int digitValue = 0;
int wrongTries = 0;
int lastA = HIGH;

void setState(State s) {
  state = s;
  stateSince = millis();
}

int readEncoder() {                      // +1 clockwise, -1 counter-clockwise, 0 none
  int a = digitalRead(ENC_A);
  int d = 0;
  if (lastA == HIGH && a == LOW) {
    d = digitalRead(ENC_B) == HIGH ? +1 : -1;
  }
  lastA = a;
  return d;
}

// Returns 0 if no press, 1 for a short press, 2 for a long press (released).
int readPress() {
  if (digitalRead(ENC_BUTTON) == LOW) {
    delay(30);
    if (digitalRead(ENC_BUTTON) == LOW) {
      unsigned long t = millis();
      while (digitalRead(ENC_BUTTON) == LOW) {}
      return (millis() - t >= LONG_PRESS_MS) ? 2 : 1;
    }
  }
  return 0;
}

void beep(int times) {
  for (int i = 0; i < times; i++) {
    digitalWrite(BUZZ_PIN, HIGH);
    delay(120);
    digitalWrite(BUZZ_PIN, LOW);
    delay(120);
  }
}

void showEntry(const char* title) {
  lcd.clear();
  lcd.setCursor(0, 0);
  lcd.print(title);
  lcd.setCursor(0, 1);
  for (int i = 0; i < digitIndex; i++) {
    lcd.print(entry[i]);
    lcd.print(' ');
  }
  lcd.print("[");
  lcd.print(digitValue);
  lcd.print("]");
}

// Dial one digit at a time. Returns true once three digits are in entry[].
bool dialCode() {
  int d = readEncoder();
  if (d != 0) digitValue = (digitValue + d + 10) % 10;
  int p = readPress();
  if (p == 1) {
    entry[digitIndex++] = digitValue;
    digitValue = 0;
    beep(1);
    if (digitIndex == 3) return true;
  }
  return false;
}

void resetEntry() {
  digitIndex = 0;
  digitValue = 0;
}

void loadCode() {
  for (int i = 0; i < 3; i++) {
    int v = EEPROM.read(EE_CODE + i);
    if (v <= 9) code[i] = v;             // a blank EEPROM reads 255, so the default stays
  }
}

void setup() {
  Serial.begin(9600);
  pinMode(ENC_A, INPUT_PULLUP);
  pinMode(ENC_B, INPUT_PULLUP);
  pinMode(ENC_BUTTON, INPUT_PULLUP);
  pinMode(BUZZ_PIN, OUTPUT);
  pinMode(OK_LED, OUTPUT);
  lcd.begin(16, 2);
  latch.attach(LATCH_PIN);
  latch.write(LOCKED_ANGLE);
  loadCode();
  lastA = digitalRead(ENC_A);
  setState(LOCKED);
}

void loop() {
  switch (state) {
    case LOCKED:
      showEntry("Enter code:");
      if (dialCode()) {
        bool right = entry[0] == code[0] && entry[1] == code[1] && entry[2] == code[2];
        resetEntry();
        if (right) {
          wrongTries = 0;
          latch.write(OPEN_ANGLE);
          digitalWrite(OK_LED, HIGH);
          setState(OPEN);
        } else {
          wrongTries++;
          beep(3);
          if (wrongTries >= 3) {
            wrongTries = 0;
            setState(LOCKOUT);
          }
        }
      }
      break;

    case OPEN: {
      lcd.clear();
      lcd.setCursor(0, 0);
      lcd.print("OPEN  press=shut");
      lcd.setCursor(0, 1);
      lcd.print("hold=change code");
      int p = readPress();
      if (p == 1 || millis() - stateSince > OPEN_MS) {
        latch.write(LOCKED_ANGLE);
        digitalWrite(OK_LED, LOW);
        setState(LOCKED);
      } else if (p == 2) {
        resetEntry();
        setState(CHANGING);
      }
      break;
    }

    case CHANGING:
      showEntry("New code:");
      if (dialCode()) {
        for (int i = 0; i < 3; i++) {
          code[i] = entry[i];
          EEPROM.update(EE_CODE + i, code[i]);
        }
        resetEntry();
        beep(2);
        setState(OPEN);
      }
      break;

    case LOCKOUT:
      lcd.clear();
      lcd.setCursor(0, 0);
      lcd.print("LOCKED OUT");
      lcd.setCursor(0, 1);
      lcd.print("wait 30 seconds");
      if (millis() - stateSince > LOCKOUT_MS) setState(LOCKED);
      break;
  }
  delay(10);
}
