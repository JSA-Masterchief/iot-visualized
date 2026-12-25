// @TITLE@
// Drive the terminal side of bus line B1 by toggling D2 (wired to D1). TE high = talk: D pins drive the B pins.
// Wiring: TE -> 5V (talk), PE -> GND (passive pull-up mode), D1 -> D2, VCC -> 5V, GND -> GND.
// The B pins are the IEEE-488 bus. Without a bus and its termination, B1 only shows the level you drive.

const int TERM_D1 = 2;

void setup() {
  pinMode(TERM_D1, OUTPUT);
  digitalWrite(TERM_D1, LOW);
}

void loop() {
  digitalWrite(TERM_D1, HIGH);       // B1 follows D1 while TE is high
  delay(1000);
  digitalWrite(TERM_D1, LOW);
  delay(1000);
}
