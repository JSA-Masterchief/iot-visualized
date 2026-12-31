// SN74LVC3G17 Schmitt buffers
// Buffer 1 (D2 to D3), buffer 2 (D4 to D5), buffer 3 (D6 to D7).
// VCC on 3V3, GND on GND.
// The sketch drives A HIGH and LOW and checks Y against the truth table.
const int N = 3;
const int A_PIN[N] = {2, 4, 6};
const int Y_PIN[N] = {3, 5, 7};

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
