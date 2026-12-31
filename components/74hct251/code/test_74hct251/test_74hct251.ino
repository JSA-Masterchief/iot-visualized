// 74HCT251 8-to-1 multiplexer. I0..I3 on D2..D5 (I4..I7 tied LOW), S0..S2 on D6..D8, Y read on D9.
// The sketch selects each input in turn and checks Y against the data pattern.
const int I_PIN[4] = {2, 3, 4, 5};
const int S_PIN[3] = {6, 7, 8};
const int Y_PIN = 9;
const int PATTERN[4] = {1, 0, 1, 1};     // I0..I3

void setup() {
  Serial.begin(9600);
  for (int i = 0; i < 4; i++) pinMode(I_PIN[i], OUTPUT);
  for (int i = 0; i < 3; i++) pinMode(S_PIN[i], OUTPUT);
  pinMode(Y_PIN, INPUT);
}

void loop() {
  for (int sel = 0; sel < 8; sel++) {
    for (int i = 0; i < 3; i++) digitalWrite(S_PIN[i], (sel >> i) & 1);
    for (int i = 0; i < 4; i++) digitalWrite(I_PIN[i], PATTERN[i]);
    delay(5);
    int expected = (sel < 4) ? PATTERN[sel] : 0;     // I4..I7 are tied LOW
    int y = digitalRead(Y_PIN);
    Serial.print("select "); Serial.print(sel);
    Serial.print(" -> Y="); Serial.print(y);
    Serial.println(y == expected ? "  ok" : "  MISMATCH");
  }
  delay(3000);
}
