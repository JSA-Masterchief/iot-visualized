// 74LS90 used as a divide-by-5 (bi-quinary) counter: clock on CKB, read QB, QC and QD.
// Wiring: CKB (pin 1) -> D2, QB (pin 9) -> D3, QC (pin 8) -> D4, QD (pin 11) -> D5.
// CKA (pin 14), R0(1), R0(2), R9(1) and R9(2) are tied to GND (no reset, no preset). QA (pin 12) is not used.
// Expected: the value (QB + 2*QC + 4*QD) counts 0, 1, 2, 3, 4 and then back to 0.
// For the full BCD count (0 to 9) wire QA to CKB and clock CKA instead.

const int CLK = 2;

void setup() {
  Serial.begin(9600);
  pinMode(CLK, OUTPUT);
  pinMode(3, INPUT);
  pinMode(4, INPUT);
  pinMode(5, INPUT);
  digitalWrite(CLK, LOW);
}

void loop() {
  for (int n = 0; n < 6; n++) {
    int value = digitalRead(3) + 2 * digitalRead(4) + 4 * digitalRead(5);
    Serial.print("count "); Serial.println(value);
    digitalWrite(CLK, HIGH);
    delay(5);
    digitalWrite(CLK, LOW);
    delay(5);
  }
  Serial.println();
  delay(2000);
}
