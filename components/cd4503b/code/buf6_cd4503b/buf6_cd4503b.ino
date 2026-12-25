// CD4503B hex 3-state buffer. Data D1..D6 on D2..D7. Outputs Q1..Q6 on A0..A5.
// DIS A (pin 1) on D10 and DIS B (pin 15) on D11 are held LOW so every output is driven.
// Test: send 101101 on the inputs and read it back on the outputs.

const int D_PIN[6] = {2, 3, 4, 5, 6, 7};            // D1..D6
const int Q_PIN[6] = {A0, A1, A2, A3, A4, A5};      // Q1..Q6
const int DISA_PIN = 10;
const int DISB_PIN = 11;

void setup() {
  for (int i = 0; i < 6; i++) pinMode(D_PIN[i], OUTPUT);
  for (int i = 0; i < 6; i++) pinMode(Q_PIN[i], INPUT);
  pinMode(DISA_PIN, OUTPUT);
  pinMode(DISB_PIN, OUTPUT);
  digitalWrite(DISA_PIN, LOW);   // enable buffers 1-4
  digitalWrite(DISB_PIN, LOW);   // enable buffers 5-6
  Serial.begin(9600);
}

void loop() {
  int pattern[6] = {1, 0, 1, 1, 0, 1};
  for (int i = 0; i < 6; i++) digitalWrite(D_PIN[i], pattern[i]);
  delay(5);
  Serial.print("Q1..Q6 = ");
  for (int i = 0; i < 6; i++) Serial.print(digitalRead(Q_PIN[i]));
  Serial.println("   (expect 101101)");
  delay(2000);
}
