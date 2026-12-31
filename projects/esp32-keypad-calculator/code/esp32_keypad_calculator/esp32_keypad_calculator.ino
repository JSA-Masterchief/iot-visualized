// Keypad calculator on an ESP32 DevKitC.
// Keypad rows GPIO32, 33, 25, 26; columns GPIO27, 14, 13, 23.
// Keys: 0-9 digits, A + , B - , C x , D / , # =, * clear.
// OLED on SDA GPIO21 / SCL GPIO22.

#include <Wire.h>
#include <Keypad.h>
#include <Adafruit_SSD1306.h>

const byte ROWS = 4, COLS = 4;
char keys[ROWS][COLS] = {
  {'1', '2', '3', 'A'},
  {'4', '5', '6', 'B'},
  {'7', '8', '9', 'C'},
  {'*', '0', '#', 'D'}
};
byte rowPins[ROWS] = {32, 33, 25, 26};
byte colPins[COLS] = {27, 14, 13, 23};
Keypad keypad = Keypad(makeKeymap(keys), rowPins, colPins, ROWS, COLS);
Adafruit_SSD1306 display(128, 32, &Wire, -1);

String entry = "";        // the number being typed
String expr = "";         // the expression on the top line
String result = "";
double first = 0;
char op = 0;
bool haveFirst = false;

double toNumber(const String &s) { return s.length() ? s.toDouble() : 0; }

String fmt(double v) {
  char buf[24];
  if (v == (long)v) snprintf(buf, sizeof(buf), "%ld", (long)v);
  else snprintf(buf, sizeof(buf), "%.3f", v);
  return String(buf);
}

void show() {
  display.clearDisplay();
  display.setTextColor(SSD1306_WHITE);
  display.setTextSize(1);
  display.setCursor(0, 0);
  display.print(expr);
  display.setTextSize(2);
  display.setCursor(0, 12);
  display.print(entry.length() ? entry : (result.length() ? result : "0"));
  display.display();
}

char opSymbol(char k) {
  if (k == 'A') return '+';
  if (k == 'B') return '-';
  if (k == 'C') return 'x';
  return '/';
}

double apply(double a, char o, double b, bool &error) {
  error = false;
  if (o == '+') return a + b;
  if (o == '-') return a - b;
  if (o == 'x') return a * b;
  if (b == 0) { error = true; return 0; }
  return a / b;
}

void pressOperator(char k) {
  if (entry.length()) {
    if (haveFirst && op) {               // chain: 2 + 3 + becomes 5 +
      bool err;
      first = apply(first, op, toNumber(entry), err);
      if (err) { expr = "ERR"; entry = ""; haveFirst = false; op = 0; return; }
    } else {
      first = toNumber(entry);
    }
    haveFirst = true;
    entry = "";
  }
  if (!haveFirst) return;
  op = opSymbol(k);
  expr = fmt(first) + " " + String(op);
}

void pressEquals() {
  if (!haveFirst || !op) return;
  bool err;
  double second = toNumber(entry);
  double r = apply(first, op, second, err);
  expr = fmt(first) + " " + String(op) + " " + fmt(second) + " =";
  if (err) {
    result = "ERR";
  } else {
    result = fmt(r);
    first = r;
  }
  entry = "";
  op = 0;
  haveFirst = false;
}

void handleKey(char k) {
  if (k >= '0' && k <= '9') {
    if (entry.length() < 9) entry += k;
  } else if (k == 'A' || k == 'B' || k == 'C' || k == 'D') {
    pressOperator(k);
  } else if (k == '#') {
    pressEquals();
  } else if (k == '*') {
    entry = "";
    expr = "";
    result = "";
    first = 0;
    op = 0;
    haveFirst = false;
  }
  show();
}

void setup() {
  Serial.begin(115200);
  Wire.begin(21, 22);
  display.begin(SSD1306_SWITCHCAPVCC, 0x3C);
  keypad.setDebounceTime(40);
  show();
}

void loop() {
  char k = keypad.getKey();
  if (k) {
    handleKey(k);
    Serial.println(k);
  }
}
