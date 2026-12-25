// CD74AC138 / CD74ACT138: 3-to-8 line decoder
// G1 tied HIGH and G2A, G2B tied LOW (enabled). Address A on D2 (least significant bit), B on D3, C on D4.
// Outputs Y0..Y7 are on D5..D12 and are active LOW, so exactly one output should be LOW.
const int A_PIN = 2;
const int B_PIN = 3;
const int C_PIN = 4;
const int Y_PIN[8] = {5, 6, 7, 8, 9, 10, 11, 12};

void setup() {
  pinMode(A_PIN, OUTPUT);
  pinMode(B_PIN, OUTPUT);
  pinMode(C_PIN, OUTPUT);
  for (int k = 0; k < 8; k++) {
    pinMode(Y_PIN[k], INPUT);
  }
  Serial.begin(9600);
}

void loop() {
  for (int n = 0; n < 8; n++) {
    digitalWrite(A_PIN, n & 1);
    digitalWrite(B_PIN, (n >> 1) & 1);
    digitalWrite(C_PIN, (n >> 2) & 1);
    delay(5);
    int lows = 0;
    int which = -1;
    for (int k = 0; k < 8; k++) {
      if (digitalRead(Y_PIN[k]) == LOW) {
        lows++;
        which = k;
      }
    }
    Serial.print("select ");
    Serial.print(n);
    Serial.print("  active output Y");
    Serial.print(which);
    Serial.println((lows == 1 && which == n) ? "  ok" : "  MISMATCH");
  }
  Serial.println("---");
  delay(3000);
}
