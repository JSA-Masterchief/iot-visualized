// 74HCT245: DIR HIGH (A to B), OE LOW (enabled). Bit 1 of bus A is driven from D2 and bit 1 of bus B
// is read on D3 (B1 follows A1).
// Wiring: DIR (1) -> 5V, A1 (2) <- D2, B1 (18) -> D3, OE (19) -> GND, VCC (20) -> 5V, GND (10) -> GND.
// The other bus pins are left open.

void setup() {
  pinMode(2, OUTPUT);
  pinMode(3, INPUT);
  Serial.begin(9600);
}

void loop() {
  for (int level = 0; level <= 1; level++) {
    digitalWrite(2, level);
    delay(10);
    Serial.print("A1 = ");
    Serial.print(level);
    Serial.print("  B1 = ");
    Serial.println(digitalRead(3));
    delay(1000);
  }
}
