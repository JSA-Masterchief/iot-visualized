// Servo speed dial: the pot on A0 sets how fast the pointer circles; the servo on D9 shows the speed.
// The button on D2 clicks. Mouse.move is called with small steps around a circle.
#include <Mouse.h>
#include <Servo.h>

const byte POT_PIN = A0;
const byte BTN = 2;
const byte SERVO_PIN = 9;
const int RADIUS = 30;           // pixels
const int MAX_SPEED = 40;        // steps per revolution count at full pot

Servo dial;
float angleRad = 0;
int lastBtn = HIGH;

void setup() {
  pinMode(BTN, INPUT_PULLUP);
  dial.attach(SERVO_PIN);
  Mouse.begin();
}

void loop() {
  int raw = analogRead(POT_PIN);
  int speed = map(raw, 0, 1023, 1, MAX_SPEED);   // 1 to 40 steps per turn
  dial.write(map(raw, 0, 1023, 0, 180));         // the needle follows the pot

  // Move one small step around the circle.
  float step = 2.0 * PI / speed;
  angleRad += step;
  int dx = (int)(cos(angleRad) * RADIUS) - (int)(cos(angleRad - step) * RADIUS);
  int dy = (int)(sin(angleRad) * RADIUS) - (int)(sin(angleRad - step) * RADIUS);
  Mouse.move(dx, dy, 0);

  int b = digitalRead(BTN);
  if (lastBtn == HIGH && b == LOW) {
    Mouse.click(MOUSE_LEFT);
    delay(150);
  }
  lastBtn = b;
  delay(30);
}
