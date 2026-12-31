// 74HCT540 octal inverting buffer, 3-state. A1..A4 on D2..D5, Y1..Y4 on D6..D9 (inverting).
// A5..A8 are driven LOW from D10..D13 so the inputs do not float. OE1 and OE2 are tied LOW (enabled).
const int A_PIN[4] = {2, 3, 4, 5};
const int Y_PIN[4] = {6, 7, 8, 9};
const int IDLE_PIN[4] = {10, 11, 12, 13};

void setup() {
  Serial.begin(9600);
  for (int i = 0; i < 4; i++) {
    pinMode(A_PIN[i], OUTPUT);
    pinMode(Y_PIN[i], INPUT);
    pinMode(IDLE_PIN[i], OUTPUT);
    digitalWrite(IDLE_PIN[i], LOW);
  }
}

void loop() {
  for (int pattern = 0; pattern < 16; pattern += 5) {   // 0, 5, 10, 15
    for (int i = 0; i < 4; i++) digitalWrite(A_PIN[i], (pattern >> i) & 1);
    delay(5);
    int got = 0;
    for (int i = 0; i < 4; i++) got |= digitalRead(Y_PIN[i]) << i;
    int expected = (~pattern) & 0x0F;                  // inverting
    Serial.print("A="); Serial.print(pattern);
    Serial.print("  Y="); Serial.print(got);
    Serial.println(got == expected ? "  ok" : "  MISMATCH");
  }
  delay(2000);
}
