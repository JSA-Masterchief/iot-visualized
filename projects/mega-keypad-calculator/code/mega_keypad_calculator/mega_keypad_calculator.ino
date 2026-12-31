// Four-function calculator: keypad input, 20x4 LCD, key beep, busy and error LEDs.
// Keys: 0-9 digits, A = +, B = -, C = x, D = /, # = equals, * = clear.
// Calculations run left to right (no operator precedence).
#include <Keypad.h>
#include <LiquidCrystal.h>
#include <string.h>

const byte ROWS = 4;
const byte COLS = 4;
char keymap[ROWS][COLS] = {
  {'1', '2', '3', 'A'},
  {'4', '5', '6', 'B'},
  {'7', '8', '9', 'C'},
  {'*', '0', '#', 'D'}
};
byte rowPins[ROWS] = {22, 23, 24, 25};
byte colPins[COLS] = {26, 27, 28, 29};
Keypad pad = Keypad(makeKeymap(keymap), rowPins, colPins, ROWS, COLS);

LiquidCrystal lcd(40, 41, 42, 43, 44, 45);   // RS, E, D4, D5, D6, D7
const byte BEEP_PIN = 10;
const byte BUSY_PIN = 11;
const byte ERR_PIN = 12;
const float LIMIT = 9999999.0;               // results beyond 7 digits are an error

float total = 0;        // running total
long entry = 0;         // number being typed (up to 6 digits)
bool typing = false;
char op = 0;            // pending operator: '+', '-', 'x', '/' or 0
bool error = false;
char errorText[21] = "";

void setError(const char *msg) {
  error = true;
  strncpy(errorText, msg, 20);
  errorText[20] = 0;
}

// Apply the pending operator to the total and the typed number.
bool applyOp() {
  if (op == 0) {
    if (typing) total = entry;
    return true;
  }
  float b = entry;
  float r = total;
  if (op == '+') r = total + b;
  else if (op == '-') r = total - b;
  else if (op == 'x') r = total * b;
  else if (op == '/') {
    if (b == 0) { setError("Cannot divide by 0"); return false; }
    r = total / b;
  }
  if (r > LIMIT || r < -LIMIT) { setError("Result too big"); return false; }
  total = r;
  return true;
}

void pressOp(char k) {
  if (op && !typing) { op = k; return; }     // changing the operator before a number
  if (!applyOp()) { op = 0; entry = 0; typing = false; return; }
  op = k;
  entry = 0;
  typing = false;
}

void equals() {
  if (!applyOp()) { op = 0; entry = 0; typing = false; return; }
  op = 0;
  entry = 0;
  typing = false;
}

void clearAll() {
  total = 0; entry = 0; typing = false; op = 0; error = false; errorText[0] = 0;
}

void showScreen() {
  lcd.clear();
  lcd.setCursor(0, 0);
  lcd.print("Calculator");
  lcd.setCursor(0, 1);
  lcd.print("Entry: ");
  lcd.print(entry);
  lcd.setCursor(0, 2);
  lcd.print("Total: ");
  lcd.print((long)total);
  lcd.setCursor(0, 3);
  if (error) {
    lcd.print(errorText);
  } else {
    lcd.print("Op: ");
    lcd.print(op ? op : '-');
  }
  digitalWrite(BUSY_PIN, typing ? HIGH : LOW);
  digitalWrite(ERR_PIN, error ? HIGH : LOW);
}

void setup() {
  pinMode(BUSY_PIN, OUTPUT);
  pinMode(ERR_PIN, OUTPUT);
  lcd.begin(20, 4);
  showScreen();
}

void loop() {
  char k = pad.getKey();
  if (!k) return;
  tone(BEEP_PIN, 2300, 30);
  if (error && k != '*') return;             // only * clears an error
  if (k >= '0' && k <= '9') {
    if (!typing) entry = 0;
    if (entry <= 99999) entry = entry * 10 + (k - '0');   // six digits at most
    typing = true;
  } else if (k == '*') {
    clearAll();
  } else if (k == '#') {
    equals();
  } else if (k == 'A') {
    pressOp('+');
  } else if (k == 'B') {
    pressOp('-');
  } else if (k == 'C') {
    pressOp('x');
  } else if (k == 'D') {
    pressOp('/');
  }
  showScreen();
}
