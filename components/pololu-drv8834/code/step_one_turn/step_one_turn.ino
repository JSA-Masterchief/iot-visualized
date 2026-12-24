// Stepper driver test: 200 full steps (one turn of a 1.8 degree motor), then reverse.
// Wiring: STEP -> D3, DIR -> D4, GND -> GND, EN -> GND, SLP -> 5V.
// M0 and M1 are left open for full steps (M0 floats, M1 has a pull-down).
// The motor needs its own supply on VMOT (2.5 to 10.8 V). Switch it off before you plug or unplug the motor.

const int STEP_PIN = 3;
const int DIR_PIN = 4;

void setup() {
  pinMode(STEP_PIN, OUTPUT);
  pinMode(DIR_PIN, OUTPUT);
  digitalWrite(STEP_PIN, LOW);
  digitalWrite(DIR_PIN, HIGH);
}

void loop() {
  for (int i = 0; i < 200; i++) {
    digitalWrite(STEP_PIN, HIGH);
    delayMicroseconds(1000);
    digitalWrite(STEP_PIN, LOW);
    delayMicroseconds(1000);
  }
  delay(1000);
  digitalWrite(DIR_PIN, !digitalRead(DIR_PIN));
}
