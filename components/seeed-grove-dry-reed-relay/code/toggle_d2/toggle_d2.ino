// Toggle the Grove dry-reed relay on D2 every 2 s. The wiki: HIGH closes the relay, LOW opens it.
// Wiring: VCC -> 5V, GND -> GND, SIG -> D2 (NC not used). Use it for resistive loads only.

const int RELAY_PIN = 2;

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
