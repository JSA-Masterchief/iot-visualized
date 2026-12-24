// A relay coil switched by a transistor; the 1N5408 is the flyback diode across the coil.
// Wiring: diode cathode to the supply (+), anode to the relay's switching end. The coil's other end goes to the transistor.

const int RELAY_PIN = 7;

void setup() {
  pinMode(RELAY_PIN, OUTPUT);
}

void loop() {
  digitalWrite(RELAY_PIN, HIGH); delay(1000);
  digitalWrite(RELAY_PIN, LOW);  delay(1000);
}
