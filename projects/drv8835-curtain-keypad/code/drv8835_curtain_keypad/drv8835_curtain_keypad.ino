// Keypad curtain: DRV8835 in IN/IN mode (AIN1 D5 forward, AIN2 D6 reverse), end switches D2 (top) and D4 (bottom),
// keypad rows A0..A3, columns D7..D9, 16x2 LCD on I2C (0x27).
// Keys: 1 opens (runs up to the top switch), 2 closes (runs down to the bottom), * stops.

#include <Wire.h>
#include <Keypad.h>
#include <LiquidCrystal_I2C.h>

LiquidCrystal_I2C lcd(0x27, 16, 2);

const byte ROWS = 4;
const byte COLS = 3;
char keys[ROWS][COLS] = {
  {'1', '2', '3'},
  {'4', '5', '6'},
  {'7', '8', '9'},
  {'*', '0', '#'}
};
byte rowPins[ROWS] = {A0, A1, A2, A3};
byte colPins[COLS] = {7, 8, 9};
Keypad pad = Keypad(makeKeymap(keys), rowPins, colPins, ROWS, COLS);

const int PIN_FWD = 5;          // AIN1: runs the curtain up
const int PIN_REV = 6;          // AIN2: runs the curtain down
const int PIN_TOP = 2;          // bump switch, LOW when pressed
const int PIN_BOTTOM = 4;       // bump switch, LOW when pressed
const int SPEED = 160;          // about 6 V from the 9 V battery
const unsigned long MAX_RUN_MS = 12000UL;

enum State { S_IDLE, S_OPENING, S_CLOSING, S_FAULT };
State state = S_IDLE;
unsigned long runStartMs = 0;
unsigned long lastScreenMs = 0;

bool topPressed() { return digitalRead(PIN_TOP) == LOW; }
bool bottomPressed() { return digitalRead(PIN_BOTTOM) == LOW; }

void motor(int speed) {
  // speed > 0 runs up, speed < 0 runs down, 0 stops
  if (speed > 0) {
    analogWrite(PIN_REV, 0);
    analogWrite(PIN_FWD, speed);
  } else if (speed < 0) {
    analogWrite(PIN_FWD, 0);
    analogWrite(PIN_REV, -speed);
  } else {
    analogWrite(PIN_FWD, 0);
    analogWrite(PIN_REV, 0);
  }
}

void startOpening() {
  if (topPressed()) return;     // already fully open
  state = S_OPENING;
  runStartMs = millis();
  motor(SPEED);
}

void startClosing() {
  if (bottomPressed()) return;  // already fully closed
  state = S_CLOSING;
  runStartMs = millis();
  motor(-SPEED);
}

void stopCurtain() {
  motor(0);
  state = S_IDLE;
}

void handleKey(char k) {
  if (k == '*') {
    stopCurtain();
  } else if (state == S_FAULT) {
    return;                      // only * clears a fault
  } else if (k == '1') {
    startOpening();
  } else if (k == '2') {
    startClosing();
  }
}

void runMoves() {
  if (state == S_OPENING) {
    if (topPressed()) {
      stopCurtain();
    } else if (millis() - runStartMs > MAX_RUN_MS) {
      motor(0);
      state = S_FAULT;
    }
  } else if (state == S_CLOSING) {
    if (bottomPressed()) {
      stopCurtain();
    } else if (millis() - runStartMs > MAX_RUN_MS) {
      motor(0);
      state = S_FAULT;
    }
  }
}

void drawScreen() {
  lcd.setCursor(0, 0);
  switch (state) {
    case S_IDLE: lcd.print("IDLE            "); break;
    case S_OPENING: lcd.print("OPENING         "); break;
    case S_CLOSING: lcd.print("CLOSING         "); break;
    case S_FAULT: lcd.print("FAULT: press *  "); break;
  }
  lcd.setCursor(0, 1);
  if (topPressed()) {
    lcd.print("position: OPEN  ");
  } else if (bottomPressed()) {
    lcd.print("position: CLOSED");
  } else {
    lcd.print("position: MID   ");
  }
}

void setup() {
  pinMode(PIN_FWD, OUTPUT);
  pinMode(PIN_REV, OUTPUT);
  pinMode(PIN_TOP, INPUT_PULLUP);
  pinMode(PIN_BOTTOM, INPUT_PULLUP);
  motor(0);

  lcd.init();
  lcd.backlight();
  lcd.print("Curtain ready");
  delay(800);
  lcd.clear();
}

void loop() {
  char k = pad.getKey();
  if (k) handleKey(k);

  runMoves();

  if (millis() - lastScreenMs > 200) {
    lastScreenMs = millis();
    drawScreen();
  }
  delay(5);
}
