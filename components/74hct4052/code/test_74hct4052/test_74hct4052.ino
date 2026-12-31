// 74HCT4052 dual 4-channel analog multiplexer, section A. COM (AN, pin 13) on D2 (driven).
// Channels A0..A3 (pins 12, 14, 15, 11) are read on D3, D6, D7, D8. S0 (pin 10) on D4, S1 (pin 9) on D5.
// E (pin 6) is tied LOW (enabled). The sketch selects each channel and checks that it follows COM.
const int COM_PIN = 2, S0_PIN = 4, S1_PIN = 5;
const int CH_PIN[4] = {3, 6, 7, 8};

void setup() {
  Serial.begin(9600);
  pinMode(COM_PIN, OUTPUT);
  pinMode(S0_PIN, OUTPUT);
  pinMode(S1_PIN, OUTPUT);
  for (int i = 0; i < 4; i++) pinMode(CH_PIN[i], INPUT);
}

void loop() {
  for (int sel = 0; sel < 4; sel++) {
    digitalWrite(S0_PIN, sel & 1);
    digitalWrite(S1_PIN, (sel >> 1) & 1);
    for (int v = 0; v <= 1; v++) {
      digitalWrite(COM_PIN, v);
      delay(5);
      int got = digitalRead(CH_PIN[sel]);
      Serial.print("channel "); Serial.print(sel);
      Serial.print(" COM="); Serial.print(v);
      Serial.print(" -> "); Serial.print(got);
      Serial.println(got == v ? "  ok" : "  MISMATCH");
    }
  }
  delay(3000);
}
