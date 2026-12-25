// CD40175B quad D flip-flop. Data D1..D4 on D2, D3, D4, D5. CLEAR on D6 (keep HIGH to run). CLOCK on D7.
// True outputs Q1..Q4 on A0..A3.
// Test: clear, then load 1011 (D1 = 1, D2 = 0, D3 = 1, D4 = 1) and clock once.

const int D_PIN[4] = {2, 3, 4, 5};   // D1..D4 (pins 4, 5, 12, 13 on the chip)
const int Q_PIN[4] = {A0, A1, A2, A3};
const int CLEAR_PIN = 6;
const int CLK_PIN = 7;

void setup() {
  for (int i = 0; i < 4; i++) pinMode(D_PIN[i], OUTPUT);
  for (int i = 0; i < 4; i++) pinMode(Q_PIN[i], INPUT);
  pinMode(CLEAR_PIN, OUTPUT);
  pinMode(CLK_PIN, OUTPUT);
  digitalWrite(CLK_PIN, LOW);
  Serial.begin(9600);
}

void loop() {
  digitalWrite(CLEAR_PIN, LOW);   // clear
  delay(2);
  digitalWrite(CLEAR_PIN, HIGH);

  int pattern[4] = {1, 0, 1, 1};
  for (int i = 0; i < 4; i++) digitalWrite(D_PIN[i], pattern[i]);
  digitalWrite(CLK_PIN, HIGH);    // rising edge
  delay(2);
  digitalWrite(CLK_PIN, LOW);

  Serial.print("Q1..Q4 = ");
  for (int i = 0; i < 4; i++) Serial.print(digitalRead(Q_PIN[i]));
  Serial.println("   (expect 1011)");
  delay(2000);
}
