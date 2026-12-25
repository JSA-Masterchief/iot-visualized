// SN74AC245 / SN74ACT245: octal bus transceiver, A to B direction
// DIR tied HIGH: A bus drives B bus. OE tied LOW (enabled). A1..A4 are written from D2..D5 and
// B1..B4 are read on A0..A3. A5..A8 are inputs in this direction and are tied LOW.
const int A_PIN[4] = {2, 3, 4, 5};
const int B_PIN[4] = {A0, A1, A2, A3};

void setup() {
  for (int k = 0; k < 4; k++) {
    pinMode(A_PIN[k], OUTPUT);
    pinMode(B_PIN[k], INPUT);
  }
  Serial.begin(9600);
}

void loop() {
  for (int p = 0; p < 16; p++) {
    for (int k = 0; k < 4; k++) {
      digitalWrite(A_PIN[k], (p >> k) & 1);
    }
    delay(2);
    int b = 0;
    for (int k = 0; k < 4; k++) {
      if (digitalRead(B_PIN[k]) == HIGH) {
        b |= (1 << k);
      }
    }
    Serial.print("A 0x");
    Serial.print(p, HEX);
    Serial.print("  B 0x");
    Serial.print(b, HEX);
    Serial.println(b == p ? "  ok" : "  MISMATCH");
  }
  Serial.println("---");
  delay(3000);
}
