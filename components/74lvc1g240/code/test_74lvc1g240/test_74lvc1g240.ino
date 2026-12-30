// SN74LVC1G240 inverting buffer, 3-state output (OE active LOW)
// inverting buffer, 3-state output (OE active LOW) of A (D2), read on Y (D3).
// OE is tied to GND so the buffer is enabled.
// The sketch drives A HIGH and LOW and checks Y against the truth table.
const int N = 1;
const int A_PIN[N] = {2};
const int Y_PIN[N] = {3};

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
