// 74LV138 3-to-8 line decoder. A0..A2 on D2..D4. Outputs Y0..Y7 (active LOW) on D5..D12.
// G0 and G1 are tied LOW and G2 is tied HIGH, so the decoder is enabled.
// The sketch counts the address 0..7 and checks that only the selected output is LOW.
const int A_PIN[3] = {2, 3, 4};
const int Y_PIN[8] = {5, 6, 7, 8, 9, 10, 11, 12};

void setup() {
  Serial.begin(9600);
  for (int i = 0; i < 3; i++) pinMode(A_PIN[i], OUTPUT);
  for (int i = 0; i < 8; i++) pinMode(Y_PIN[i], INPUT);
}

void loop() {
  for (int addr = 0; addr < 8; addr++) {
    for (int i = 0; i < 3; i++) digitalWrite(A_PIN[i], (addr >> i) & 1);
    delay(5);
    Serial.print("address "); Serial.print(addr); Serial.print(" -> LOW output: ");
    for (int y = 0; y < 8; y++) {
      if (digitalRead(Y_PIN[y]) == LOW) { Serial.println(y); }
    }
  }
  delay(2000);
}
