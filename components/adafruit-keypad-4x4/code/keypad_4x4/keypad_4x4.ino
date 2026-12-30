// 4x4 keypad: print the key you press
// Uses the Keypad library (Mark Stanley, Alexander Brevig).
// Wiring: rows R1..R4 -> D9..D6, columns C1..C4 -> D5..D2. No power wire is needed.

#include <Keypad.h>

const byte ROWS = 4;
const byte COLS = 4;
char keys[ROWS][COLS] = {
  {'1', '2', '3', 'A'},
  {'4', '5', '6', 'B'},
  {'7', '8', '9', 'C'},
  {'*', '0', '#', 'D'}
};
byte rowPins[ROWS] = {9, 8, 7, 6};
byte colPins[COLS] = {5, 4, 3, 2};

Keypad pad = Keypad(makeKeymap(keys), rowPins, colPins, ROWS, COLS);

void setup() {
  Serial.begin(9600);
}

void loop() {
  char k = pad.getKey();
  if (k) Serial.println(k);
}
