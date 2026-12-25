// CD40174B hex D flip-flop. Data D1..D6 on D2..D7, CLEAR on D8 (keep HIGH to run), CLOCK on D9.
// Outputs Q1..Q6 on A0..A5. Each clock pulse copies D into Q.
// Test: clear, then load the pattern 101101 (D1 = 1 ... D6 = 1).

const int D_PIN[6] = {2, 3, 4, 5, 6, 7};   // D1..D6
const int Q_PIN[6] = {A0, A1, A2, A3, A4, A5};
const int CLEAR_PIN = 8;
const int CLK_PIN = 9;

void clockPulse() {
  digitalWrite(CLK_PIN, LOW);
  delay(2);
  digitalWrite(CLK_PIN, HIGH);  // rising edge loads D into Q
  delay(2);
  digitalWrite(CLK_PIN, LOW);
}

void setup() {
  for (int i = 0; i < 6; i++) pinMode(D_PIN[i], OUTPUT);
  for (int i = 0; i < 6; i++) pinMode(Q_PIN[i], INPUT);
  pinMode(CLEAR_PIN, OUTPUT);
  pinMode(CLK_PIN, OUTPUT);
  Serial.begin(9600);
}

void loop() {
  // Clear: CLEAR LOW forces every Q to 0.
  digitalWrite(CLEAR_PIN, LOW);
  delay(2);
  digitalWrite(CLEAR_PIN, HIGH);

  int pattern[6] = {1, 0, 1, 1, 0, 1};
  for (int i = 0; i < 6; i++) digitalWrite(D_PIN[i], pattern[i]);
  clockPulse();

  Serial.print("Q1..Q6 = ");
  for (int i = 0; i < 6; i++) Serial.print(digitalRead(Q_PIN[i]));
  Serial.println("   (expect 101101)");
  delay(2000);
}
