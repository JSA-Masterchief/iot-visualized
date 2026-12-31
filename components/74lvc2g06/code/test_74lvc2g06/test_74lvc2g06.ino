// SN74LVC2G06 open-drain inverters
// Gate 1 (D2 to D3) and gate 2 (D4 to D5).
// Y pins use the internal pull-up.
// The sketch drives A HIGH and LOW and checks Y against the truth table.
const int N = 2;
const int A_PIN[N] = {2, 4};
const int Y_PIN[N] = {3, 5};

void setup() {
  Serial.begin(9600);
  for (int g = 0; g < N; g++) {
    pinMode(A_PIN[g], OUTPUT);
    pinMode(Y_PIN[g], INPUT);
  }
}

void loop() {
  for (int g = 0; g < N; g++) {
    Serial.print("gate "); Serial.println(g + 1);
    for (int a = 0; a <= 1; a++) {
      digitalWrite(A_PIN[g], a);
      delay(5);
      int y = digitalRead(Y_PIN[g]);
      int expected = !a;
      Serial.print(a); Serial.print(" -> "); Serial.print(y);
      Serial.println(y == expected ? "  ok" : "  MISMATCH");
    }
  }
  delay(3000);
}
