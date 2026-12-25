// High-side switch: the PNP's emitter goes to the supply, its collector to the load.
// Pin D7 LOW pulls the base low and turns it on; HIGH turns it off.
// Wiring is not listed: connect the base through a resistor (about 1 kOhm) to D7.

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
