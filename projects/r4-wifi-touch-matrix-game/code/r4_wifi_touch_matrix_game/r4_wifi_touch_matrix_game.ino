// Touch dot: a dot on the 12 x 8 LED matrix moves left or right with two touch pads.
// Touching both pads puts the dot back in the middle.
#include <string.h>
#include "Arduino_LED_Matrix.h"

const byte LEFT_PIN = 2;
const byte RIGHT_PIN = 3;
const unsigned long STEP_MS = 180;

ArduinoLEDMatrix matrix;
uint8_t frame[8][12];
int column = 6;
unsigned long lastStep = 0;

void draw() {
  memset(frame, 0, sizeof(frame));
  frame[3][column] = 1;
  frame[4][column] = 1;
  matrix.renderBitmap(frame, 8, 12);
}

void setup() {
  pinMode(LEFT_PIN, INPUT);
  pinMode(RIGHT_PIN, INPUT);
  matrix.begin();
  draw();
}

void loop() {
  bool left = digitalRead(LEFT_PIN) == HIGH;
  bool right = digitalRead(RIGHT_PIN) == HIGH;
  if (left && right) {
    column = 6;
    draw();
    delay(400);
    return;
  }
  if (millis() - lastStep >= STEP_MS) {
    if (left && column > 0) column--;
    if (right && column < 11) column++;
    draw();
    lastStep = millis();
  }
  delay(10);
}
