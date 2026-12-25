// CD4085B dual AND-OR-INVERT. Half 1: E1 = NOT(INH1 + A1.B1 + C1.D1) on A0.
// Half 2: E2 = NOT(INH2 + A2.B2 + C2.D2) on A1. Inputs A1, B1, C1, D1, A2, B2, C2, D2 on D2..D9.
// INHIBIT 1 and INHIBIT 2 are tied low on the board.
// Test: all LOW -> E1 HIGH, E2 HIGH. A1 and B1 HIGH -> E1 LOW. A2 and B2 HIGH -> E2 LOW.

const int A1_PIN = 2;
const int B1_PIN = 3;
const int C1_PIN = 4;
const int D1_PIN = 5;
const int A2_PIN = 6;
const int B2_PIN = 7;
const int C2_PIN = 8;
const int D2_PIN = 9;
const int E1_PIN = A0;
const int E2_PIN = A1;

void setAll(int level) {
  int pins[8] = {A1_PIN, B1_PIN, C1_PIN, D1_PIN, A2_PIN, B2_PIN, C2_PIN, D2_PIN};
  for (int i = 0; i < 8; i++) digitalWrite(pins[i], level);
}

void report(const char* label) {
  Serial.print(label);
  Serial.print("  E1=");
  Serial.print(digitalRead(E1_PIN));
  Serial.print(" E2=");
  Serial.println(digitalRead(E2_PIN));
}

void setup() {
  int pins[8] = {A1_PIN, B1_PIN, C1_PIN, D1_PIN, A2_PIN, B2_PIN, C2_PIN, D2_PIN};
  for (int i = 0; i < 8; i++) pinMode(pins[i], OUTPUT);
  pinMode(E1_PIN, INPUT);
  pinMode(E2_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  setAll(LOW);
  delay(5);
  report("all inputs LOW   ");
  digitalWrite(A1_PIN, HIGH);
  digitalWrite(B1_PIN, HIGH);
  delay(5);
  report("A1 and B1 HIGH   ");
  setAll(LOW);
  digitalWrite(A2_PIN, HIGH);
  digitalWrite(B2_PIN, HIGH);
  delay(5);
  report("A2 and B2 HIGH   ");
  setAll(LOW);
  delay(2000);
}
