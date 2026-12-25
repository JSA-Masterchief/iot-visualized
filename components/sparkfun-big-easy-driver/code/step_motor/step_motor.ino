// Turn the stepper 200 full steps one way, pause, then 200 steps back.
// Wiring (SparkFun Big Easy Driver hookup guide): STEP -> D2, DIR -> D3, MS1 -> D4, MS2 -> D5, MS3 -> D6, ENABLE -> D7, GND -> GND.
// MS1, MS2 and MS3 all LOW give full steps (guide truth table). A common 1.8 degree motor turns once per 200 full steps.
// The driver needs its M+ supply (8 to 35 V) and a current set with the board's trimmer (guide).

const int STEP_PIN = 2;
const int DIR_PIN = 3;
const int MS1_PIN = 4;
const int MS2_PIN = 5;
const int MS3_PIN = 6;
const int ENABLE_PIN = 7;

void setup() {
  pinMode(STEP_PIN, OUTPUT);
  pinMode(DIR_PIN, OUTPUT);
  pinMode(MS1_PIN, OUTPUT);
  pinMode(MS2_PIN, OUTPUT);
  pinMode(MS3_PIN, OUTPUT);
  pinMode(ENABLE_PIN, OUTPUT);
  digitalWrite(STEP_PIN, LOW);
  digitalWrite(MS1_PIN, LOW);      // LOW, LOW, LOW = full step
  digitalWrite(MS2_PIN, LOW);
  digitalWrite(MS3_PIN, LOW);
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
