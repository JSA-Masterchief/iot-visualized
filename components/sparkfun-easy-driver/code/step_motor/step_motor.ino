// Turn the stepper 200 full steps one way, pause, then 200 steps back.
// Wiring (SparkFun EasyDriver hookup guide): STEP -> D2, DIR -> D3, MS1 -> D4, MS2 -> D5, ENABLE -> D6, GND -> GND.
// MS1 LOW and MS2 LOW give full steps (guide truth table). A common 1.8 degree motor turns once per 200 full steps.
// Set the current with the trimmer on the board first (guide), and power M+ separately from 6 to 30 V.

const int STEP_PIN = 2;
const int DIR_PIN = 3;
const int MS1_PIN = 4;
const int MS2_PIN = 5;
const int ENABLE_PIN = 6;

void setup() {
  pinMode(STEP_PIN, OUTPUT);
  pinMode(DIR_PIN, OUTPUT);
  pinMode(MS1_PIN, OUTPUT);
  pinMode(MS2_PIN, OUTPUT);
  pinMode(ENABLE_PIN, OUTPUT);
  digitalWrite(STEP_PIN, LOW);
  digitalWrite(MS1_PIN, LOW);      // LOW, LOW = full step
  digitalWrite(MS2_PIN, LOW);
  digitalWrite(ENABLE_PIN, LOW);   // LOW = outputs on
}

void stepMotor(int steps) {
  for (int i = 0; i < steps; i++) {
    digitalWrite(STEP_PIN, HIGH);  // the driver steps on the rising edge
    delayMicroseconds(800);
    digitalWrite(STEP_PIN, LOW);
    delayMicroseconds(800);
  }
}

void loop() {
  digitalWrite(DIR_PIN, LOW);
  stepMotor(200);
  delay(1000);
  digitalWrite(DIR_PIN, HIGH);
  stepMotor(200);
  delay(1000);
}
