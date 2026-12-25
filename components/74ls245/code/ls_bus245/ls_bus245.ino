// 74LS245 octal bus transceiver: DIR high sends the A side to the B side.
// Wiring: DIR -> 5V (high: A to B), OE -> GND (low: outputs on), A1 -> D2, B1 -> D3, VCC -> 5V, GND -> GND.
// The other A and B lines are left open (A lines are bidirectional, so the check does not allow a tie).

void setup() {
  Serial.begin(9600);
  pinMode(2, OUTPUT);
  pinMode(3, INPUT);
}

void loop() {
  for (int a = 0; a <= 1; a++) {
    digitalWrite(2, a);
    delay(5);
    Serial.print("A1 = "); Serial.print(a);
    Serial.print("  ->  B1 = "); Serial.println(digitalRead(3));
  }
  delay(1000);
}
