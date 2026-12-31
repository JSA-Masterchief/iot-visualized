// Keypad stepper positioner: type a target angle, the NEMA 17 turns there through an A4988.
// Keys: 1-9 and 0 type degrees (up to 359), # goes, * clears typing or homes the motor when nothing is typed.
// Full steps: 200 per turn, so one degree is 200 / 360 steps.
#include <Keypad.h>
#include <LiquidCrystal.h>
#include <string.h>

const byte ROWS = 4;
const byte COLS = 3;
char keymap[ROWS][COLS] = {
  {'1', '2', '3'},
  {'4', '5', '6'},
  {'7', '8', '9'},
  {'*', '0', '#'}
};
byte rowPins[ROWS] = {22, 23, 24, 25};
byte colPins[COLS] = {26, 27, 28};
Keypad pad = Keypad(makeKeymap(keymap), rowPins, colPins, ROWS, COLS);

LiquidCrystal lcd(40, 41, 42, 43, 44, 45);
const byte STEP_PIN = 3;
const byte DIR_PIN = 4;
const byte HOME_PIN = 5;      // home switch to GND, LOW when closed
const byte LED_PIN = 6;
const int STEPS_PER_REV = 200;
const unsigned int PULSE_US = 900;   // half-period of each step pulse

long position = 0;            // in full steps from home
int typedDeg = -1;            // -1 means nothing typed yet
int targetDeg = 0;
char status[21] = "Homed";

void stepOnce(bool forward) {
  digitalWrite(DIR_PIN, forward ? HIGH : LOW);
  digitalWrite(STEP_PIN, HIGH);
  delayMicroseconds(PULSE_US);
  digitalWrite(STEP_PIN, LOW);
  delayMicroseconds(PULSE_US);
  position += forward ? 1 : -1;
}

void goToSteps(long wanted) {
  while (position != wanted) stepOnce(position < wanted);
}

void homeMotor() {
  // Back off until the switch closes, at most two turns.
  long count = 0;
  while (digitalRead(HOME_PIN) == HIGH && count < 2L * STEPS_PER_REV) {
    stepOnce(false);
    count++;
  }
  position = 0;
  strcpy(status, digitalRead(HOME_PIN) == LOW ? "Homed" : "Home not found");
}

long positionDeg() {
  return position * 360 / STEPS_PER_REV;
}

void showScreen() {
  lcd.clear();
  lcd.setCursor(0, 0);
  lcd.print("Stepper positioner");
  lcd.setCursor(0, 1);
  lcd.print("Target:   ");
  if (typedDeg >= 0) lcd.print(typedDeg); else lcd.print(targetDeg);
  lcd.setCursor(0, 2);
  lcd.print("Position: ");
  lcd.print(positionDeg());
  lcd.setCursor(0, 3);
  lcd.print(status);
}

void setup() {
  pinMode(STEP_PIN, OUTPUT);
  pinMode(DIR_PIN, OUTPUT);
  pinMode(HOME_PIN, INPUT_PULLUP);
  pinMode(LED_PIN, OUTPUT);
  lcd.begin(20, 4);
  showScreen();
}

void loop() {
  char k = pad.getKey();
  if (!k) return;
  if (k >= '0' && k <= '9') {
    int next = (typedDeg < 0 ? 0 : typedDeg) * 10 + (k - '0');
    if (next <= 359) typedDeg = next;
    strcpy(status, "Typing");
  } else if (k == '#') {
    if (typedDeg >= 0) {
      targetDeg = typedDeg;
      typedDeg = -1;
      strcpy(status, "Moving");
      showScreen();
      digitalWrite(LED_PIN, LOW);
      goToSteps((long)targetDeg * STEPS_PER_REV / 360);
      digitalWrite(LED_PIN, HIGH);
      strcpy(status, "At target");
    }
  } else if (k == '*') {
    if (typedDeg >= 0) {
      typedDeg = -1;
      strcpy(status, "Cleared");
    } else {
      strcpy(status, "Homing");
      showScreen();
      homeMotor();
      targetDeg = 0;
    }
  }
  showScreen();
}
