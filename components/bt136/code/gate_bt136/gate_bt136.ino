// Gate pulse for a triac on pin D7: a 10 ms pulse once a second.
// NOTHING is connected to the mains terminals in this sketch. Mains voltage must never reach the Uno.
// Gate: through a series resistor from D7 to the gate; MT1 is the reference terminal (see the part's gotchas).

const int GATE = 7;

void setup() {
  pinMode(GATE, OUTPUT);
  digitalWrite(GATE, LOW);
}

void loop() {
  digitalWrite(GATE, HIGH);
  delay(10);
  digitalWrite(GATE, LOW);
  delay(990);
}
