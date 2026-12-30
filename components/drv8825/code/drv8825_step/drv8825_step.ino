// DRV8825 on the Uno: STEP on D3, DIR on D2. The motor supply (8.2 V to 45 V) is separate from the Uno.
// nRESET and nSLEEP are tied high, nENBL low, MODE0-MODE2 low (full step).
const int STEP_PIN = 3;
const int DIR_PIN = 2;

void setup() {
  pinMode(STEP_PIN, OUTPUT);
  pinMode(DIR_PIN, OUTPUT);
}

void stepMotor(int steps, bool dir, int us) {
  digitalWrite(DIR_PIN, dir);
  for (int i = 0; i < steps; i++) {
    digitalWrite(STEP_PIN, HIGH);
    delayMicroseconds(us);
    digitalWrite(STEP_PIN, LOW);
    delayMicroseconds(us);
  }
}

void loop() {
  stepMotor(200, HIGH, 1000);
  delay(500);
  stepMotor(200, LOW, 1000);
  delay(500);
}
