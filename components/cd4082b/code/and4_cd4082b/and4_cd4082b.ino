// CD4082B dual 4-input AND. Gate 1 chip pins 2, 3, 4, 5 are inputs D, C, B, A (wired to D2, D3, D4, D5).
// Gate 2: inputs E, F, G, H on D6 to D9, output K (pin 13) on A1. Output J (pin 1) on A0.
// Test: all HIGH -> both outputs HIGH. Then input A (D5) LOW -> J LOW, K still HIGH.

const int G1_IN[4] = {2, 3, 4, 5};  // chip pins 2, 3, 4, 5 = D, C, B, A
const int G2_IN[4] = {6, 7, 8, 9};  // E, F, G, H
const int J_PIN = A0;
const int K_PIN = A1;

void setGroup(const int pins[], int level) {
  for (int i = 0; i < 4; i++) digitalWrite(pins[i], level);
}

void report(const char* label) {
  Serial.print(label);
  Serial.print("  J = ");
  Serial.print(digitalRead(J_PIN));
  Serial.print("  K = ");
  Serial.println(digitalRead(K_PIN));
}

void setup() {
  for (int i = 0; i < 4; i++) {
    pinMode(G1_IN[i], OUTPUT);
    pinMode(G2_IN[i], OUTPUT);
  }
  pinMode(J_PIN, INPUT);
  pinMode(K_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  setGroup(G1_IN, HIGH);
  setGroup(G2_IN, HIGH);
  delay(5);
  report("all HIGH          ");
  digitalWrite(G1_IN[3], LOW);  // input A (chip pin 5, board D5)
  delay(5);
  report("A LOW             ");
  setGroup(G1_IN, HIGH);
  delay(2000);
}
