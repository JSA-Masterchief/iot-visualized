// SN74LVC573A octal transparent latch. LE on D2 (HIGH = transparent). D1..D4 on D3..D6, Q1..Q4 read on D7..D10.
// OE tied LOW (outputs on). While LE is HIGH the outputs follow D; when LE goes LOW they hold the last value.
const int LE = 2;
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
  pinMode(LE, OUTPUT);
  for (int i = 0; i < 4; i++) { pinMode(D_PIN[i], OUTPUT); pinMode(Q_PIN[i], INPUT); }
  digitalWrite(LE, LOW);
  Serial.begin(9600);
}

void loop() {
  int tests[4] = {0, 5, 10, 15};
  for (int t = 0; t < 4; t++) {
    int v = tests[t];
    digitalWrite(LE, HIGH);            // transparent: Q follows D
    writeBits(v);
    delay(5);
    int followed = readBits();
    digitalWrite(LE, LOW);             // latched: Q holds v
    writeBits(~v & 15);                // change D while latched
    delay(5);
    int held = readBits();
    Serial.print("D="); Serial.print(v);
    Serial.print(" transparent Q="); Serial.print(followed);
    Serial.print(" latched Q="); Serial.println(held);
  }
  delay(2000);
}
