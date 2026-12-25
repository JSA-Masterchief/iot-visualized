// CD4077B quad XNOR. Gate J = NOT(A XOR B): inputs A (D2), B (D3), output J (pin 3) on A0.
// Gate K = NOT(C XOR D): inputs C (D4), D (D5), output K (pin 4) on A1.
// Test: A=0, B=0 -> J HIGH. A=1, B=0 -> J LOW. A=1, B=1 -> J HIGH.

const int A_PIN = 2;
const int B_PIN = 3;
const int J_PIN = A0;

void report(int a, int b) {
  Serial.print("A=");
  Serial.print(a);
  Serial.print(" B=");
  Serial.print(b);
  Serial.print("  J (XNOR) = ");
  Serial.println(digitalRead(J_PIN));
}

void setup() {
  pinMode(A_PIN, OUTPUT);
  pinMode(B_PIN, OUTPUT);
  pinMode(J_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  int table[3][2] = {{0, 0}, {1, 0}, {1, 1}};
  for (int t = 0; t < 3; t++) {
    digitalWrite(A_PIN, table[t][0]);
    digitalWrite(B_PIN, table[t][1]);
    delay(5);
    report(table[t][0], table[t][1]);
  }
  delay(2000);
}
