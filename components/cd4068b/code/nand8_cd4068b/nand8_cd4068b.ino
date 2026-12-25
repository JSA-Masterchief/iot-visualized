// CD4068B 8-input NAND/AND. Inputs A to H on D2 to D9.
// J (pin 13) = NOT(A.B.C.D.E.F.G.H) is read on D10. K (pin 1) = A.B.C.D.E.F.G.H is read on D11.
// Test 1: all inputs HIGH -> J LOW, K HIGH.
// Test 2: only input D LOW -> J HIGH, K LOW.

const int IN_PIN[8] = {2, 3, 4, 5, 6, 7, 8, 9};  // A, B, C, D, E, F, G, H
const int J_PIN = 10;
const int K_PIN = 11;

void setAll(int level) {
  for (int i = 0; i < 8; i++) digitalWrite(IN_PIN[i], level);
}

void report(const char* label) {
  Serial.print(label);
  Serial.print("  J (NAND) = ");
  Serial.print(digitalRead(J_PIN));
  Serial.print("  K (AND) = ");
  Serial.println(digitalRead(K_PIN));
}

void setup() {
  for (int i = 0; i < 8; i++) pinMode(IN_PIN[i], OUTPUT);
  pinMode(J_PIN, INPUT);
  pinMode(K_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  setAll(HIGH);
  delay(5);
  report("all inputs HIGH   ");
  digitalWrite(IN_PIN[3], LOW);  // input D
  delay(5);
  report("only D is LOW     ");
  setAll(HIGH);
  delay(2000);
}
