// CD4019B AND-OR select. Output D1 = A1.Ka + B1.Kb.
// Ka on D2 (pin 9), Kb on D3 (pin 14), A1 on D4 (pin 6), B1 on D5 (pin 7). Output D1 (pin 10) on A0.
// Output D2 = A2.Ka + B2.Kb uses A2 (pin 4) on D6 and B2 (pin 5) on D7; output D2 (pin 11) on A1.
// A3, B3, A4, B4 are tied low on the board.
// Test: A1=1, B1=0 -> (Ka,Kb)=(1,0) gives 1, (0,1) gives 0, (1,1) gives 1.

const int KA_PIN = 2;
const int KB_PIN = 3;
const int A1_PIN = 4;
const int B1_PIN = 5;
const int D1_PIN = A0;

void setControls(int ka, int kb) {
  digitalWrite(KA_PIN, ka);
  digitalWrite(KB_PIN, kb);
  delay(5);
}

void setup() {
  pinMode(KA_PIN, OUTPUT);
  pinMode(KB_PIN, OUTPUT);
  pinMode(A1_PIN, OUTPUT);
  pinMode(B1_PIN, OUTPUT);
  pinMode(D1_PIN, INPUT);
  Serial.begin(9600);
}

void show(int a, int b, int ka, int kb) {
  digitalWrite(A1_PIN, a);
  digitalWrite(B1_PIN, b);
  setControls(ka, kb);
  Serial.print("A1=");
  Serial.print(a);
  Serial.print(" B1=");
  Serial.print(b);
  Serial.print(" Ka=");
  Serial.print(ka);
  Serial.print(" Kb=");
  Serial.print(kb);
  Serial.print("  D1=");
  Serial.println(digitalRead(D1_PIN));
}

void loop() {
  show(1, 0, 1, 0);   // expect 1 (channel A)
  show(1, 0, 0, 1);   // expect 0 (channel B, which is 0)
  show(1, 0, 1, 1);   // expect 1 (A OR B)
  show(0, 1, 0, 1);   // expect 1 (channel B)
  show(0, 0, 0, 0);   // expect 0 (both controls LOW)
  delay(2000);
}
