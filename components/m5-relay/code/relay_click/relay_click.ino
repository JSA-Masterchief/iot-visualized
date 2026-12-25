// Unit Relay: click test
// Drives the unit's input pin: one second on, one second off.
// Wiring: DIN -> D4
const int SIG = 4;

void setup() {
  pinMode(SIG, OUTPUT);
}

void loop() {
  digitalWrite(SIG, HIGH);
  delay(1000);
  digitalWrite(SIG, LOW);
  delay(1000);
}
