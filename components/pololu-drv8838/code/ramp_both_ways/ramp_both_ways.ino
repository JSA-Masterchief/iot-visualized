// DRV8838 test: the motor ramps up forward, stops, then ramps up in reverse.
// Wiring: ENABLE -> D9 (PWM), PHASE -> D8, GND -> GND, VCC -> 5V, SLEEP -> 5V.
// The motor supply goes on VIN (0 to 11 V), not to the Uno.

const int PHASE_PIN = 8;
const int ENABLE_PIN = 9;

void setup() {
  pinMode(PHASE_PIN, OUTPUT);
  pinMode(ENABLE_PIN, OUTPUT);
}

void ramp(bool reverse) {
  digitalWrite(PHASE_PIN, reverse ? HIGH : LOW);
  for (int s = 0; s <= 255; s += 5) {
    analogWrite(ENABLE_PIN, s);
    delay(20);
  }
  analogWrite(ENABLE_PIN, 0);
  delay(1000);
}

void loop() {
  ramp(false);
  ramp(true);
}
