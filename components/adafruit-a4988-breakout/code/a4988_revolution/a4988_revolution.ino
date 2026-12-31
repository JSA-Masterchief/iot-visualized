// Spin a stepper one revolution each way with the A4988 breakout, no library.
// Wiring: VDD -> 5V, GND -> GND, STEP -> D2, DIR -> D3, EN -> D4, RST -> D5, SLP -> D6. Motor power (8V to 35V) goes to the + and GND
// terminal block pins, never to the Arduino. MS1, MS2 and MS3 are left open: 1/16 microstepping, so 200 * 16 steps per turn.

const int PIN_STEP = 2;
const int PIN_DIR = 3;
const int PIN_EN = 4;
const int PIN_RST = 5;
const int PIN_SLP = 6;
const int STEPS_PER_REV = 200 * 16;

void setup() {
  pinMode(PIN_STEP, OUTPUT);
  pinMode(PIN_DIR, OUTPUT);
  pinMode(PIN_EN, OUTPUT);
  pinMode(PIN_RST, OUTPUT);
  pinMode(PIN_SLP, OUTPUT);
  digitalWrite(PIN_RST, HIGH);   // out of reset
  digitalWrite(PIN_SLP, HIGH);   // not asleep
  digitalWrite(PIN_EN, LOW);     // outputs enabled (EN high disables them)
}

void turn(bool clockwise) {
  digitalWrite(PIN_DIR, clockwise ? HIGH : LOW);   // high turns the motor clockwise
  for (int i = 0; i < STEPS_PER_REV; i++) {
    digitalWrite(PIN_STEP, HIGH);
    delayMicroseconds(200);
    digitalWrite(PIN_STEP, LOW);
    delayMicroseconds(200);
  }
}

void loop() {
  turn(true);
  delay(500);
  turn(false);
  delay(500);
}
