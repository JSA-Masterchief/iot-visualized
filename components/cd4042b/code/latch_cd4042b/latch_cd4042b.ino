// CD4042B quad clocked D latch. POLARITY tied LOW: a latch is transparent while CLOCK is LOW.
// D1..D4 on D2, D3, D4, D5. CLOCK on D6. Q1..Q4 read on D7..D10.
// Set D = 1011 while CLOCK is LOW (Q follows), raise CLOCK (Q holds), change D, Q must not change.

const int D_PIN[4] = {2, 3, 4, 5};
const int CLK_PIN = 6;
const int Q_PIN[4] = {7, 8, 9, 10};

void showQ(const char* tag) {
  Serial.print(tag);
  Serial.print("  Q1..Q4 = ");
  for (int i = 0; i < 4; i++) Serial.print(digitalRead(Q_PIN[i]));
  Serial.println();
}

void setup() {
  for (int i = 0; i < 4; i++) {
    pinMode(D_PIN[i], OUTPUT);
    pinMode(Q_PIN[i], INPUT);
  }
  pinMode(CLK_PIN, OUTPUT);
  Serial.begin(9600);
}

void loop() {
  int d[4] = {1, 0, 1, 1};     // D1, D2, D3, D4
  digitalWrite(CLK_PIN, LOW);  // transparent phase
  for (int i = 0; i < 4; i++) digitalWrite(D_PIN[i], d[i]);
  delay(5);
  showQ("clock LOW, D=1011");

  digitalWrite(CLK_PIN, HIGH); // latch
  delay(5);
  for (int i = 0; i < 4; i++) digitalWrite(D_PIN[i], 0);
  delay(5);
  showQ("clock HIGH, D=0000 (should hold)");
  delay(2000);
}
