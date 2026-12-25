// Switch a load on and off from pin D7: on for one second, off for one second.
// Wiring: base through the resistor listed in this part's wiring; emitter to GND.
// The load sits between its supply and the collector (not wired here).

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
