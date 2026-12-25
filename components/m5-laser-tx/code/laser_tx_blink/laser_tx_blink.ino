// Switch the laser on and off
// Turns the laser transmitter on and off once a second.
// Safety: do not point the beam at people or at anyone's eyes, and never look into it.
// Wiring: DIN -> D3
const int DIN_PIN = 3;

void setup() {
  pinMode(DIN_PIN, OUTPUT);
}

void loop() {
  digitalWrite(DIN_PIN, HIGH);
  delay(1000);
  digitalWrite(DIN_PIN, LOW);
  delay(1000);
}
