// Two-axis jog stage: two STSPIN220 drivers (STEP/DIR/EN), joystick on A0 (X) and A1 (Y),
// stick button D8 = fast mode, zero button D9, LED D10 lights after a zero.
// X driver: STEP D2, DIR D3, EN D4.  Y driver: STEP D5, DIR D6, EN D7.

const int PIN_JOY_X = A0;
const int PIN_JOY_Y = A1;
const int PIN_FAST = 8;
const int PIN_ZERO = 9;
const int PIN_LED = 10;

struct Axis {
  int stepPin;
  int dirPin;
  int enPin;
  long position;          // microsteps from the zero point
  unsigned long nextUs;   // time of the next microstep
  int centre;             // resting reading of the stick on this axis
};

Axis axisX = {2, 3, 4, 0, 0, 512};
Axis axisY = {5, 6, 7, 0, 0, 512};

const int DEADZONE = 60;
const unsigned long SLOWEST_US = 4000;   // time between microsteps at the edge of the push
const unsigned long FASTEST_US = 800;    // time between microsteps at full push
bool fast = false;
bool lastFast = LOW;          // KY-023 SW is HIGH when the stick is pressed
bool lastZero = HIGH;
unsigned long zeroLedUntil = 0;
unsigned long lastPrintMs = 0;

void calibrate() {
  long sx = 0, sy = 0;
  for (int i = 0; i < 40; i++) {
    sx += analogRead(PIN_JOY_X);
    sy += analogRead(PIN_JOY_Y);
    delay(20);
  }
  axisX.centre = sx / 40;
  axisY.centre = sy / 40;
}

// Returns -512 to +512 with a dead zone around the centre.
int deflection(int raw, int centre) {
  int d = raw - centre;
  if (abs(d) < DEADZONE) return 0;
  if (d > 0) return d - DEADZONE;
  return d + DEADZONE;
}

void setupAxis(Axis &a) {
  pinMode(a.stepPin, OUTPUT);
  pinMode(a.dirPin, OUTPUT);
  pinMode(a.enPin, OUTPUT);
  digitalWrite(a.stepPin, LOW);
  digitalWrite(a.enPin, HIGH);     // STSPIN220 EN is active high: HIGH enables the outputs
}

void moveAxis(Axis &a, int d) {
  if (d == 0) return;
  digitalWrite(a.dirPin, d > 0 ? HIGH : LOW);
  unsigned long now = micros();
  if (now < a.nextUs) return;

  // the further the push, the shorter the wait between microsteps
  long magnitude = abs(d);                          // 1 to 452 after the dead zone
  unsigned long interval = map(magnitude, 1, 452, SLOWEST_US, FASTEST_US);
  if (fast) interval /= 2;

  digitalWrite(a.stepPin, HIGH);
  delayMicroseconds(4);
  digitalWrite(a.stepPin, LOW);
  a.position += (d > 0) ? 1 : -1;
  a.nextUs = now + interval;
}

void setup() {
  setupAxis(axisX);
  setupAxis(axisY);
  pinMode(PIN_FAST, INPUT);
  pinMode(PIN_ZERO, INPUT_PULLUP);
  pinMode(PIN_LED, OUTPUT);
  digitalWrite(PIN_LED, LOW);
  Serial.begin(9600);
  calibrate();
  Serial.println("Stage ready. Push the stick to jog. Press the zero button to set zero.");
}

void checkButtons() {
  bool f = digitalRead(PIN_FAST);
  if (lastFast == LOW && f == HIGH) fast = !fast;
  lastFast = f;

  bool z = digitalRead(PIN_ZERO);
  if (lastZero == HIGH && z == LOW) {
    axisX.position = 0;
    axisY.position = 0;
    zeroLedUntil = millis() + 2000;
    Serial.println("zeroed");
  }
  lastZero = z;
}

void loop() {
  checkButtons();

  int dx = deflection(analogRead(PIN_JOY_X), axisX.centre);
  int dy = deflection(analogRead(PIN_JOY_Y), axisY.centre);
  moveAxis(axisX, dx);
  moveAxis(axisY, dy);

  bool atZero = axisX.position == 0 && axisY.position == 0;
  digitalWrite(PIN_LED, (atZero || millis() < zeroLedUntil) ? HIGH : LOW);

  if (millis() - lastPrintMs > 500) {
    lastPrintMs = millis();
    Serial.print("x ");
    Serial.print(axisX.position);
    Serial.print("  y ");
    Serial.println(axisY.position);
  }
}
