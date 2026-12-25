// Blink an external LED on D0 once a second.
// Wiring: D0 -> 220 ohm resistor -> LED anode (long leg); LED cathode -> GND.

void setup() {
  pinMode(D0, OUTPUT);
}

void loop() {
  digitalWrite(D0, HIGH);
  delay(1000);
  digitalWrite(D0, LOW);
  delay(1000);
}
