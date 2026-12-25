// 74ALS138A: 3-to-8 decoder. Address A = D2 (LSB), B = D3, C = D4 (MSB).
// Enables: G1 tied HIGH, G2A and G2B tied LOW (decoder enabled).
// Outputs Y0..Y7 are on D5..D12. They are active LOW: exactly one reads LOW for each address.
const int SEL[3] = {2, 3, 4};
const int Y[8] = {5, 6, 7, 8, 9, 10, 11, 12};

void setup() {
  Serial.begin(9600);
  for (int i = 0; i < 3; i++) pinMode(SEL[i], OUTPUT);
  for (int i = 0; i < 8; i++) pinMode(Y[i], INPUT);
}

void loop() {
  for (int v = 0; v < 8; v++) {
    digitalWrite(SEL[0], v & 1);
    digitalWrite(SEL[1], (v >> 1) & 1);
    digitalWrite(SEL[2], (v >> 2) & 1);
    delay(5);
    Serial.print("address ");
    Serial.print(v);
    Serial.print(" -> LOW output: Y");
    for (int i = 0; i < 8; i++) {
      if (digitalRead(Y[i]) == LOW) {
        Serial.println(i);
      }
    }
  }
  Serial.println();
  delay(2000);
}
