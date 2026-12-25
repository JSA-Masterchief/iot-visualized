// Switch the Grove electromagnet on D2 on for 2 s and off for 2 s. The wiki: HIGH turns it on.
// Wiring: VCC -> 5V, GND -> GND, SIG -> D2 (NC not used).

const int MAGNET_PIN = 2;

void setup() {
  pinMode(MAGNET_PIN, OUTPUT);
  digitalWrite(MAGNET_PIN, LOW);
}

void loop() {
  digitalWrite(MAGNET_PIN, HIGH);
  delay(2000);
  digitalWrite(MAGNET_PIN, LOW);
  delay(2000);
}
