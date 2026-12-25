// CD74AC161 / CD74ACT161: 4-bit synchronous binary counter
// Clock on D2. Outputs QA..QD on D3..D6 (QA is the least significant bit). CLR on D7, active LOW.
// Parallel data A..D are tied LOW, LOAD, ENP and ENT are tied HIGH, so the counter counts on each rising clock edge.
const int CLK_PIN = 2;
const int Q_PIN[4] = {3, 4, 5, 6};
const int CLR_PIN = 7;

int readCount() {
  int v = 0;
  for (int k = 0; k < 4; k++) {
    if (digitalRead(Q_PIN[k]) == HIGH) {
      v |= (1 << k);
    }
  }
  return v;
}

void pulseClock() {
  digitalWrite(CLK_PIN, HIGH);
  delay(2);
  digitalWrite(CLK_PIN, LOW);
  delay(2);
}

void setup() {
  pinMode(CLK_PIN, OUTPUT);
  digitalWrite(CLK_PIN, LOW);
  pinMode(CLR_PIN, OUTPUT);
  digitalWrite(CLR_PIN, HIGH);
  for (int k = 0; k < 4; k++) {
    pinMode(Q_PIN[k], INPUT);
  }
  Serial.begin(9600);
}

void loop() {
  digitalWrite(CLR_PIN, LOW);     // asynchronous clear
  delay(2);
  digitalWrite(CLR_PIN, HIGH);
  delay(2);
  Serial.print("clear  count=");
  Serial.println(readCount());
  for (int i = 1; i <= 18; i++) {
    pulseClock();
    int c = readCount();
    Serial.print("pulse ");
    Serial.print(i);
    Serial.print("  count=");
    Serial.print(c);
    Serial.println(c == i % 16 ? "  ok" : "  MISMATCH");
  }
  Serial.println("---");
  delay(3000);
}
