// SN74ACT86: Quad 2-input exclusive-OR gate.
// SN74ACT86: four independent xor gates. Gate k: inputs on A_PIN[k] and B_PIN[k], output on Y_PIN[k].
// Every loop tests all four input combinations on all gates at once and checks each output.
const int NG = 4;
const int A_PIN[NG] = {2, 5, 8, 11};
const int B_PIN[NG] = {3, 6, 9, 12};
const int Y_PIN[NG] = {4, 7, 10, 13};

int expected(int a, int b) {
  return (a != b);
}

void setup() {
  for (int k = 0; k < NG; k++) {
    pinMode(A_PIN[k], OUTPUT);
    pinMode(B_PIN[k], OUTPUT);
    pinMode(Y_PIN[k], INPUT);
  }
  Serial.begin(9600);
}

void loop() {
  for (int p = 0; p < 4; p++) {
    int a = p & 1;
    int b = (p >> 1) & 1;
    for (int k = 0; k < NG; k++) {
      digitalWrite(A_PIN[k], a);
      digitalWrite(B_PIN[k], b);
    }
    delay(5);
    for (int k = 0; k < NG; k++) {
      int y = digitalRead(Y_PIN[k]);
      Serial.print("gate ");
      Serial.print(k + 1);
      Serial.print("  A=");
      Serial.print(a);
      Serial.print("  B=");
      Serial.print(b);
      Serial.print("  Y=");
      Serial.print(y);
      Serial.println(y == expected(a, b) ? "  ok" : "  MISMATCH");
    }
  }
  Serial.println("---");
  delay(3000);
}
