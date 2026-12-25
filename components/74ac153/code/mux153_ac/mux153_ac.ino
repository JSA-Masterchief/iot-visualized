// CD74AC153 / SN74ACT153: dual 4-to-1 data selector, channel 1 used
// Shared selects: A (least significant) on D2, B (most significant) on D3.
// Channel 1 data C0..C3 on D4..D7 (C0 on D4). Output 1Y on D8. Channel 2 is disabled (2G HIGH) and its data is tied LOW.
const int A_PIN = 2;
const int B_PIN = 3;
const int C_PIN[4] = {4, 5, 6, 7};
const int Y_PIN = 8;
const int PATTERN = 0x9;    // bit k is the level on data input C_k

void setup() {
  pinMode(A_PIN, OUTPUT);
  pinMode(B_PIN, OUTPUT);
  for (int k = 0; k < 4; k++) {
    pinMode(C_PIN[k], OUTPUT);
  }
  pinMode(Y_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  for (int k = 0; k < 4; k++) {
    digitalWrite(C_PIN[k], (PATTERN >> k) & 1);
  }
  for (int n = 0; n < 4; n++) {
    digitalWrite(A_PIN, n & 1);
    digitalWrite(B_PIN, (n >> 1) & 1);
    delay(5);
    int y = digitalRead(Y_PIN);
    int want = (PATTERN >> n) & 1;
    Serial.print("select ");
    Serial.print(n);
    Serial.print("  1Y=");
    Serial.print(y);
    Serial.println(y == want ? "  ok" : "  MISMATCH");
  }
  Serial.println("---");
  delay(3000);
}
