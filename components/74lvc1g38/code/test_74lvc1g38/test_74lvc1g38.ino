// SN74LVC1G38 NAND, open-drain output gate
// NAND, open-drain output of A (D2) and B (D3), read on Y (D4).
// VCC on 3V3, GND on GND.
// The sketch drives every A and B combination and checks Y against the truth table.
const int N = 1;
const int A_PIN[N] = {2};
const int B_PIN[N] = {3};
const int Y_PIN[N] = {4};

void setup() {
  Serial.begin(9600);
  for (int g = 0; g < N; g++) {
    pinMode(A_PIN[g], OUTPUT);
    pinMode(B_PIN[g], OUTPUT);
    pinMode(Y_PIN[g], INPUT_PULLUP);
  }
}

void loop() {
  for (int g = 0; g < N; g++) {
    Serial.print("gate "); Serial.println(g + 1);
    for (int a = 0; a <= 1; a++) {
      for (int b = 0; b <= 1; b++) {
        digitalWrite(A_PIN[g], a);
        digitalWrite(B_PIN[g], b);
        delay(5);
        int y = digitalRead(Y_PIN[g]);
        int expected = !(a && b);
        Serial.print(a); Serial.print(" "); Serial.print(b);
        Serial.print(" -> "); Serial.print(y);
        Serial.println(y == expected ? "  ok" : "  MISMATCH");
      }
    }
  }
  delay(3000);
}
