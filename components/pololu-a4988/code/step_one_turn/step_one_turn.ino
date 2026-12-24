// Stepper driver test: 200 full steps (one turn of a 1.8 degree motor), then reverse.
// Wiring: STEP -> D3, DIR -> D4, EN -> GND, RST and SLP -> 5V, GND -> GND,
//         VDD -> 5V (A4988 only). MS1, MS2 and MS3 are left open for full steps.
// The motor needs its own supply on VMOT. Switch that supply off before you plug or unplug the motor.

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
    delayMicroseconds(1000);     // the driver needs at least 1 us high and 1 us low
    digitalWrite(STEP_PIN, LOW);
    delayMicroseconds(1000);
  }
  delay(1000);
  digitalWrite(DIR_PIN, !digitalRead(DIR_PIN));   // reverse for the next turn
}
