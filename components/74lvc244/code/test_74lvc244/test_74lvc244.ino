// SN74LVC244A buffer bank 1
// Four buffers of bank 1: A on D2..D5, Y on D6..D9. OE 1 tied LOW (enabled); bank 2 is disabled (2OE HIGH).
// Bank 2 is disabled: 2OE is HIGH and its inputs are at GND.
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
