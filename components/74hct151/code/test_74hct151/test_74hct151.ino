// 74HCT151 8-to-1 multiplexer. A, B, C on D2, D3, D4 (A is the least significant select bit).
// D0..D3 on D5..D8, Y on D9. D4..D7 and G are tied LOW. The sketch checks all eight selections.
const int SEL_PIN[3] = {2, 3, 4};
const int D_PIN[4] = {5, 6, 7, 8};
const int Y_PIN = 9;
const int PATTERN[4] = {1, 0, 1, 1};     // D0..D3

void setup() {
  Serial.begin(9600);
  for (int i = 0; i < 3; i++) pinMode(SEL_PIN[i], OUTPUT);
  for (int i = 0; i < 4; i++) pinMode(D_PIN[i], OUTPUT);
  pinMode(Y_PIN, INPUT);
}

void loop() {
  for (int sel = 0; sel < 8; sel++) {
    for (int i = 0; i < 3; i++) digitalWrite(SEL_PIN[i], (sel >> i) & 1);
    for (int i = 0; i < 4; i++) digitalWrite(D_PIN[i], PATTERN[i]);
    delay(5);
    int expected = (sel < 4) ? PATTERN[sel] : 0;     // D4..D7 are tied LOW
    int y = digitalRead(Y_PIN);
    Serial.print("select "); Serial.print(sel);
    Serial.print(" -> Y="); Serial.print(y);
    Serial.println(y == expected ? "  ok" : "  MISMATCH");
  }
  delay(3000);
}
