// 74LV245 octal bus transceiver. DIR is tied HIGH (A to B), OE is tied LOW (enabled).
// A1..A4 are driven from D2..D5; B1..B4 are read on D6..D9. A5..A8 are driven LOW from D10..D13 (inputs must not float).
const int A_PIN[4] = {2, 3, 4, 5};
const int B_PIN[4] = {6, 7, 8, 9};
const int IDLE_PIN[4] = {10, 11, 12, 13};

void setup() {
  Serial.begin(9600);
  for (int i = 0; i < 4; i++) {
    pinMode(A_PIN[i], OUTPUT);
    pinMode(B_PIN[i], INPUT);
    pinMode(IDLE_PIN[i], OUTPUT);
    digitalWrite(IDLE_PIN[i], LOW);
  }
}

void loop() {
  for (int pattern = 0; pattern < 16; pattern += 5) {   // 0, 5, 10, 15
    for (int i = 0; i < 4; i++) digitalWrite(A_PIN[i], (pattern >> i) & 1);
    delay(5);
    int got = 0;
    for (int i = 0; i < 4; i++) got |= digitalRead(B_PIN[i]) << i;
    Serial.print("A="); Serial.print(pattern);
    Serial.print("  B="); Serial.print(got);
    Serial.println(got == pattern ? "  ok" : "  MISMATCH");
  }
  delay(2000);
}
