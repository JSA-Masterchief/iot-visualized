// Gate drive for a P-channel high-side switch: the source sits on the supply (not on GND).
// Pin D7 LOW pulls the gate toward ground, HIGH lets it rise to the supply and turn the MOSFET off.
// Put a 10 kOhm resistor from the gate to the source so the gate is not left floating.
// With a 5 V supply, LOW gives only -5 V gate-source: not enough for the datasheet's -10 V rating.

const int CTRL = 7;

void setup() {
  pinMode(CTRL, OUTPUT);
}

void loop() {
  digitalWrite(CTRL, LOW);
  delay(1000);
  digitalWrite(CTRL, HIGH);
  delay(1000);
}
