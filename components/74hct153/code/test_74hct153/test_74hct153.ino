// 74HCT153 dual 4-to-1 multiplexer, section 1. S0 on D2 (pin 14), S1 on D3 (pin 2).
// 1I0..1I3 on D4..D7 (pins 6, 5, 4, 3), 1Y on D8 (pin 7). The sketch selects each input in turn.
// Section 2 has its enable (2E) tied HIGH (off); 1E is tied LOW (on).
const int S0_PIN = 2, S1_PIN = 3;
const int I_PIN[4] = {4, 5, 6, 7};
const int Y_PIN = 8;
const int PATTERN[4] = {1, 0, 1, 0};

void setup() {
  Serial.begin(9600);
  pinMode(S0_PIN, OUTPUT);
  pinMode(S1_PIN, OUTPUT);
  for (int i = 0; i < 4; i++) pinMode(I_PIN[i], OUTPUT);
  pinMode(Y_PIN, INPUT);
}

void loop() {
  for (int sel = 0; sel < 4; sel++) {
    digitalWrite(S0_PIN, sel & 1);
    digitalWrite(S1_PIN, (sel >> 1) & 1);
    for (int i = 0; i < 4; i++) digitalWrite(I_PIN[i], PATTERN[i]);
    delay(5);
    int y = digitalRead(Y_PIN);
    Serial.print("select "); Serial.print(sel);
    Serial.print(" -> Y="); Serial.print(y);
    Serial.println(y == PATTERN[sel] ? "  ok" : "  MISMATCH");
  }
  delay(3000);
}
