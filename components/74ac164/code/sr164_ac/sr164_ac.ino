// CD74AC164 / CD74ACT164: 8-bit serial-in parallel-out shift register
// Serial data on D2 (gated input A; input B is tied HIGH). Clock on D3. Clear, active LOW, on D4.
// Outputs QA..QH on D5..D12. A byte shifted in MSB first appears on QH..QA with bit 0 on QA.
const int SER_PIN = 2;
const int CLK_PIN = 3;
const int CLR_PIN = 4;
const int Q_PIN[8] = {5, 6, 7, 8, 9, 10, 11, 12};

void pulseClock() {
  digitalWrite(CLK_PIN, HIGH);
  delay(2);
  digitalWrite(CLK_PIN, LOW);
  delay(2);
}

void setup() {
  pinMode(SER_PIN, OUTPUT);
  pinMode(CLK_PIN, OUTPUT);
  digitalWrite(CLK_PIN, LOW);
  pinMode(CLR_PIN, OUTPUT);
  digitalWrite(CLR_PIN, HIGH);
  for (int k = 0; k < 8; k++) {
    pinMode(Q_PIN[k], INPUT);
  }
  Serial.begin(9600);
}

void loop() {
  digitalWrite(CLR_PIN, LOW);
  delay(2);
  digitalWrite(CLR_PIN, HIGH);
  delay(2);
  int value = 0xA5;
  for (int i = 7; i >= 0; i--) {
    digitalWrite(SER_PIN, (value >> i) & 1);
    pulseClock();
  }
  int got = 0;
  for (int k = 0; k < 8; k++) {
    if (digitalRead(Q_PIN[k]) == HIGH) {
      got |= (1 << k);
    }
  }
  Serial.print("sent 0x");
  Serial.print(value, HEX);
  Serial.print("  read 0x");
  Serial.print(got, HEX);
  Serial.println(got == value ? "  ok" : "  MISMATCH");
  Serial.println("---");
  delay(3000);
}
