// 74LS161A 4-bit synchronous binary counter: pulse CLK from D2 and read QA..QD on D3..D6 (QA = bit 0).
// Wiring: CLK (pin 2) -> D2, QA (pin 14) -> D3, QB (pin 13) -> D4, QC (pin 12) -> D5, QD (pin 11) -> D6.
// CLR (pin 1), LOAD (pin 9), ENP (pin 7) and ENT (pin 10) are tied to 5V (no clear, no load, count enabled).
// A to D (pins 3 to 6) are tied to GND (they are only used when LOAD is low).

void setup() {
  Serial.begin(9600);
  pinMode(2, OUTPUT);
  for (int p = 3; p <= 6; p++) pinMode(p, INPUT);
  digitalWrite(2, LOW);
  delay(10);
}

int readCount() {
  int c = 0;
  for (int i = 0; i < 4; i++) c |= digitalRead(3 + i) << i;
  return c;
}

void loop() {
  for (int n = 0; n < 16; n++) {
    Serial.print("count "); Serial.println(readCount());
    digitalWrite(2, HIGH);     // rising edge counts
    delay(5);
    digitalWrite(2, LOW);
    delay(5);
  }
  Serial.println("wrapped back to 0");
  Serial.println();
  delay(2000);
}
