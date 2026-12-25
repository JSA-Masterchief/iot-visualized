// CD4023B triple 3-input NAND.
// J = NOT(A.B.C): inputs A (D2), B (D3), C (D4); output J (pin 9) on A0.
// K = NOT(D.E.F): inputs D (D5), E (D6), F (D7); output K (pin 6) on A1.
// L = NOT(G.H.I): inputs G (D8), H (D9), I (D10); output L (pin 10) on A2.
// Test: all inputs HIGH -> all outputs LOW. Then A LOW -> J HIGH, the others stay LOW.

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
  setAll(HIGH);
  delay(5);
  report("all inputs HIGH  ");
  digitalWrite(IN_PIN[0], LOW);  // A
  delay(5);
  report("A LOW            ");
  setAll(HIGH);
  delay(2000);
}
