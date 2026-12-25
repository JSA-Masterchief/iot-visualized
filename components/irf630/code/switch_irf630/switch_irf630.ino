// Switch a load on and off from pin D7 through a MOSFET. Use the gate, not the drain, for the Uno.
// Only use this sketch with a part that has been checked for 5 V gate drive (see the gotchas).
// Gate: through a 220 Ohm resistor from D7; source to GND; load between the drain and its supply.

const int CTRL = 7;

void setup() {
  pinMode(CTRL, OUTPUT);
}

void loop() {
  digitalWrite(CTRL, HIGH);
  delay(1000);
  digitalWrite(CTRL, LOW);
  delay(1000);
}
