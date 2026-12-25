// 74LS93 binary counter used as a 3-bit counter: clock on CKB, read QB (bit 0), QC (bit 1) and QD (bit 2).
// Wiring: CKB (pin 1) -> D2, QB (pin 9) -> D3, QC (pin 8) -> D4, QD (pin 11) -> D5.
// CKA (pin 14), R0(1) (pin 2) and R0(2) (pin 3) are tied to GND. QA (pin 12) is not used.
// Expected: the value (QB + 2*QC + 4*QD) counts 0 to 7, then wraps to 0.
// For a full 4-bit binary count (0 to 15) wire QA to CKB and clock CKA instead.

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
  for (int n = 0; n < 9; n++) {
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
