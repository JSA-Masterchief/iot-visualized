// High-side switch: emitter to the supply, collector to the load.
// Pin D7 LOW pulls the base low through the resistor and turns it on; HIGH turns it off.

const int CTRL = 7;

void setup() {
  pinMode(CTRL, OUTPUT);
  digitalWrite(CTRL, HIGH);
}

void loop() {
  digitalWrite(CTRL, LOW);
  delay(1000);
  digitalWrite(CTRL, HIGH);
  delay(1000);
}
