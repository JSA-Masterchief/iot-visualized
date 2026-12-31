// Turn a stepper one revolution each way with STEP and DIR pulses (200 full steps per turn for a 1.8 degree motor).
// Wiring: GND -> GND, STEP -> D3, DIR -> D4. The motor runs from its own supply on VMOT, never from the Uno.

const int STEP_PIN = 3;
const int DIR_PIN = 4;

void turn(int steps, bool forward) {
  digitalWrite(DIR_PIN, forward ? HIGH : LOW);
  for (int i = 0; i < steps; i++) {
    digitalWrite(STEP_PIN, HIGH);
    delayMicroseconds(1000);
    digitalWrite(STEP_PIN, LOW);
    delayMicroseconds(1000);
  }
}

void setup() {
  pinMode(STEP_PIN, OUTPUT);
  pinMode(DIR_PIN, OUTPUT);
  digitalWrite(STEP_PIN, LOW);
}

void loop() {
  turn(200, true);
  delay(1000);
  turn(200, false);
  delay(1000);
}
