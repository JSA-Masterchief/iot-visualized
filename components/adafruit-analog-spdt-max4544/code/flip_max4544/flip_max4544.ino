// Flip the MAX4544 analog switch once a second: SIG high connects COM to NO, SIG low connects COM to NC.
// Wiring: V+ -> 5V, GND -> GND, SIG -> D2. Signals on NO / NC / COM must stay between ground and V+.

const int PIN_SIG = 2;

void setup() {
  pinMode(PIN_SIG, OUTPUT);
}

void loop() {
  digitalWrite(PIN_SIG, HIGH);
  delay(1000);
  digitalWrite(PIN_SIG, LOW);
  delay(1000);
}
