// CD4076B 4-bit D register. Output disables M and N tied LOW (outputs on), G1 and G2 tied LOW (data enabled),
// RESET tied LOW. DATA 1..4 on D2..D5, CLOCK on D6, Q1..Q4 read on A0..A3.
// Data changes while CLOCK is LOW do not reach Q. A rising edge loads it.

const int D_PIN[4] = {2, 3, 4, 5};
const int CLK_PIN = 6;
const int Q_PIN[4] = {A0, A1, A2, A3};

void showQ(const char* tag) {
  Serial.print(tag);
  Serial.print("  Q4 Q3 Q2 Q1 = ");
  for (int i = 3; i >= 0; i--) Serial.print(digitalRead(Q_PIN[i]));
  Serial.println();
}

void setup() {
  for (int i = 0; i < 4; i++) {
    pinMode(D_PIN[i], OUTPUT);
    pinMode(Q_PIN[i], INPUT);
  }
  pinMode(CLK_PIN, OUTPUT);
  digitalWrite(CLK_PIN, LOW);
  Serial.begin(9600);
}

void loop() {
  int patterns[4] = {10, 5, 15, 0};   // 1010, 0101, 1111, 0000 (DATA 1 is bit 0)
  for (int k = 0; k < 4; k++) {
    int p = patterns[k];
    for (int i = 0; i < 4; i++) digitalWrite(D_PIN[i], (p >> i) & 1);
    delay(5);
    showQ("data set, clock LOW  ");   // Q should still show the previous value
    digitalWrite(CLK_PIN, HIGH);      // rising edge loads
    delay(5);
    digitalWrite(CLK_PIN, LOW);
    delay(5);
    showQ("after rising edge     ");
    delay(1000);
  }
  delay(2000);
}
