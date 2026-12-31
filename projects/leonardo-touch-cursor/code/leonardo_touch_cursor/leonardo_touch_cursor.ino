// Touch cursor: four capacitive touch pads move the mouse pointer while they are touched.
// D2 = up, D3 = down, D4 = left, D5 = right.
#include <Mouse.h>

const byte UP_PIN = 2;
const byte DOWN_PIN = 3;
const byte LEFT_PIN = 4;
const byte RIGHT_PIN = 5;
const int STEP = 4;          // pixels per update while touched

void setup() {
  pinMode(UP_PIN, INPUT);
  pinMode(DOWN_PIN, INPUT);
  pinMode(LEFT_PIN, INPUT);
  pinMode(RIGHT_PIN, INPUT);
  Mouse.begin();
}

void loop() {
  int dx = 0;
  int dy = 0;
  if (digitalRead(UP_PIN) == HIGH) dy -= STEP;      // the screen's y grows downward
  if (digitalRead(DOWN_PIN) == HIGH) dy += STEP;
  if (digitalRead(LEFT_PIN) == HIGH) dx -= STEP;
  if (digitalRead(RIGHT_PIN) == HIGH) dx += STEP;
  if (dx || dy) Mouse.move(dx, dy, 0);
  delay(15);
}
