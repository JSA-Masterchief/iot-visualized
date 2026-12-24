// High-side switch with a PNP: LOW on pin 7 turns the load on.
// Wiring: emitter -> 5V; collector -> load -> GND; base -> 1 kOhm -> D7

void setup() {
  pinMode(7, OUTPUT);
}

void loop() {
  digitalWrite(7, LOW);  delay(1000);    // on
  digitalWrite(7, HIGH); delay(1000);    // off
}
