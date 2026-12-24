// 74HC688: P and Q set to the same value give the P = Q output on pin 19; read it on A0.
// Wiring: OE (1) -> GND, P0..P7 (2, 4, 6, 8, 11, 13, 15, 17) and Q0..Q7 (3, 5, 7, 9, 12, 14, 16, 18) are tied to the same
// levels (a jumper per bit pair). Here P and Q are both 0x0F: P0..P3 and Q0..Q3 -> 5V, P4..P7 and Q4..Q7 -> GND.
//         PEQ (19) -> A0 (read), VCC (20) -> 5V, GND (10) -> GND.
// The sketch prints the raw level; check the datasheet for whether LOW or HIGH means equal.

void setup() {
  Serial.begin(9600);
}

void loop() {
  int level = analogRead(A0) > 512 ? 1 : 0;
  Serial.print("P=Q output: ");
  Serial.println(level);
  delay(500);
}
