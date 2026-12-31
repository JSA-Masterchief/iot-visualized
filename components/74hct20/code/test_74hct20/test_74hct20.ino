// 74HCT20 4-input NAND
// Gate 1: inputs on D2..D5, output Y on D6.
// Gate 2 inputs are tied HIGH.
// Gate 1 only (other gate inputs are tied HIGH). Inputs A, B, C, D on D2..D5, output Y on D6.
// The sketch tries all sixteen input combinations and checks Y against the truth table.
const int IN_PIN[4] = {2, 3, 4, 5};
const int Y_PIN = 6;

void setup() {
  Serial.begin(9600);
  for (int i = 0; i < 4; i++) pinMode(IN_PIN[i], OUTPUT);
  pinMode(Y_PIN, INPUT);
}

void loop() {
  for (int v = 0; v < 16; v++) {
    int a = v & 1, b = (v >> 1) & 1, c = (v >> 2) & 1, d = (v >> 3) & 1;
    for (int i = 0; i < 4; i++) digitalWrite(IN_PIN[i], (v >> i) & 1);
    delay(5);
    int y = digitalRead(Y_PIN);
    int expected = !(a && b && c && d);
    Serial.print(a); Serial.print(b); Serial.print(c); Serial.print(d);
    Serial.print(" -> "); Serial.print(y);
    Serial.println(y == expected ? "  ok" : "  MISMATCH");
  }
  delay(3000);
}
