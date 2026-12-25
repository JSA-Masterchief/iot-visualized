// CD4532B 8-input priority encoder. Inputs D0..D7 on D2..D9. EI (pin 5) tied HIGH (enabled).
// Binary code Q0, Q1, Q2 on A0, A1, A2 (pins 9, 7, 6). GS on A3 (pin 14). EO on D10 (pin 15).
// Test: no input -> GS LOW. Only D0 -> code 0. D2 and D5 both high -> code 5 (the higher one wins).

const int IN_PIN[8] = {2, 3, 4, 5, 6, 7, 8, 9};   // D0..D7
const int Q0_PIN = A0;
const int Q1_PIN = A1;
const int Q2_PIN = A2;
const int GS_PIN = A3;
const int EO_PIN = 10;

void setInputs(int a, int b, int c, int d, int e, int f, int g, int h) {
  int v[8] = {a, b, c, d, e, f, g, h};
  for (int i = 0; i < 8; i++) digitalWrite(IN_PIN[i], v[i]);
  delay(5);
}

void report(const char* label) {
  int code = digitalRead(Q2_PIN) * 4 + digitalRead(Q1_PIN) * 2 + digitalRead(Q0_PIN);
  Serial.print(label);
  Serial.print("  GS=");
  Serial.print(digitalRead(GS_PIN));
  Serial.print(" EO=");
  Serial.print(digitalRead(EO_PIN));
  Serial.print(" code=");
  Serial.println(code);
}

void setup() {
  for (int i = 0; i < 8; i++) pinMode(IN_PIN[i], OUTPUT);
  pinMode(Q0_PIN, INPUT);
  pinMode(Q1_PIN, INPUT);
  pinMode(Q2_PIN, INPUT);
  pinMode(GS_PIN, INPUT);
  pinMode(EO_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  setInputs(0, 0, 0, 0, 0, 0, 0, 0);
  report("no input        ");
  setInputs(1, 0, 0, 0, 0, 0, 0, 0);
  report("D0 only         ");
  setInputs(0, 0, 1, 0, 0, 1, 0, 0);
  report("D2 and D5       ");
  delay(2000);
}
