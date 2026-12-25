// CD74AC151 / CD74ACT151: 8-to-1 data selector
// Data inputs D0..D7 on D2..D9. Select A (least significant), B, C (most significant) on D10, D11, D12.
// Output Y on D13. The strobe G is tied LOW (enabled). W, the inverted output, is not wired.
const int D_PIN[8] = {2, 3, 4, 5, 6, 7, 8, 9};
const int A_PIN = 10;
const int B_PIN = 11;
const int C_PIN = 12;
const int Y_PIN = 13;
const int PATTERN = 0xB2;   // bit k is the level on data input Dk

void setup() {
  for (int k = 0; k < 8; k++) {
    pinMode(D_PIN[k], OUTPUT);
  }
  pinMode(A_PIN, OUTPUT);
  pinMode(B_PIN, OUTPUT);
  pinMode(C_PIN, OUTPUT);
  pinMode(Y_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  for (int k = 0; k < 8; k++) {
    digitalWrite(D_PIN[k], (PATTERN >> k) & 1);
  }
  for (int n = 0; n < 8; n++) {
    digitalWrite(A_PIN, n & 1);
    digitalWrite(B_PIN, (n >> 1) & 1);
    digitalWrite(C_PIN, (n >> 2) & 1);
    delay(5);
    int y = digitalRead(Y_PIN);
    int want = (PATTERN >> n) & 1;
    Serial.print("select ");
    Serial.print(n);
    Serial.print("  Y=");
    Serial.print(y);
    Serial.println(y == want ? "  ok" : "  MISMATCH");
  }
  Serial.println("---");
  delay(3000);
}
