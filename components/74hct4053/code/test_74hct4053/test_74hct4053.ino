// 74HCT4053 triple SPDT analog switch, section A. COM AN (pin 14) on D2 (driven). A0 (pin 12) on D3, A1 (pin 13) on D5.
// S0 (pin 11) on D4 picks the channel: LOW = A0, HIGH = A1. E (pin 6) is tied LOW (enabled); S1 and S2 are tied LOW.
const int AN_PIN = 2, A0_PIN = 3, S0_PIN = 4, A1_PIN = 5;

void setup() {
  Serial.begin(9600);
  pinMode(AN_PIN, OUTPUT);
  pinMode(S0_PIN, OUTPUT);
  pinMode(A0_PIN, INPUT);
  pinMode(A1_PIN, INPUT);
}

void loop() {
  for (int sel = 0; sel <= 1; sel++) {
    digitalWrite(S0_PIN, sel);
    for (int v = 0; v <= 1; v++) {
      digitalWrite(AN_PIN, v);
      delay(5);
      int got = digitalRead(sel ? A1_PIN : A0_PIN);
      Serial.print(sel ? "S0=1 (A1)" : "S0=0 (A0)");
      Serial.print(" COM="); Serial.print(v);
      Serial.print(" -> "); Serial.print(got);
      Serial.println(got == v ? "  ok" : "  MISMATCH");
    }
  }
  delay(3000);
}
