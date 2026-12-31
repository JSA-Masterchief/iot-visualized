// DRV8874 test in PHASE/ENABLE mode: ramp the motor forward, coast, ramp it back, coast. Repeats.
// Wiring: VIN -> motor supply (4.5 V to 37 V, separate battery), GND_1 -> GND,
//         EN_IN1 -> D9 (PWM speed), PH_IN2 -> D8 (direction), PMODE tied to GND, SLEEP tied to 5V.
// PMODE must be low when SLEEP goes high, or the driver latches a different control mode.

const int PH_PIN = 8;
const int EN_PIN = 9;

void ramp(bool forward) {
  digitalWrite(PH_PIN, forward ? HIGH : LOW);
  for (int s = 0; s <= 255; s += 5) {
    analogWrite(EN_PIN, s);
    delay(40);
  }
  analogWrite(EN_PIN, 0);
  delay(1000);
}

void setup() {
  pinMode(PH_PIN, OUTPUT);
  pinMode(EN_PIN, OUTPUT);
  analogWrite(EN_PIN, 0);
}

void loop() {
  ramp(true);
  ramp(false);
}
