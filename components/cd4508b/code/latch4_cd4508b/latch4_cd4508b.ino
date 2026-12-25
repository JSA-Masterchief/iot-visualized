// CD4508B dual 4-bit latch, section A used. STROBE A on D2, RESET A and OUTPUT DISABLE A tied LOW.
// D0A..D3A on D3..D6 (bit 0 to bit 3). Q0A..Q3A read on A0..A3. Section B inputs tied LOW.
// STROBE HIGH: outputs follow the data. STROBE LOW: outputs hold the last value.

const int STROBE_PIN = 2;
const int D_PIN[4] = {3, 4, 5, 6};
const int Q_PIN[4] = {A0, A1, A2, A3};

void showQ(const char* tag) {
  Serial.print(tag);
  Serial.print("  Q3 Q2 Q1 Q0 = ");
  for (int i = 3; i >= 0; i--) Serial.print(digitalRead(Q_PIN[i]));
  Serial.println();
}

void setData(int v) {
  for (int i = 0; i < 4; i++) digitalWrite(D_PIN[i], (v >> i) & 1);
}

void setup() {
  pinMode(STROBE_PIN, OUTPUT);
  for (int i = 0; i < 4; i++) {
    pinMode(D_PIN[i], OUTPUT);
    pinMode(Q_PIN[i], INPUT);
  }
  Serial.begin(9600);
}

void loop() {
  digitalWrite(STROBE_PIN, HIGH);   // transparent
  setData(10);                      // 1010
  delay(5);
  showQ("strobe HIGH, D=1010 ");

  digitalWrite(STROBE_PIN, LOW);    // latch
  setData(5);                       // 0101
  delay(5);
  showQ("strobe LOW,  D=0101 ");    // should still show 1010

  digitalWrite(STROBE_PIN, HIGH);
  delay(5);
  showQ("strobe HIGH, D=0101 ");    // now 0101
  delay(2000);
}
