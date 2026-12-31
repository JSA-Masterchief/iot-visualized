// 74HCT30 8-input NAND. Inputs A..H on D2..D9, output Y on D10.
// The sketch sets all inputs HIGH (Y must be LOW), then pulls one input LOW at a time (Y must be HIGH).
const int IN_PIN[8] = {2, 3, 4, 5, 6, 7, 8, 9};
const int Y_PIN = 10;

void setup() {
  Serial.begin(9600);
  for (int i = 0; i < 8; i++) pinMode(IN_PIN[i], OUTPUT);
  pinMode(Y_PIN, INPUT);
}

void loop() {
  for (int k = 0; k <= 8; k++) {          // k = 8: all HIGH; otherwise input k is LOW
    for (int i = 0; i < 8; i++) digitalWrite(IN_PIN[i], i == k ? LOW : HIGH);
    delay(5);
    int y = digitalRead(Y_PIN);
    int expected = (k == 8) ? LOW : HIGH;
    Serial.print(k == 8 ? "all HIGH" : "input LOW") ;
    if (k < 8) { Serial.print(" "); Serial.print(k); }
    Serial.print(" -> Y="); Serial.print(y);
    Serial.println(y == expected ? "  ok" : "  MISMATCH");
  }
  delay(3000);
}
