// 2N2907A TO-18 wiring: emitter -> 5 V, base -> D9 through 1 kOhm, load on the collector.
// A LOW on D9 turns the load on. Turns it on 2 s, off 2 s.

const int BASE_PIN = 9;

void setup() {
  pinMode(BASE_PIN, OUTPUT);
  digitalWrite(BASE_PIN, HIGH);
}

void loop() {
  digitalWrite(BASE_PIN, LOW);
  delay(2000);
  digitalWrite(BASE_PIN, HIGH);
  delay(2000);
}
