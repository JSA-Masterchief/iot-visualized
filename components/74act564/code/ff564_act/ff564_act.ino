// SN74AC564 / SN74ACT564: octal D flip-flop, flip-flop 1 used (inverting)
// CLK (pin 11) on D2, data 1D (pin 2) on D3, output 1Q-bar (pin 19) read on D4.
// OE (pin 1) is active LOW and tied LOW, so the outputs are enabled.
// The outputs are INVERTED: after each rising CLK edge, 1Q-bar is the complement of 1D.
const int CLK_PIN = 2;
const int D_PIN = 3;
const int QN_PIN = 4;

void setup() {
  pinMode(CLK_PIN, OUTPUT);
  pinMode(D_PIN, OUTPUT);
  pinMode(QN_PIN, INPUT);
  digitalWrite(CLK_PIN, LOW);
  Serial.begin(9600);
}

void loop() {
  for (int d = 0; d < 2; d++) {
    digitalWrite(D_PIN, d);
    delay(5);
    digitalWrite(CLK_PIN, HIGH);
    delay(5);
    int qn = digitalRead(QN_PIN);
    digitalWrite(CLK_PIN, LOW);
    delay(5);
    Serial.print("1D=");
    Serial.print(d);
    Serial.print("  1Q-bar after rising edge=");
    Serial.println(qn == !d ? "ok (inverted)" : "MISMATCH");
  }
  Serial.println("---");
  delay(2000);
}
