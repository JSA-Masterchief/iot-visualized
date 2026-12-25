// CD4072B dual 4-input OR. Gate 1: inputs A, B, C, D on D2 to D5, output J (pin 1) on A0.
// Gate 2: inputs E, F, G, H on D6 to D9, output K (pin 13) on A1.
// Test: all LOW -> both outputs LOW. Then input B HIGH -> J HIGH, K still LOW.

const int G1_IN[4] = {2, 3, 4, 5};  // A, B, C, D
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
  setGroup(G1_IN, LOW);
  setGroup(G2_IN, LOW);
  delay(5);
  report("all LOW           ");
  digitalWrite(G1_IN[1], HIGH);  // input B
  delay(5);
  report("B HIGH            ");
  setGroup(G1_IN, LOW);
  delay(2000);
}
