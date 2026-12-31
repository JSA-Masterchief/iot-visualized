// A4990 test: drive motor A (OUT1/OUT2) forward with PWM on IN1 while IN2 (an inverted input) is held low.
// Wiring: GND -> GND, INH -> 5V (enables the chip), IN1 -> D9 (PWM), IN2 -> D8. Motor supply 6 V to 32 V goes on VIN.

const int IN1_PIN = 9;
const int IN2_PIN = 8;

void setup() {
  pinMode(IN1_PIN, OUTPUT);
  pinMode(IN2_PIN, OUTPUT);
  digitalWrite(IN2_PIN, LOW);
}

void loop() {
  for (int s = 0; s <= 255; s += 5) {
    analogWrite(IN1_PIN, s);
    delay(40);
  }
  analogWrite(IN1_PIN, 0);
  delay(1000);
}
