// Toggle the Grove relay on D4: 2 s on, 2 s off. The wiki's demo: HIGH on D4 closes the relay.
// Wiring: VCC -> 5V, GND -> GND, SIG -> D4 (NC not used).
// Do not switch mains loads with this sketch until the wiring is enclosed and checked.

const int RELAY_PIN = 4;

void setup() {
  pinMode(RELAY_PIN, OUTPUT);
  digitalWrite(RELAY_PIN, LOW);
}

void loop() {
  digitalWrite(RELAY_PIN, HIGH);
  delay(2000);
  digitalWrite(RELAY_PIN, LOW);
  delay(2000);
}
