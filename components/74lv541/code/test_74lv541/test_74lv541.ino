// 74LV541 octal buffer and line driver, non-inverting, 3-state. OE1 and OE2 are tied LOW (enabled).
// A1..A4 are driven from D2..D5; Y1..Y4 are read on D6..D9. A5..A8 are tied LOW so the inputs do not float.
const int A_PIN[4] = {2, 3, 4, 5};
const int Y_PIN[4] = {6, 7, 8, 9};

void setup() {
  Serial.begin(9600);
  for (int i = 0; i < 4; i++) {
    pinMode(A_PIN[i], OUTPUT);
    pinMode(Y_PIN[i], INPUT);
  }
}

void loop() {
  for (int pattern = 0; pattern < 16; pattern += 5) {   // 0, 5, 10, 15
    for (int i = 0; i < 4; i++) digitalWrite(A_PIN[i], (pattern >> i) & 1);
    delay(5);
    int got = 0;
    for (int i = 0; i < 4; i++) got |= digitalRead(Y_PIN[i]) << i;
    Serial.print("A="); Serial.print(pattern);
    Serial.print("  Y="); Serial.print(got);
    Serial.println(got == pattern ? "  ok" : "  MISMATCH");
  }
  delay(2000);
}
