// Keypad motor speed dial: 0-9 set the speed, A runs forward, B runs reverse, * stops.
// DRV8833 bridge A: AIN1 drives forward (PWM), AIN2 drives reverse (PWM). Both LOW = coast.
#include <Keypad.h>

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

const byte IN_FWD = 8;     // AIN1
const byte IN_REV = 9;     // AIN2
const byte RUN_LED = 10;

int level = 0;             // 0 to 9
char dir = 0;              // 'A' forward, 'B' reverse, 0 stopped

void drive() {
  int pwm = map(level, 0, 9, 0, 255);
  if (dir == 'A') {
    analogWrite(IN_REV, 0);
    analogWrite(IN_FWD, pwm);
  } else if (dir == 'B') {
    analogWrite(IN_FWD, 0);
    analogWrite(IN_REV, pwm);
  } else {
    analogWrite(IN_FWD, 0);
    analogWrite(IN_REV, 0);
  }
  digitalWrite(RUN_LED, (dir && pwm > 0) ? HIGH : LOW);

  Serial.print("level ");
  Serial.print(level);
  Serial.print(" direction ");
  Serial.println(dir ? (char)dir : '-');
}

void setup() {
  Serial.begin(9600);
  pinMode(RUN_LED, OUTPUT);
  drive();
}

void loop() {
  char k = pad.getKey();
  if (!k) return;
  if (k >= '0' && k <= '9') {
    level = k - '0';
  } else if (k == 'A' || k == 'B') {
    dir = k;
  } else if (k == '*') {
    dir = 0;
  }
  drive();
}
