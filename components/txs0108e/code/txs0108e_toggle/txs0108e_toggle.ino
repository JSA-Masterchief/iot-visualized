// TXS0108E: 5 V to 3.3 V on one channel
// Toggle pin D2 once a second. With the Uno (5 V) on the B side and a 3.3 V supply on the A side,
// a meter or a 3.3 V board on A1 sees a 3.3 V square wave.
// Wiring: D2 -> B1, A supply (VCCA) -> 3V3, B supply (VCCB) -> 5V, OE -> VCCA (3V3), GND -> GND.

void setup() {
  pinMode(2, OUTPUT);
}

void loop() {
  digitalWrite(2, HIGH);
  delay(500);
  digitalWrite(2, LOW);
  delay(500);
}
