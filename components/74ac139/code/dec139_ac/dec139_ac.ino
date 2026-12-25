// CD74AC139 / SN74ACT139: dual 2-to-4 decoder, channel 1 used
// 1G (pin 1) on D2 is active LOW and is held LOW here (enabled). Address bit A (pin 2, least significant) on D3,
// address bit B (pin 3, most significant) on D4. Outputs 1Y0..1Y3 on D5..D8, active LOW.
// Channel 2 is tied off (2G HIGH, its address inputs LOW).
const int G_PIN = 2;
const int A_PIN = 3;
const int B_PIN = 4;
const int Y_PIN[4] = {5, 6, 7, 8};

void setup() {
  pinMode(G_PIN, OUTPUT);
  pinMode(A_PIN, OUTPUT);
  pinMode(B_PIN, OUTPUT);
  for (int k = 0; k < 4; k++) {
    pinMode(Y_PIN[k], INPUT);
  }
  digitalWrite(G_PIN, LOW);
  Serial.begin(9600);
}

void loop() {
  for (int n = 0; n < 4; n++) {
    digitalWrite(A_PIN, n & 1);
    digitalWrite(B_PIN, (n >> 1) & 1);
    delay(5);
    int lows = 0;
    int which = -1;
    for (int k = 0; k < 4; k++) {
      if (digitalRead(Y_PIN[k]) == LOW) {
        lows++;
        which = k;
      }
    }
    Serial.print("select ");
    Serial.print(n);
    Serial.print("  active output 1Y");
    Serial.print(which);
    Serial.println((lows == 1 && which == n) ? "  ok" : "  MISMATCH");
  }
  Serial.println("---");
  delay(3000);
}
