// High-side switch: source to the supply, drain to the load.
// Pin D7 LOW pulls the gate low and turns the P-channel on; HIGH turns it off.
// Wiring: gate through a 220 Ohm resistor to D7. A 5 V gate drive is not enough for full on: check the datasheet's RDS(on) table.

const int GATE_PIN = 7;

void setup() {
  pinMode(GATE_PIN, OUTPUT);
  digitalWrite(GATE_PIN, HIGH);
}

void loop() {
  digitalWrite(GATE_PIN, LOW);
  delay(1000);
  digitalWrite(GATE_PIN, HIGH);
  delay(1000);
}
