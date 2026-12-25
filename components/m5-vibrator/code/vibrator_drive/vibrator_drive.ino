// Unit Vibrator: on and off
// Drives the unit's input pin: one second on, one second off.
// Wiring: DIN -> D5
const int SIG = 5;

void setup() {
  pinMode(SIG, OUTPUT);
}

void loop() {
  digitalWrite(SIG, HIGH);
  delay(1000);
  digitalWrite(SIG, LOW);
  delay(1000);
}
