// Flip the Grove 2-coil latching relay on D2 with one pulse per second.
// The wiki: a rising edge on SIG switches it to reset (COM to NC), and a falling edge switches it back to set (COM to NO).
// The relay holds its state with no power, so the coil only needs these short edges.
// Wiring: VCC -> 5V, GND -> GND, SIG -> D2 (NC not used).

const int SIG_PIN = 2;

void setup() {
  pinMode(SIG_PIN, OUTPUT);
  digitalWrite(SIG_PIN, LOW);
}

void loop() {
  digitalWrite(SIG_PIN, HIGH);   // rising edge
  delay(1000);
  digitalWrite(SIG_PIN, LOW);    // falling edge
  delay(1000);
}
