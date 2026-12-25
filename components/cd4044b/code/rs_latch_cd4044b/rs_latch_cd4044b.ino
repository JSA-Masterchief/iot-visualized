// CD4044B quad R/S latch, active LOW inputs. ENABLE tied HIGH (outputs driven).
// S1 on D2, R1 on D3, S2 on D4, R2 on D5, S3 on D6, R3 on D7, S4 on D8, R4 on D9.
// Q1..Q4 read on A0..A3. Hold = both inputs HIGH.

const int S_PIN[4] = {2, 4, 6, 8};
const int R_PIN[4] = {3, 5, 7, 9};
const int Q_PIN[4] = {A0, A1, A2, A3};

void setLatch(int i, int s, int r) {
  digitalWrite(S_PIN[i], s);
  digitalWrite(R_PIN[i], r);
}

void showQ(const char* tag) {
  Serial.print(tag);
  Serial.print("  Q1..Q4 = ");
  for (int i = 0; i < 4; i++) Serial.print(digitalRead(Q_PIN[i]));
  Serial.println();
}

void setup() {
  for (int i = 0; i < 4; i++) {
    pinMode(S_PIN[i], OUTPUT);
    pinMode(R_PIN[i], OUTPUT);
    pinMode(Q_PIN[i], INPUT);
  }
  Serial.begin(9600);
}

void loop() {
  for (int i = 0; i < 4; i++) setLatch(i, 1, 0);   // reset all: Q = 0000
  delay(5);
  showQ("reset all");

  setLatch(0, 0, 1);                                // set latch 1 (S low)
  setLatch(2, 0, 1);                                // set latch 3
  for (int i = 1; i < 4; i += 2) setLatch(i, 1, 1); // hold latches 2 and 4
  delay(5);
  showQ("set 1 and 3, hold rest");

  for (int i = 0; i < 4; i++) setLatch(i, 1, 1);   // hold all
  delay(2000);
}
