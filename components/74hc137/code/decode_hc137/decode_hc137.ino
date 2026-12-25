// 74HC137 3-to-8 decoder. Address bits A0, A1, A2 on D2, D3, D4 (A2 is the pin labelled A3 on the drawing).
// LE tied LOW (transparent), OE1 tied LOW, OE0 tied HIGH (outputs enabled).
// Y0..Y3 (active LOW) read on A0..A3. Y4..Y7 are not wired.

const int ADDR_PIN[3] = {2, 3, 4};
const int Y_PIN[4] = {A0, A1, A2, A3};

void setup() {
  for (int i = 0; i < 3; i++) pinMode(ADDR_PIN[i], OUTPUT);
  for (int y = 0; y < 4; y++) pinMode(Y_PIN[y], INPUT);
  Serial.begin(9600);
}

void loop() {
  for (int a = 0; a < 4; a++) {
    for (int i = 0; i < 3; i++) digitalWrite(ADDR_PIN[i], (a >> i) & 1);
    delay(5);
    Serial.print("address ");
    Serial.print(a);
    Serial.print("  Y0..Y3 (1 = selected): ");
    for (int y = 0; y < 4; y++) {
      Serial.print(digitalRead(Y_PIN[y]) == LOW ? '1' : '0');
    }
    Serial.println();
    delay(1000);
  }
  delay(1000);
}
