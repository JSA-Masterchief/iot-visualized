// SN74AC244 / SN74ACT244: octal buffer, bank 1 used
// Bank 1: inputs 1A1..1A4 on D2..D5, outputs 1Y1..1Y4 on D6..D9. 1OE is tied LOW (enabled).
// Bank 2 is disabled: 2OE tied HIGH, its inputs tied LOW, its outputs not wired.
const int A_PIN[4] = {2, 3, 4, 5};
const int Y_PIN[4] = {6, 7, 8, 9};

void setup() {
  for (int k = 0; k < 4; k++) {
    pinMode(A_PIN[k], OUTPUT);
    pinMode(Y_PIN[k], INPUT);
  }
  Serial.begin(9600);
}

void loop() {
  for (int p = 0; p < 16; p++) {
    for (int k = 0; k < 4; k++) {
      digitalWrite(A_PIN[k], (p >> k) & 1);
    }
    delay(2);
    int y = 0;
    for (int k = 0; k < 4; k++) {
      if (digitalRead(Y_PIN[k]) == HIGH) {
        y |= (1 << k);
      }
    }
    Serial.print("in 0x");
    Serial.print(p, HEX);
    Serial.print("  out 0x");
    Serial.print(y, HEX);
    Serial.println(y == p ? "  ok" : "  MISMATCH");
  }
  Serial.println("---");
  delay(3000);
}
