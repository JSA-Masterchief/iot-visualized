// Joystick mouse for the Adafruit Feather M0 Express.
// The X and Y axes are analog voltages on A0 and A1. The stick press
// on D5 clicks the left mouse button.
#include <Mouse.h>

const int X_PIN = A0;
const int Y_PIN = A1;
const int PRESS_PIN = 5;
const int DEAD_ZONE = 40;      // ADC counts around the centre that are ignored
const int MAX_SPEED = 12;      // pixels per update at full deflection

int centerX = 512;
int centerY = 512;
bool wasPressed = false;

void setup() {
  pinMode(PRESS_PIN, INPUT_PULLUP);
  analogReadResolution(10);

  long sx = 0, sy = 0;
  for (int i = 0; i < 32; i++) {        // average 32 readings at rest
    sx += analogRead(X_PIN);
    sy += analogRead(Y_PIN);
    delay(10);
  }
  centerX = sx / 32;
  centerY = sy / 32;

  Mouse.begin();
}

int axisSpeed(int raw, int center) {
  int d = raw - center;
  int mag = abs(d);
  if (mag < DEAD_ZONE) return 0;
  int span = (d > 0) ? (1023 - center) : center;
  int speed = map(mag, DEAD_ZONE, span, 1, MAX_SPEED);
  return (d > 0) ? speed : -speed;
}

void loop() {
  int dx = axisSpeed(analogRead(X_PIN), centerX);
  int dy = axisSpeed(analogRead(Y_PIN), centerY);
  if (dx != 0 || dy != 0) {
    Mouse.move(dx, dy, 0);
  }

  bool pressed = (digitalRead(PRESS_PIN) == LOW);
  if (pressed && !wasPressed) {
    Mouse.click(MOUSE_LEFT);
  }
  wasPressed = pressed;

  delay(15);
}
