// Joystick mouse with speed modes. A thumb joystick (A0 = one axis, A1 = the other) moves the pointer.
// Left and right buttons click. The mode button toggles fast and precise speed; the LED is on in fast mode.
#include <Mouse.h>

const byte AXIS_X = A0;
const byte AXIS_Y = A1;
const byte LEFT_BTN = 2;
const byte RIGHT_BTN = 3;
const byte MODE_BTN = 4;
const byte LED_PIN = 5;
const int DEAD_ZONE = 40;     // counts around the centre that count as still
const int FAST = 9;           // pixels per step in fast mode
const int PRECISE = 2;        // pixels per step in precise mode

int centreX = 512;
int centreY = 512;
bool fast = true;
int lastMode = HIGH;
int lastLeft = HIGH;
int lastRight = HIGH;

long averageOf(byte pin) {
  long sum = 0;
  for (byte i = 0; i < 20; i++) {
    sum += analogRead(pin);
    delay(5);
  }
  return sum / 20;
}

int axisSpeed(int raw, int centre, int speed) {
  int d = raw - centre;
  if (abs(d) < DEAD_ZONE) return 0;
  // Scale the stick deflection (up to about 500 counts) into a speed.
  return map(d, -500, 500, -speed, speed);
}

void setup() {
  pinMode(LEFT_BTN, INPUT_PULLUP);
  pinMode(RIGHT_BTN, INPUT_PULLUP);
  pinMode(MODE_BTN, INPUT_PULLUP);
  pinMode(LED_PIN, OUTPUT);
  Serial.begin(9600);
  centreX = averageOf(AXIS_X);
  centreY = averageOf(AXIS_Y);
  Mouse.begin();
}

void loop() {
  int m = digitalRead(MODE_BTN);
  if (lastMode == HIGH && m == LOW) {
    fast = !fast;
    delay(200);
  }
  lastMode = m;
  digitalWrite(LED_PIN, fast ? HIGH : LOW);

  int speed = fast ? FAST : PRECISE;
  int dx = axisSpeed(analogRead(AXIS_X), centreX, speed);
  int dy = axisSpeed(analogRead(AXIS_Y), centreY, speed);
  if (dx || dy) Mouse.move(dx, -dy, 0);   // the stick's up is the screen's up

  int l = digitalRead(LEFT_BTN);
  if (lastLeft == HIGH && l == LOW) Mouse.press(MOUSE_LEFT);
  if (lastLeft == LOW && l == HIGH) Mouse.release(MOUSE_LEFT);
  lastLeft = l;

  int r = digitalRead(RIGHT_BTN);
  if (lastRight == HIGH && r == LOW) Mouse.press(MOUSE_RIGHT);
  if (lastRight == LOW && r == HIGH) Mouse.release(MOUSE_RIGHT);
  lastRight = r;

  delay(15);
}
