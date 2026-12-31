// DRV8835 test in IN/IN mode: ramp channel A forward, then channel B forward, one at a time.
// Wiring: VCC -> 5V, GND_1 -> GND, AIN1 -> D5 (PWM), AIN2 -> D6 (held low), MODE tied to GND.
// The motor runs from a separate supply on VIN, never from the Uno.

const int AIN1_PIN = 5;
const int AIN2_PIN = 6;

void ramp_forward() {
  for (int s = 0; s <= 255; s += 5) {
    analogWrite(AIN1_PIN, s);
    delay(40);
  }
  analogWrite(AIN1_PIN, 0);
  delay(1000);
}

void setup() {
  pinMode(AIN1_PIN, OUTPUT);
  pinMode(AIN2_PIN, OUTPUT);
  digitalWrite(AIN2_PIN, LOW);
  analogWrite(AIN1_PIN, 0);
}

void loop() {
  ramp_forward();
}
