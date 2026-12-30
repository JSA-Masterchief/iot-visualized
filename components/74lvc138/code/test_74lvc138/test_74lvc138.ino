// SN74LVC138A 3-to-8 decoder. Select A0..A2 on D2..D4 (A0 is D2), outputs Y0..Y7 on D5..D12.
// Strobes: G0 and G1 are active LOW and tied LOW; G2 is active HIGH and tied HIGH, so the decoder is enabled.
// A selected output goes LOW; all others stay HIGH.
const int A_PIN[3] = {2, 3, 4};
const int Y_PIN[8] = {5, 6, 7, 8, 9, 10, 11, 12};

void setup() {
  Serial.begin(9600);
  for (int b = 0; b < 3; b++) pinMode(A_PIN[b], OUTPUT);
  for (int k = 0; k < 8; k++) pinMode(Y_PIN[k], INPUT);
}

void loop() {
  for (int sel = 0; sel < 8; sel++) {
    for (int b = 0; b < 3; b++) digitalWrite(A_PIN[b], (sel >> b) & 1);
    delay(5);
    int lows = 0, which = -1;
    for (int k = 0; k < 8; k++) {
      if (digitalRead(Y_PIN[k]) == LOW) { lows++; which = k; }
    }
    Serial.print("select "); Serial.print(sel);
    Serial.print(" -> Y"); Serial.print(which);
    Serial.println(lows == 1 && which == sel ? "  ok" : "  MISMATCH");
  }
  delay(2000);
}
