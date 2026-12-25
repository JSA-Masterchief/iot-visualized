// Switch the relay on for 2 seconds, then off for 2 seconds. The wiki's example does the same.
// Wiring: relay VCC -> 5V, GND -> GND, D -> D7. The contact pair is COM and NO (or NC).
const int RELAY_PIN = 7;

void setup() {
  pinMode(RELAY_PIN, OUTPUT);
}

void loop() {
  digitalWrite(RELAY_PIN, HIGH);
  delay(2000);
  digitalWrite(RELAY_PIN, LOW);
  delay(2000);
}
