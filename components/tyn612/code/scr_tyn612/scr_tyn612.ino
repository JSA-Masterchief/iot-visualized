// Trigger an SCR gate from pin D7: a short pulse once a second.
// NOTHING is connected to the anode or cathode in this sketch. Mains voltage must never reach the Uno.
// Gate: through a series resistor (100 Ohm) from D7 to the gate; cathode to GND (see the part's gotchas).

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
