// CD4078B 8-input NOR/OR. Inputs A to H on D2 to D9.
// K (pin 1) = A+B+C+D+E+F+G+H is read on D11. J (pin 13) = NOT(A+B+...+H) is read on D10.
// Test 1: all inputs LOW -> J HIGH, K LOW.
// Test 2: only input E HIGH -> J LOW, K HIGH.

const int IN_PIN[8] = {2, 3, 4, 5, 6, 7, 8, 9};  // A, B, C, D, E, F, G, H
const int J_PIN = 10;
const int K_PIN = 11;

void setAll(int level) {
  for (int i = 0; i < 8; i++) digitalWrite(IN_PIN[i], level);
}

void report(const char* label) {
  Serial.print(label);
  Serial.print("  J (NOR) = ");
  Serial.print(digitalRead(J_PIN));
  Serial.print("  K (OR) = ");
  Serial.println(digitalRead(K_PIN));
}

void setup() {
  for (int i = 0; i < 8; i++) pinMode(IN_PIN[i], OUTPUT);
  pinMode(J_PIN, INPUT);
  pinMode(K_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  setAll(LOW);
  delay(5);
  report("all inputs LOW  ");
  digitalWrite(IN_PIN[4], HIGH);  // input E
  delay(5);
  report("only E is HIGH  ");
  setAll(LOW);
  delay(2000);
}
