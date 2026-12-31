// Switch the Grove SPDT relay (30 A) on D4. The wiki: connect the relay to digital port D4.
// At rest COM connects to NC; when the coil is energised COM connects to NO (wiki).
// Wiring: VCC -> 5V, GND -> GND, SIG -> D4. Mains on the screw terminals needs a qualified electrician.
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
