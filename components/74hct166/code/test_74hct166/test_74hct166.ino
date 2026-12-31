// 74HCT166 8-bit shift register. SER on D2 (held LOW), CLK on D3, QH on D4, SH/LD on D5.
// Parallel inputs A, B, C, D on D6..D9 (E..H are tied LOW). The sketch loads the nibble 1010, then shifts 8 times.
const int SER_PIN = 2, CLK_PIN = 3, QH_PIN = 4, LD_PIN = 5;
const int PAR_PIN[4] = {6, 7, 8, 9};

void setup() {
  Serial.begin(9600);
  pinMode(SER_PIN, OUTPUT);
  digitalWrite(SER_PIN, LOW);
  pinMode(CLK_PIN, OUTPUT);
  digitalWrite(CLK_PIN, LOW);
  pinMode(QH_PIN, INPUT);
  pinMode(LD_PIN, OUTPUT);
  digitalWrite(LD_PIN, HIGH);
  for (int i = 0; i < 4; i++) pinMode(PAR_PIN[i], OUTPUT);
}

void loop() {
  int nibble = 0xA;                              // A = bit 0 = 0, B = 1, C = 0, D = 1
  for (int i = 0; i < 4; i++) digitalWrite(PAR_PIN[i], (nibble >> i) & 1);
  digitalWrite(LD_PIN, LOW);                     // parallel load
  delay(2);
  digitalWrite(LD_PIN, HIGH);                    // shift mode
  delay(2);
  Serial.print("QH, first to last: ");
  for (int i = 0; i < 8; i++) {
    Serial.print(digitalRead(QH_PIN));
    digitalWrite(CLK_PIN, HIGH);                 // rising edge shifts
    delay(2);
    digitalWrite(CLK_PIN, LOW);
    delay(2);
  }
  Serial.println();
  delay(2000);
}
