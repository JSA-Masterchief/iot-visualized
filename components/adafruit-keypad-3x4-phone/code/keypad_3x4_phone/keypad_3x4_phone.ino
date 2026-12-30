// 3x4 phone-style keypad: print the key you press
// Uses the Keypad library (Mark Stanley, Alexander Brevig).
// Wiring: rows R1..R4 -> D9..D6, columns C1..C3 -> D5..D3. No power wire is needed.

#include <Keypad.h>

const byte ROWS = 4;
const byte COLS = 3;
char keys[ROWS][COLS] = {
  {'1', '2', '3'},
  {'4', '5', '6'},
  {'7', '8', '9'},
  {'*', '0', '#'}
};
byte rowPins[ROWS] = {9, 8, 7, 6};
byte colPins[COLS] = {5, 4, 3};

Keypad pad = Keypad(makeKeymap(keys), rowPins, colPins, ROWS, COLS);

void setup() {
  Serial.begin(9600);
}

void loop() {
  char k = pad.getKey();
  if (k) Serial.println(k);
}
