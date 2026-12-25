// SN74ACT14: hex schmitt-trigger inverter
// SN74ACT14: six independent inverters. Inverter k: input on A_PIN[k], output on Y_PIN[k].
const int NG = 6;
const int A_PIN[NG] = {2, 4, 6, 8, 10, 12};
const int Y_PIN[NG] = {3, 5, 7, 9, 11, 13};

void setup() {
  for (int k = 0; k < NG; k++) {
    pinMode(A_PIN[k], OUTPUT);
    pinMode(Y_PIN[k], INPUT);
  }
  Serial.begin(9600);
}

void loop() {
  for (int a = 0; a < 2; a++) {
    for (int k = 0; k < NG; k++) {
      digitalWrite(A_PIN[k], a);
    }
    delay(5);
    for (int k = 0; k < NG; k++) {
      int y = digitalRead(Y_PIN[k]);
      Serial.print("inverter ");
      Serial.print(k + 1);
      Serial.print("  A=");
      Serial.print(a);
      Serial.print("  Y=");
      Serial.print(y);
      Serial.println(y == !a ? "  ok" : "  MISMATCH");
    }
  }
  Serial.println("---");
  delay(3000);
}
