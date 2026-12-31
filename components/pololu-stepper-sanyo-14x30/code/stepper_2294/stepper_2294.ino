// One revolution each way (200 full steps) through an A4988 / DRV8825 / DRV8834 style STEP/DIR driver board.
// Wiring: D3 -> STEP, D2 -> DIR, red/yellow -> 1A/1B, orange/blue -> 2A/2B. Set the driver's current limit first.

const int STEP = 3, DIR = 2;

void spin(bool fwd, int steps) {
  digitalWrite(DIR, fwd);
  for (int i = 0; i < steps; i++) {
    digitalWrite(STEP, HIGH); delayMicroseconds(1500);
    digitalWrite(STEP, LOW);  delayMicroseconds(1500);
  }
}

void setup() {
  pinMode(STEP, OUTPUT);
  pinMode(DIR, OUTPUT);
}

void loop() {
  spin(true, 200);
  delay(500);
  spin(false, 200);
  delay(500);
}
