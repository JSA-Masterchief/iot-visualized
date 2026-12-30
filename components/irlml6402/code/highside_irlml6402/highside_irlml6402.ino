// High-side switch: source to the supply, drain to the load.
// Pin D7 LOW pulls the gate low and turns the P-channel on; HIGH turns it off.
// Wiring: gate through a 100 Ohm resistor to D7. With a 5 V supply and a 5 V Uno, this part
// switches fully on only if the gate is pulled below the source by enough; check the datasheet's RDS(on) table.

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
