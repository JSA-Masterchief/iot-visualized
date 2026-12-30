// SN74LVC574A octal D flip-flop. CLK on D2 (rising edge captures D). D1..D4 on D3..D6, Q1..Q4 read on D7..D10.
// OE tied LOW (outputs on).
const int CLK = 2;
const int D_PIN[4] = {3, 4, 5, 6};
const int Q_PIN[4] = {7, 8, 9, 10};

void writeBits(int v) {
  for (int i = 0; i < 4; i++) digitalWrite(D_PIN[i], (v >> i) & 1);
}

int readBits() {
  int v = 0;
  for (int i = 0; i < 4; i++) v |= digitalRead(Q_PIN[i]) << i;
  return v;
}

void setup() {
  pinMode(CLK, OUTPUT);
  for (int i = 0; i < 4; i++) { pinMode(D_PIN[i], OUTPUT); pinMode(Q_PIN[i], INPUT); }
  digitalWrite(CLK, LOW);
  Serial.begin(9600);
}

void loop() {
  int values[4] = {3, 9, 12, 6};
  for (int t = 0; t < 4; t++) {
    writeBits(values[t]);
    digitalWrite(CLK, HIGH);           // rising edge stores D
    delay(2);
    digitalWrite(CLK, LOW);
    delay(2);
    Serial.print("stored "); Serial.print(values[t]);
    Serial.print(" read "); Serial.println(readBits());
  }
  delay(2000);
}
