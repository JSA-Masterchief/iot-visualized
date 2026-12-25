// SN74AC574 / SN74ACT574: octal D flip-flop, four flip-flops used
// Clock on D2. Data D1..D4 on D3..D6 (D5..D8 tied LOW). Outputs Q1..Q4 on D7..D10. OE tied LOW (enabled).
// Each rising clock edge loads D1..D8 into the flip-flops; the outputs show the stored value.
const int CLK_PIN = 2;
const int D_PIN[4] = {3, 4, 5, 6};
const int Q_PIN[4] = {7, 8, 9, 10};
const int PATTERN[4] = {0x5, 0xA, 0xF, 0x3};

void setup() {
  pinMode(CLK_PIN, OUTPUT);
  digitalWrite(CLK_PIN, LOW);
  for (int k = 0; k < 4; k++) {
    pinMode(D_PIN[k], OUTPUT);
    pinMode(Q_PIN[k], INPUT);
  }
  Serial.begin(9600);
}

void loop() {
  for (int p = 0; p < 4; p++) {
    int v = PATTERN[p];
    for (int k = 0; k < 4; k++) {
      digitalWrite(D_PIN[k], (v >> k) & 1);
    }
    digitalWrite(CLK_PIN, HIGH);       // rising edge loads D
    delay(2);
    digitalWrite(CLK_PIN, LOW);
    delay(2);
    int q = 0;
    for (int k = 0; k < 4; k++) {
      if (digitalRead(Q_PIN[k]) == HIGH) {
        q |= (1 << k);
      }
    }
    Serial.print("D=0x");
    Serial.print(v, HEX);
    Serial.print("  Q=0x");
    Serial.print(q, HEX);
    Serial.println(q == v ? "  ok" : "  MISMATCH");
  }
  Serial.println("---");
  delay(3000);
}
