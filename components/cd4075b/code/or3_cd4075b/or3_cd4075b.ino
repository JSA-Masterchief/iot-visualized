// CD4075B triple 3-input OR.
// Gate J = A+B+C: inputs A (D2), B (D3), C (D4); output J on A0.
// Gate K = D+E+F: inputs D (D5), E (D6), F (D7); output K on A1.
// Gate L = G+H+I: inputs G (D8), H (D9), I (D10); output L on A2.
// Test: all LOW -> all outputs LOW. Then E HIGH -> only K HIGH. Then I HIGH -> L HIGH too.

const int IN_PIN[9] = {2, 3, 4, 5, 6, 7, 8, 9, 10};  // A, B, C, D, E, F, G, H, I
const int OUT_PIN[3] = {A0, A1, A2};                  // J, K, L

void setAll(int level) {
  for (int i = 0; i < 9; i++) digitalWrite(IN_PIN[i], level);
}

void report(const char* label) {
  Serial.print(label);
  Serial.print("  J=");
  Serial.print(digitalRead(OUT_PIN[0]));
  Serial.print(" K=");
  Serial.print(digitalRead(OUT_PIN[1]));
  Serial.print(" L=");
  Serial.println(digitalRead(OUT_PIN[2]));
}

void setup() {
  for (int i = 0; i < 9; i++) pinMode(IN_PIN[i], OUTPUT);
  for (int i = 0; i < 3; i++) pinMode(OUT_PIN[i], INPUT);
  Serial.begin(9600);
}

void loop() {
  setAll(LOW);
  delay(5);
  report("all inputs LOW   ");
  digitalWrite(IN_PIN[4], HIGH);  // E
  delay(5);
  report("E HIGH           ");
  digitalWrite(IN_PIN[8], HIGH);  // I
  delay(5);
  report("E and I HIGH     ");
  setAll(LOW);
  delay(2000);
}
