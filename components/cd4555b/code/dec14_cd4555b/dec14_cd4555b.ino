// CD4555B dual 1-of-4 decoder, half 1 used. E-bar on D4 (LOW enables), A on D2, B on D3.
// Outputs Q0..Q3 read on A0..A3. The selected output goes HIGH.
// Half 2: E-bar tied HIGH (disabled), A and B tied LOW, outputs open.

const int A_PIN = 2;
const int B_PIN = 3;
const int EBAR_PIN = 4;
const int Q_PIN[4] = {A0, A1, A2, A3};

void setup() {
  pinMode(A_PIN, OUTPUT);
  pinMode(B_PIN, OUTPUT);
  pinMode(EBAR_PIN, OUTPUT);
  for (int i = 0; i < 4; i++) pinMode(Q_PIN[i], INPUT);
  Serial.begin(9600);
}

void report(const char* tag) {
  Serial.print(tag);
  Serial.print("  Q3 Q2 Q1 Q0 = ");
  for (int i = 3; i >= 0; i--) Serial.print(digitalRead(Q_PIN[i]));
  Serial.println();
}

void loop() {
  digitalWrite(EBAR_PIN, LOW);     // enabled
  for (int addr = 0; addr < 4; addr++) {
    digitalWrite(A_PIN, addr & 1);
    digitalWrite(B_PIN, (addr >> 1) & 1);
    delay(5);
    Serial.print("address ");
    Serial.print(addr);
    Serial.print(": ");
    report("enabled");
  }
  digitalWrite(EBAR_PIN, HIGH);    // disabled: all outputs LOW
  delay(5);
  report("disabled (E-bar HIGH)");
  delay(2000);
}
