// SN74LVC245A transceiver, B to A
// DIR LOW sends B to A. B1..B4 are driven from D2..D5; A1..A4 are read on D6..D9. OE is tied LOW (enabled).
// Channels 5 to 8 are not wired; their pins are left open.
// The sketch drives A HIGH and LOW and checks Y against the truth table.
const int N = 4;
const int A_PIN[N] = {2, 3, 4, 5};
const int Y_PIN[N] = {6, 7, 8, 9};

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
      int expected = a;
      Serial.print(a); Serial.print(" -> "); Serial.print(y);
      Serial.println(y == expected ? "  ok" : "  MISMATCH");
    }
  }
  delay(3000);
}
