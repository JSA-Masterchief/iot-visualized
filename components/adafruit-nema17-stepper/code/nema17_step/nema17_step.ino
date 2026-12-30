// Turn the NEMA 17 one revolution each way through an A4988 or DRV8825 driver board.
// Wiring: D3 -> STEP, D2 -> DIR, driver 1A/1B -> red/yellow, 2A/2B -> green/gray, 12 V -> VMOT (+100 uF), logic 5 V, shared GND.

const int STEP = 3, DIR = 2;

void spin(bool fwd, int steps) {
  digitalWrite(DIR, fwd);
  for (int i = 0; i < steps; i++) {
    digitalWrite(STEP, HIGH); delayMicroseconds(1000);
    digitalWrite(STEP, LOW);  delayMicroseconds(1000);
  }
}

void setup() {
  pinMode(STEP, OUTPUT);
  pinMode(DIR, OUTPUT);
}

void loop() {
  spin(true, 200);     // 200 full steps = one turn
  delay(500);
  spin(false, 200);
  delay(500);
}
